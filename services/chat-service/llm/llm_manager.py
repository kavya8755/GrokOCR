from __future__ import annotations

from typing import Any

from grokocr_shared.logging import get_logger

from .grok_client import GrokClient


log = get_logger(component="llm-manager")


class LLMManager:
    def __init__(self) -> None:
        self.grok = GrokClient()

    async def complete_text(
        self,
        *,
        system: str,
        user: str,
        conversation: list[dict[str, Any]] | None = None,
        tools: list[dict[str, Any]] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
        if conversation:
            messages.extend(conversation)
        messages.append({"role": "user", "content": user})
        return await self.grok.chat_completion(messages=messages, tools=tools, response_format=response_format)

