from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Literal, Optional

import httpx
from tenacity import AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

from grokocr_shared.config import settings
from grokocr_shared.logging import get_logger


log = get_logger(component="grok-client")


class GrokAPIError(RuntimeError):
    pass


class GrokClient:
    """
    Grok API wrapper.

    Assumption (common in enterprise): Grok exposes an OpenAI-compatible surface
    for chat/completions at `${GROK_BASE_URL}/chat/completions`.
    If your Grok deployment differs, adjust only this file.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_s: int | None = None,
        max_retries: int | None = None,
    ) -> None:
        self.api_key = api_key or settings.grok_api_key
        self.base_url = (base_url or settings.grok_base_url).rstrip("/")
        self.timeout_s = timeout_s or settings.grok_timeout_seconds
        self.max_retries = max_retries or settings.grok_max_retries

        if not self.api_key:
            log.warning("missing_grok_api_key")

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    async def chat_completion(
        self,
        *,
        messages: list[dict[str, Any]],
        model: str | None = None,
        temperature: float = 0.2,
        max_tokens: int | None = None,
        response_format: dict[str, Any] | None = None,
        tools: list[dict[str, Any]] | None = None,
        tool_choice: Any | None = None,
        stream: bool = False,
    ) -> dict[str, Any]:
        url = f"{self.base_url}/chat/completions"
        payload: dict[str, Any] = {
            "model": model or settings.grok_model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if response_format is not None:
            payload["response_format"] = response_format
        if tools is not None:
            payload["tools"] = tools
        if tool_choice is not None:
            payload["tool_choice"] = tool_choice

        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential_jitter(initial=0.5, max=8),
            retry=retry_if_exception_type((httpx.TimeoutException, httpx.TransportError, GrokAPIError)),
            reraise=True,
        ):
            with attempt:
                async with httpx.AsyncClient(timeout=self.timeout_s) as client:
                    r = await client.post(url, headers=self._headers(), json=payload)
                    if r.status_code >= 400:
                        raise GrokAPIError(f"grok_error status={r.status_code} body={r.text[:500]}")
                    return r.json()

        raise GrokAPIError("unreachable")

    async def stream_chat_completion_events(
        self,
        *,
        messages: list[dict[str, Any]],
        model: str | None = None,
        temperature: float = 0.2,
        tools: list[dict[str, Any]] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> AsyncIterator[str]:
        """
        Yields server-sent events (raw lines) from an OpenAI-compatible streaming endpoint.
        Downstream can parse 'data: {...}' chunks or pass through to WebSocket.
        """
        url = f"{self.base_url}/chat/completions"
        payload: dict[str, Any] = {
            "model": model or settings.grok_model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
        }
        if tools is not None:
            payload["tools"] = tools
        if response_format is not None:
            payload["response_format"] = response_format

        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("POST", url, headers=self._headers(), json=payload) as resp:
                if resp.status_code >= 400:
                    body = await resp.aread()
                    raise GrokAPIError(f"grok_stream_error status={resp.status_code} body={body[:500]!r}")
                async for line in resp.aiter_lines():
                    if line:
                        yield line

