"""
API Route for Optical Character Recognition (OCR) Medication Scanner.
Provides POST /api/ocr/scan supporting direct file uploads (multipart/form-data)
and JSON base64 payloads seamlessly.
"""
import base64
from typing import Optional, List
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

from app.services.ocr_service import ocr_service

router = APIRouter(prefix="/api/ocr", tags=["OCR Scanner"])


class OCRScanResponse(BaseModel):
    success: bool
    detected_text: str
    recognized_drug: Optional[str] = None
    confidence: float
    candidates: List[str]
    message: str
    error_code: Optional[str] = None


@router.post("/scan", response_model=OCRScanResponse)
async def scan_medication_image(request: Request):
    """
    Accepts an uploaded image file (multipart/form-data) or JSON body containing
    image_base64, executes real OCR text extraction and pharmaceutical compound
    identification, and returns recognized medication details.
    """
    content_type = request.headers.get("content-type", "")
    image_bytes: Optional[bytes] = None

    if "multipart/form-data" in content_type:
        form = await request.form()
        uploaded_file = form.get("file")
        if uploaded_file and hasattr(uploaded_file, "read"):
            image_bytes = await uploaded_file.read()
    else:
        try:
            body = await request.json()
            raw_b64 = body.get("image_base64") if isinstance(body, dict) else None
            if raw_b64:
                if "," in raw_b64:
                    raw_b64 = raw_b64.split(",", 1)[1]
                image_bytes = base64.b64decode(raw_b64)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON or base64 image data.")

    if not image_bytes or len(image_bytes) < 32:
        raise HTTPException(
            status_code=400,
            detail="No valid image data provided. Please upload an image file or provide image_base64."
        )

    result = ocr_service.scan_image(image_bytes)
    return result
