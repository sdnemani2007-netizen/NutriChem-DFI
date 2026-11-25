
import base64
import io
from unittest.mock import patch

from PIL import Image
from fastapi.testclient import TestClient

from app.main import app
from app.services.ocr_service import OCRService, ocr_service

client = TestClient(app)


def mock_result():
    return {
        "is_medication": True,
        "detected_text": "PARACETAMOL TABLETS",
        "recognized_drug": "Paracetamol",
        "confidence": 0.92,
        "candidates": ["Paracetamol"]
    }


def sample_image():
    buffer = io.BytesIO()
    Image.new("RGB", (600, 220), "white").save(
        buffer, format="JPEG"
    )
    return buffer.getvalue()


def test_empty_image():
    result = ocr_service.scan_image(b"")
    assert result["success"] is False


def test_invalid_image():
    result = ocr_service.scan_image(b"x" * 100)
    assert result["success"] is False


def test_valid_medication():
    result = ocr_service._post_process_ocr(mock_result())
    assert result["success"] is True
    assert result["recognized_drug"] == "Paracetamol"


def test_confidence_preserved():
    raw = mock_result()
    raw["confidence"] = 0.72
    result = ocr_service._post_process_ocr(raw)
    assert result["confidence"] == 0.72


def test_low_confidence_rejected():
    raw = mock_result()
    raw["confidence"] = 0.30
    result = ocr_service._post_process_ocr(raw)
    assert result["success"] is False
    assert result["recognized_drug"] is None


def test_non_medical_image():
    result = ocr_service._post_process_ocr({
        "is_medication": False,
        "detected_text": "Laptop Keyboard",
        "recognized_drug": None,
        "confidence": 0.0,
        "candidates": []
    })
    assert result["success"] is False
    assert result["recognized_drug"] is None
    assert result["candidates"] == []


def test_multiple_medications():
    raw = mock_result()
    raw["detected_text"] = "Paracetamol and Ibuprofen"
    raw["candidates"] = ["Paracetamol", "Ibuprofen"]
    result = ocr_service._post_process_ocr(raw)
    assert result["success"] is True
    assert "Paracetamol" in result["candidates"]
    assert "Ibuprofen" in result["candidates"]


def test_service_unavailable():
    result = ocr_service._post_process_ocr({
        "service_unavailable": True
    })
    assert result["success"] is False
    assert result["error_code"] == "OCR_SERVICE_UNAVAILABLE"
    assert result["recognized_drug"] is None


def test_multipart_upload():
    with patch.object(
        ocr_service,
        "_call_gemini_vision",
        return_value=mock_result()
    ):
        response = client.post(
            "/api/ocr/scan",
            files={
                "file": (
                    "sample.jpg",
                    sample_image(),
                    "image/jpeg"
                )
            }
        )
        assert response.status_code == 200
        assert response.json()["success"] is True
        assert response.json()["recognized_drug"] == "Paracetamol"


def test_base64_upload():
    encoded = base64.b64encode(sample_image()).decode()

    with patch.object(
        ocr_service,
        "_call_gemini_vision",
        return_value=mock_result()
    ):
        response = client.post(
            "/api/ocr/scan",
            json={
                "image_base64":
                    f"data:image/jpeg;base64,{encoded}"
            }
        )
        assert response.status_code == 200
        assert response.json()["success"] is True
        assert response.json()["recognized_drug"] == "Paracetamol"


def test_missing_gemini_client():
    service = OCRService()
    service.client = None
    service.api_key = None

    result = service.scan_image(sample_image())

    assert result["success"] is False
    assert result["error_code"] == "OCR_SERVICE_UNAVAILABLE"
    assert result["recognized_drug"] is None


def test_api_outage_response():
    with patch.object(
        ocr_service,
        "_call_gemini_vision",
        return_value={"service_unavailable": True}
    ):
        response = client.post(
            "/api/ocr/scan",
            files={
                "file": (
                    "sample.jpg",
                    sample_image(),
                    "image/jpeg"
                )
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "OCR_SERVICE_UNAVAILABLE"
        assert data["recognized_drug"] is None
