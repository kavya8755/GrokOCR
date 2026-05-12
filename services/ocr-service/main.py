from __future__ import annotations

from typing import Any

from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger


configure_logging(settings.log_level)
log = get_logger(service="ocr-service")

app = FastAPI(title="GrokOCR OCR Service", version="0.1.0")


class OCRResult(BaseModel):
    engine: str
    text: str
    meta: dict[str, Any] = {}


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/extract", response_model=OCRResult)
async def extract(file: UploadFile = File(...)) -> OCRResult:
    """
    MVP: stub OCR extraction.
    Production: preprocessing (denoise/skew/enhance/page split) + olmOCR primary
    with PaddleOCR/Tesseract fallbacks. This endpoint returns an interface-stable
    payload used by the pipeline and tests.
    """
    data = await file.read()
    # Stub: return placeholder. The worker will wire real engines.
    text = f"[OCR_STUB] filename={file.filename} bytes={len(data)}"
    return OCRResult(engine="stub", text=text, meta={"content_type": file.content_type})

