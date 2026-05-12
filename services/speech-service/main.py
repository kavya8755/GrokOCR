from __future__ import annotations

from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger


configure_logging(settings.log_level)
log = get_logger(service="speech-service")

app = FastAPI(title="GrokOCR Speech Service", version="0.1.0")


class TranscribeResponse(BaseModel):
    text: str
    language: str | None = None
    model: str = "stub"


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/transcribe", response_model=TranscribeResponse)
async def transcribe(audio: UploadFile = File(...)) -> TranscribeResponse:
    """
    MVP stub; production uses Whisper large-v3 (batch + streaming).
    """
    data = await audio.read()
    return TranscribeResponse(text=f"[STT_STUB] filename={audio.filename} bytes={len(data)}")

