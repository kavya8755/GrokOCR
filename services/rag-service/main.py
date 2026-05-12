from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger


configure_logging(settings.log_level)
log = get_logger(service="rag-service")

app = FastAPI(title="GrokOCR RAG Service", version="0.1.0")


class QueryRequest(BaseModel):
    query: str
    tenant_id: str = "default"
    top_k: int = 5


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/query")
async def query(req: QueryRequest) -> dict[str, Any]:
    # MVP stub: returns empty results. Next iteration wires Qdrant + embeddings + citations.
    return {"query": req.query, "results": [], "citations": []}

