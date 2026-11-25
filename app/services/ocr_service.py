"""
Precision Optical Character Recognition (OCR) and Pharmaceutical Entity Recognition Service.
Uses Google Gemini Multimodal Vision coupled with strict pharmacological entity validation
to extract verbatim packaging text, identify active ingredients/brands, and reject non-medical images.
Zero-hallucination guarantee: Never defaults or substitutes unverified drugs.
"""
import io
import json
import os
import re
from typing import Dict, Any, Optional, List, Tuple
from dotenv import load_dotenv
from PIL import Image

from app.services.theme_prediction_service import (
    DRUG_ALIASES,
    normalize_key,
)
from app.services.validation_service import (
    is_valid_drug_name,
    NONSENSE_TOKENS,
    EXTENDED_DRUGS,
)

load_dotenv()

OCR_GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite"
]


class OCRService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.client = None
        self._init_gemini()

    def _init_gemini(self):
        if self.api_key:
            try:
                from google import genai
                from google.genai import types
                self.client = genai.Client(
                    api_key=self.api_key,
                    http_options=types.HttpOptions(timeout=15000)
                )
            except Exception as e:
                print(f"Notice: OCR Gemini client initialization note: {e}")
                self.client = None

    def scan_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Processes image bytes, executes multimodal OCR, validates against pharmacological registries,
        and returns structured recognition results with confidence and candidate list.
        """
        if not image_bytes or len(image_bytes) < 32:
            return {
                "success": False,
                "detected_text": "",
                "recognized_drug": None,
                "confidence": 0.0,
                "candidates": [],
                "message": "No valid image data provided."
            }

        # 1. Validate image data with Pillow
        try:
            image = Image.open(io.BytesIO(image_bytes))
            image.verify()
            # Reopen after verify() to allow manipulation
            image = Image.open(io.BytesIO(image_bytes))
        except Exception:
            return {
                "success": False,
                "detected_text": "",
                "recognized_drug": None,
                "confidence": 0.0,
                "candidates": [],
                "message": "Corrupted or invalid image file. Please upload a clear photo."
            }

        # Convert image to RGB and compress if huge
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        max_dim = 1600
        if max(image.size) > max_dim:
            image.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        out_buffer = io.BytesIO()
        image.save(out_buffer, format="JPEG", quality=90)
        jpeg_bytes = out_buffer.getvalue()

        # 2. Call Gemini Vision OCR
        raw_ocr_result = self._call_gemini_vision(jpeg_bytes)
        
        # 3. Post-process, Normalize, and Apply Anti-Hallucination Filters
        return self._post_process_ocr(raw_ocr_result)

    def _call_gemini_vision(self, jpeg_bytes: bytes) -> Dict[str, Any]:
        """Invokes Gemini Multimodal Vision with strict JSON structured prompt."""
        if not self.client:
            self._init_gemini()

        prompt = (
            "You are a precision pharmaceutical optical character recognition (OCR) engine. "
            "Carefully examine this image with clinical accuracy.\n\n"
            "INSTRUCTIONS:\n"
            "1. Extract ALL printed or embossed text verbatim from the image (packaging, blister strip, bottle label, box, or tablet imprint). "
            "Include active ingredients, brand names, strength/dosage (e.g. 500mg, 20mg), and tablet imprints.\n"
            "2. Determine whether the image displays a genuine medication, prescription drug, OTC medicine, or pharmaceutical product.\n"
            "3. If the image depicts a non-medication object (e.g. laptop, keyboard, monitor, electronics, furniture, table, person, clothing, car, pet, landscape, or general food/drink without medication packaging), or if no medication is present:\n"
            "   - 'is_medication' MUST be false.\n"
            "   - 'recognized_drug' MUST be null.\n"
            "   - 'candidates' MUST be [].\n"
            "   - 'confidence' MUST be 0.0.\n"
            "4. If the image is blurry, out-of-focus, or text is unreadable:\n"
            "   - 'is_medication' MUST be false.\n"
            "   - 'recognized_drug' MUST be null.\n"
            "   - 'confidence' MUST be < 0.50.\n"
            "5. If multiple distinct medications are detected, list all identified medications in 'candidates', with the primary one in 'recognized_drug'.\n"
            "6. Output ONLY valid JSON in this exact structure:\n"
            "{\n"
            '  "is_medication": true,\n'
            '  "detected_text": "all extracted verbatim text found on the packaging or tablet",\n'
            '  "recognized_drug": "Canonical generic or brand medication name (e.g. Paracetamol, Atorvastatin, Warfarin, Levothyroxine) or null",\n'
            '  "confidence": 0.97,\n'
            '  "candidates": ["List of identified medication names"]\n'
            "}\n"
            "Do NOT hallucinate, guess, or invent drug names. If no medication is present, recognized_drug MUST be null."
        )

        if not self.client:
            return {
                "is_medication": False,
                "detected_text": "",
                "recognized_drug": None,
                "service_unavailable": True,
                "confidence": 0.0,
                "candidates": []
                
            }

        from google.genai import types
        part = types.Part.from_bytes(data=jpeg_bytes, mime_type="image/jpeg")

        for model_name in OCR_GEMINI_MODELS:
            try:
                resp = self.client.models.generate_content(
                    model=model_name,
                    contents=[part, prompt]
                )
                if resp and resp.text:
                    cleaned_text = resp.text.strip()
                    # Strip json code fence if present
                    if cleaned_text.startswith("```"):
                        lines = cleaned_text.splitlines()
                        if lines[0].startswith("```"):
                            lines = lines[1:]
                        if lines and lines[-1].startswith("```"):
                            lines = lines[:-1]
                        cleaned_text = "\n".join(lines).strip()
                    
                    data = json.loads(cleaned_text)
                    return data
            except Exception as e:
                print(f"Gemini OCR model {model_name} attempt note: {e}")
                continue

        return {
            "is_medication": False,
            "detected_text": "",
            "recognized_drug": None,
            "confidence": 0.0,
            "candidates": []
        }

    def _post_process_ocr(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates, normalizes against pharmacological registries, resolves brand aliases,
        and enforces strict zero-hallucination constraints.
        """
        if raw.get("service_unavailable"):
            return {
        "success": False,
        "detected_text": "",
        "recognized_drug": None,
        "confidence": 0.0,
        "candidates": [],
        "error_code": "OCR_SERVICE_UNAVAILABLE",
        "message": (
            "OCR service is temporarily unavailable. "
            "Please try again later or enter the "
            "medication name manually."
        )
    }
        detected_text = str(raw.get("detected_text") or "").strip()
        recognized_drug = raw.get("recognized_drug")
        confidence = float(raw.get("confidence") or 0.0)
        candidates_raw = raw.get("candidates") or []
        is_medication = bool(raw.get("is_medication", False))

        # Check for non-medical blacklist words in detected text
        text_tokens = set(re.findall(r'[a-zA-Z0-9]+', detected_text.lower()))
        non_medical_hits = text_tokens.intersection(NONSENSE_TOKENS)

        # If detected text explicitly matches non-medication object tokens (e.g. keyboard, laptop)
        # or Gemini flagged is_medication as False
        if (non_medical_hits and not any(d in text_tokens for d in ["tablet", "tablets", "capsule", "mg", "usp", "ip"])) or not is_medication:
            return {
                "success": False,
                "detected_text": detected_text,
                "recognized_drug": None,
                "confidence": 0.0,
                "candidates": [],
                "message": "No medication could be detected."
            }

        # Build candidate pool
        pool: List[str] = []
        if recognized_drug:
            pool.append(str(recognized_drug).strip())
        for c in candidates_raw:
            c_str = str(c).strip()
            if c_str and c_str not in pool:
                pool.append(c_str)

        # Also scan detected_text for any known medications/aliases
        # in case Gemini extracted the full packaging text but missed listing an alias
        MANUFACTURER_WORDS = {"healthcare", "laboratories", "pharma", "pharmaceuticals", "ag", "corp", "inc", "ltd"}
        for alias, canon in DRUG_ALIASES.items():
            if alias in ("bayer", "fe"):
                # Avoid matching "Bayer Healthcare" as Aspirin
                m = re.search(r'\bbayer\s+([a-zA-Z]+)', detected_text, re.IGNORECASE)
                if m and m.group(1).lower() in MANUFACTURER_WORDS:
                    continue
            pattern = r'\b' + re.escape(alias) + r'\b'
            if re.search(pattern, detected_text, re.IGNORECASE):
                canon_title = canon.replace("_", " ").title()
                if canon_title not in pool:
                    pool.append(canon_title)

        for drug in EXTENDED_DRUGS:
            if drug in ("bayer", "fe"):
                m = re.search(r'\bbayer\s+([a-zA-Z]+)', detected_text, re.IGNORECASE)
                if m and m.group(1).lower() in MANUFACTURER_WORDS:
                    continue
            pattern = r'\b' + re.escape(drug) + r'\b'
            if re.search(pattern, detected_text, re.IGNORECASE):
                drug_title = drug.replace("_", " ").title()
                if drug_title not in pool:
                    pool.append(drug_title)

        # Validate and resolve each candidate in pool
        valid_candidates: List[str] = []
        for candidate in pool:
            # Check brand alias resolution
            clean_cand = candidate.strip().lower()
            resolved = None
            if clean_cand in DRUG_ALIASES:
                resolved = DRUG_ALIASES[clean_cand].replace("_", " ").title()
            else:
                norm = normalize_key(clean_cand, DRUG_ALIASES)
                if norm:
                    resolved = norm.replace("_", " ").title()

            if not resolved:
                is_valid, canon_name = is_valid_drug_name(candidate)
                if is_valid and canon_name:
                    resolved = canon_name

            if resolved and resolved not in valid_candidates:
                # Extra sanity check: ensure resolved name is not a nonsense token
                if resolved.lower() not in NONSENSE_TOKENS:
                    valid_candidates.append(resolved)

        # If no valid medications could be identified
        if not valid_candidates:
            if detected_text:
                return {
                    "success": False,
                    "detected_text": detected_text,
                    "recognized_drug": None,
                    "confidence": confidence,
                    "candidates": [],
                    "message": "Unable to identify a valid medication."
                }
            else:
                return {
                    "success": False,
                    "detected_text": "",
                    "recognized_drug": None,
                    "confidence": 0.0,
                    "candidates": [],
                    "message": "No medication could be detected."
                }

        # Check confidence threshold (< 0.60 is flagged for clearer image)
        if confidence < 0.60:
            return {
                "success": False,
                "detected_text": detected_text,
                "recognized_drug": None,
                "confidence": round(confidence, 2),
                "candidates": valid_candidates,
                "message": "Medication could not be identified confidently. Please upload a clearer image."
            }

        # Successful identification
        primary_drug = valid_candidates[0]
        return {
            "success": True,
            "detected_text": detected_text,
            "recognized_drug": primary_drug,
            "confidence": round(confidence, 2),  # Validated verified drug
            "candidates": valid_candidates,
            "message": "Medication identified successfully."
        }


ocr_service = OCRService()
