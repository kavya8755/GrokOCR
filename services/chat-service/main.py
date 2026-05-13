from __future__ import annotations

import asyncio
import json
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from redis.asyncio import Redis

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger
from grokocr_shared.security import verify_jwt

from llm.llm_manager import LLMManager
from llm.prompt_router import Department, system_prompt_for


configure_logging(settings.log_level)
log = get_logger(service="chat-service")

app = FastAPI(title="GrokOCR Chat Service", version="0.1.0")
llm = LLMManager()

#Change the main file to use the new LLMManager and system prompt routing based on department. The /completion endpoint should take a department, message, and session_id, retrieve the conversation history from Redis, and return a completion from the LLM. The /ws endpoint should handle WebSocket connections for streaming chat completions, including authentication via JWT and routing messages to the appropriate system prompt based on department.
def redis_client() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=True)


class ChatRequest(BaseModel):
    department: Department = "general"
    message: str
    session_id: str


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/completion")
async def completion(req: ChatRequest) -> dict[str, Any]:
    system = system_prompt_for(req.department)
    r = redis_client()
    key = f"chat:history:{req.session_id}"
    history_raw = await r.lrange(key, 0, 50)
    conversation = [json.loads(x) for x in reversed(history_raw)] if history_raw else []

    result = await llm.complete_text(system=system, user=req.message, conversation=conversation)
    assistant_text = (
        result.get("choices", [{}])[0].get("message", {}).get("content") or ""
    )

    # store last messages (simple rolling window)
    await r.lpush(key, json.dumps({"role": "user", "content": req.message}))
    await r.lpush(key, json.dumps({"role": "assistant", "content": assistant_text}))
    await r.ltrim(key, 0, 100)
    await r.expire(key, 60 * 60 * 24 * 7)

    return {"text": assistant_text, "raw": result}


@app.websocket("/ws")
async def ws_chat(ws: WebSocket):
    await ws.accept()
    try:
        auth = ws.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            await ws.close(code=4401)
            return
        claims = verify_jwt(auth.removeprefix("Bearer ").strip())
        await ws.send_json({"type": "auth_ok", "sub": claims.get("sub")})

        while True:
            msg = await ws.receive_json()
            department: Department = msg.get("department", "general")
            session_id: str = msg.get("session_id", "default")
            user_text: str = msg.get("message", "")

            system = system_prompt_for(department)
            # For MVP: no tool-calling and no RAG yet; the RAG service will be wired next.
            messages = [{"role": "system", "content": system}, {"role": "user", "content": user_text}]

            await ws.send_json({"type": "stream_start"})
            try:
                async for line in llm.grok.stream_chat_completion_events(messages=messages):
                    # passthrough raw SSE lines; frontend parses `data:` chunks
                    await ws.send_json({"type": "sse", "line": line})
                await ws.send_json({"type": "stream_end"})
            except Exception as e:
                log.exception("stream_failed")
                await ws.send_json({"type": "error", "message": str(e)})
    except WebSocketDisconnect:
        return

