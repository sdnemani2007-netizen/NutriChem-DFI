"""
Automated Validation Suite for Real OCR-Based Medication Recognition.
Validates:
1. Paracetamol package
2. Warfarin package
3. Atorvastatin package
4. Levothyroxine package
5. Blister strip with imprint
6. Non-medical image (Laptop / Keyboard)
7. Blurry / illegible image
8. Multiple medications detection (Paracetamol + Ibuprofen)
9. FastAPI POST /api/ocr/scan endpoint (multipart & base64)
10. Anti-hallucination verification (Zero hardcoded substitutions)
"""
import base64
import io
import unittest
import os
from PIL import Image, ImageDraw, ImageFilter
from fastapi.testclient import TestClient

from app.main import app
from app.services.ocr_service import ocr_service


def create_packaging_image(text_lines, width=600, height=220, bg="#FFFFFF", text_color="#18261E", blur=False):
    img = Image.new("RGB", (width, height), color=bg)
    draw = ImageDraw.Draw(img)
    
    # Border
    draw.rectangle([(8, 8), (width - 9, height - 9)], outline="#1B4A5A", width=2)
    
    y = 35
    for line in text_lines:
        draw.text((30, y), line, fill=text_color)
        y += 35
        
    if blur:
        img = img.filter(ImageFilter.GaussianBlur(radius=8))
        
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


@unittest.skipUnless(os.getenv('RUN_LIVE_OCR_TESTS') == '1', 'Live Gemini OCR tests are opt-in')
class TestOCRMedicationScanner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_paracetamol_package(self):
        """Test real OCR extraction from Paracetamol package."""
        lines = [
            "PARACETAMOL TABLETS IP 500mg",
            "Each uncoated tablet contains: Paracetamol IP 500 mg",
            "Batch No: PR2491  Mfg: 10/2025"
        ]
        img_bytes = create_packaging_image(lines)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 1: PARACETAMOL PACKAGE ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence'] * 100:.1f}%")
        print(f"Candidates: {result['candidates']}")
        print(f"Verification Step Prompt: Is this correct? [Confirm: {result['recognized_drug']}]")

        self.assertTrue(result["success"])
        self.assertIn("paracetamol", result["recognized_drug"].lower())
        self.assertGreaterEqual(result["confidence"], 0.70)
        self.assertIn("Paracetamol", result["candidates"])

    def test_02_warfarin_package(self):
        """Test real OCR extraction from Warfarin package."""
        lines = [
            "COUMADIN (Warfarin Sodium Tablets USP)",
            "5 mg - Crystalline",
            "Rx only - Anticoagulant Therapy"
        ]
        img_bytes = create_packaging_image(lines)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 2: WARFARIN PACKAGE ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence'] * 100:.1f}%")
        print(f"Candidates: {result['candidates']}")
        print(f"Verification Step Prompt: Is this correct? [Confirm: {result['recognized_drug']}]")

        self.assertTrue(result["success"])
        self.assertIn("warfarin", result["recognized_drug"].lower())
        self.assertGreaterEqual(result["confidence"], 0.70)

    def test_03_atorvastatin_package(self):
        """Test real OCR extraction from Atorvastatin package."""
        lines = [
            "LIPITOR 20mg (atorvastatin calcium)",
            "Film-Coated Tablets - 20 mg",
            "Pfizer Laboratories - Oral Use"
        ]
        img_bytes = create_packaging_image(lines)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 3: ATORVASTATIN PACKAGE ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence'] * 100:.1f}%")
        print(f"Candidates: {result['candidates']}")
        print(f"Verification Step Prompt: Is this correct? [Confirm: {result['recognized_drug']}]")

        self.assertTrue(result["success"])
        self.assertIn("atorvastatin", result["recognized_drug"].lower())
        self.assertGreaterEqual(result["confidence"], 0.70)

    def test_04_levothyroxine_package(self):
        """Test real OCR extraction from Levothyroxine package."""
        lines = [
            "SYNTHROID (Levothyroxine Sodium Tablets USP)",
            "50 mcg (0.05 mg)",
            "Potency Verified - AbbVie"
        ]
        img_bytes = create_packaging_image(lines)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 4: LEVOTHYROXINE PACKAGE ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence'] * 100:.1f}%")
        print(f"Candidates: {result['candidates']}")
        print(f"Verification Step Prompt: Is this correct? [Confirm: {result['recognized_drug']}]")

        self.assertTrue(result["success"])
        self.assertIn("levothyroxine", result["recognized_drug"].lower())
        self.assertGreaterEqual(result["confidence"], 0.70)

    def test_05_blister_strip_imprint(self):
        """Test blister strip with imprint recognition."""
        lines = [
            "CIPRO 500",
            "Ciprofloxacin Hydrochloride Tablets USP 500mg",
            "Bayer Healthcare - Broad Spectrum Antimicrobial"
        ]
        img_bytes = create_packaging_image(lines)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 5: BLISTER STRIP WITH IMPRINT ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence'] * 100:.1f}%")
        print(f"Candidates: {result['candidates']}")
        print(f"Verification Step Prompt: Is this correct? [Confirm: {result['recognized_drug']}]")

        self.assertTrue(result["success"])
        self.assertIn("ciprofloxacin", result["recognized_drug"].lower())
        self.assertGreaterEqual(result["confidence"], 0.70)

    def test_06_non_medical_image(self):
        """Test rejection of non-medical image (MacBook Pro Laptop / Keyboard)."""
        lines = [
            "Apple MacBook Pro 16-inch M3 Max",
            "Magic Keyboard with Touch ID - Space Black",
            "Designed by Apple in California"
        ]
        img_bytes = create_packaging_image(lines, bg="#F0F0F0")
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 6: NON-MEDICAL IMAGE (KEYBOARD / LAPTOP) ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Rejection Message: {result['message']}")

        self.assertFalse(result["success"])
        self.assertIsNone(result["recognized_drug"])
        self.assertEqual(len(result["candidates"]), 0)
        self.assertIn("No medication could be detected", result["message"])

    def test_07_blurry_image(self):
        """Test handling of blurry / illegible image."""
        lines = [
            "Xxxxxxx 250mg",
            "Batch 0000"
        ]
        img_bytes = create_packaging_image(lines, blur=True)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 7: BLURRY / ILLEGIBLE IMAGE ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Detected Medication: {result['recognized_drug']}")
        print(f"Confidence: {result['confidence']}")
        print(f"System Message: {result['message']}")

        self.assertFalse(result["success"])
        self.assertIsNone(result["recognized_drug"])
        # Must never default or guess Atorvastatin or Warfarin
        self.assertNotIn(result["recognized_drug"], ["Atorvastatin", "Warfarin"])

    def test_08_multiple_medications_candidate_list(self):
        """Test detection of multiple drugs returning candidate list for user selection."""
        lines = [
            "COMBINATION ANALGESIC PACK",
            "Contains: Paracetamol 500mg and Ibuprofen 200mg",
            "Dual action anti-inflammatory and pain relief"
        ]
        img_bytes = create_packaging_image(lines)
        result = ocr_service.scan_image(img_bytes)

        print("\n--- TEST 8: MULTIPLE MEDICATIONS CANDIDATE LIST ---")
        print(f"Extracted OCR Text: {result['detected_text']}")
        print(f"Primary Recognized Drug: {result['recognized_drug']}")
        print(f"Candidates for Selection: {result['candidates']}")

        self.assertTrue(result["success"])
        self.assertGreaterEqual(len(result["candidates"]), 2)
        candidates_lower = [c.lower() for c in result["candidates"]]
        self.assertTrue(any("paracetamol" in c for c in candidates_lower))
        self.assertTrue(any("ibuprofen" in c for c in candidates_lower))

    def test_09_api_endpoint_multipart_upload(self):
        """Test POST /api/ocr/scan via multipart/form-data upload."""
        lines = [
            "PARACETAMOL 500mg TABLETS IP",
            "Oral Suspension / Tablets"
        ]
        img_bytes = create_packaging_image(lines)
        resp = self.client.post(
            "/api/ocr/scan",
            files={"file": ("tablet.jpg", io.BytesIO(img_bytes), "image/jpeg")}
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["recognized_drug"], "Paracetamol")

    def test_10_api_endpoint_base64_upload(self):
        """Test POST /api/ocr/scan via base64 JSON payload."""
        lines = [
            "WARFARIN SODIUM 5MG TABLETS",
            "Oral Anticoagulant"
        ]
        img_bytes = create_packaging_image(lines)
        b64 = f"data:image/jpeg;base64,{base64.b64encode(img_bytes).decode('utf-8')}"
        resp = self.client.post(
            "/api/ocr/scan",
            json={"image_base64": b64}
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["recognized_drug"], "Warfarin")


if __name__ == "__main__":
    unittest.main()
