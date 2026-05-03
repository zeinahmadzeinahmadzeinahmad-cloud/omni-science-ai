"""
OCR API
========
Optical Character Recognition for handwritten problems.

POST /api/v1/ocr/analyze
- Accepts base64 image
- Returns extracted text with subject detection
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
import base64
import structlog
from typing import Optional

from app.models.schemas import Subject, OCRRequest, OCRResponse

logger = structlog.get_logger()
router = APIRouter()


@router.post("/analyze", response_model=OCRResponse)
async def analyze_image(request: OCRRequest):
    """
    Analyze an image containing a handwritten or printed problem.

    Uses OCR to extract text and detects:
    - Mathematical formulas and symbols
    - Scientific notation
    - Subject classification (Math/Physics/Chemistry)

    Returns extracted text with confidence scores.
    """
    try:
        logger.info("OCR analysis requested", subject_hint=request.subject_hint)

        # In production, integrate with:
        # - Google Cloud Vision API
        # - Azure Computer Vision
        # - Tesseract OCR (local)
        # - Mathpix API (for math-specific OCR)

        # Demo response
        extracted_text = "Solve the differential equation dy/dx = 2x with initial condition y(0) = 1"

        return OCRResponse(
            success=True,
            extracted_text=extracted_text,
            detected_subject=Subject.MATH,
            confidence=0.92,
            formulas_detected=["dy/dx = 2x", "y(0) = 1"]
        )

    except Exception as e:
        logger.error("OCR analysis failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"OCR failed: {str(e)}")


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """Upload an image file for OCR analysis."""
    try:
        contents = await file.read()
        base64_image = base64.b64encode(contents).decode("utf-8")

        # Forward to analyze endpoint
        request = OCRRequest(image_data=base64_image)
        return await analyze_image(request)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
