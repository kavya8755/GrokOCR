from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI
from pydantic import BaseModel

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger


configure_logging(settings.log_level)
log = get_logger(service="agents-service")

app = FastAPI(title="GrokOCR Agents Service", version="0.1.0")

AgentId = Literal["hr", "it", "treasury", "credit", "investment", "sales", "compliance"]


class AgentRequest(BaseModel):
    agent_id: AgentId
    message: str
    session_id: str


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/invoke")
async def invoke(req: AgentRequest) -> dict[str, Any]:
    # MVP stub; next iteration wires LangGraph graphs + tool calling + RAG retrieval + memory/state.
    return {
        "agent_id": req.agent_id,
        "session_id": req.session_id,
        "reply": f"[AGENT_STUB:{req.agent_id}] Received: {req.message}",
    }


# %%
