from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from celery import Celery

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger


configure_logging(settings.log_level)
log = get_logger(service="worker")

celery_app = Celery("grokocr-worker", broker=settings.redis_url, backend=settings.redis_url)

# Example task, replace with actual document processing pipeline tasks.
@celery_app.task(name="pipeline.process_document")
def process_document(document_id: str, stored_path: str) -> dict[str, Any]:
    """
    MVP: placeholder pipeline task.
    Production: orchestrates preprocessing -> OCR -> multimodal reasoning -> structured JSON -> store.
    """
    p = Path(stored_path)
    if not p.exists():
        raise FileNotFoundError(stored_path)
    size = p.stat().st_size
    log.info("process_document", document_id=document_id, stored_path=stored_path, bytes=size)
    return {"document_id": document_id, "stored_path": stored_path, "bytes": size, "status": "queued"}

