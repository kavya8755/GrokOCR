from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger
from grokocr_shared.utils import sha256_bytes


configure_logging(settings.log_level)
log = get_logger(service="doc-service")

app = FastAPI(title="GrokOCR Document Service", version="0.1.0")


class UploadResponse(BaseModel):
    document_id: str
    sha256: str
    filename: str
    content_type: str
    size_bytes: int
    stored_path: str
    created_at: datetime


def base_store() -> Path:
    p = Path(settings.object_store_base_path)
    p.mkdir(parents=True, exist_ok=True)
    return p


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)) -> UploadResponse:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty file")
    digest = sha256_bytes(data)
    doc_id = digest[:24]
    ext = Path(file.filename or "upload.bin").suffix or ".bin"
    stored = base_store() / f"{doc_id}{ext}"
    stored.write_bytes(data)
    log.info("uploaded", document_id=doc_id, filename=file.filename, bytes=len(data))
    return UploadResponse(
        document_id=doc_id,
        sha256=digest,
        filename=file.filename or stored.name,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(data),
        stored_path=str(stored),
        created_at=datetime.utcnow(),
    )

