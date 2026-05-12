from __future__ import annotations

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import httpx

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger
from grokocr_shared.security import verify_jwt


configure_logging(settings.log_level)
log = get_logger(service="api-gateway")

app = FastAPI(title="GrokOCR API Gateway", version="0.1.0")

SERVICE_MAP = {
    "/auth": "http://auth-service:8001",
    "/chat": "http://chat-service:8002",
    "/docs": "http://doc-service:8003",
    "/ocr": "http://ocr-service:8004",
    "/rag": "http://rag-service:8005",
    "/speech": "http://speech-service:8006",
    "/agents": "http://agents-service:8007",
}


def _target_for(path: str) -> tuple[str, str] | None:
    for prefix, base in SERVICE_MAP.items():
        if path == prefix or path.startswith(prefix + "/"):
            downstream_path = path[len(prefix) :]
            if not downstream_path:
                downstream_path = "/"
            return base, downstream_path
    return None


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.middleware("http")
async def auth_and_proxy(request: Request, call_next):
    if request.url.path in ("/healthz",):
        return await call_next(request)

    target = _target_for(request.url.path)
    if not target:
        return JSONResponse({"error": "unknown route"}, status_code=404)

    base, downstream_path = target

    # Auth: validate JWT for non-auth routes. Auth service itself is open.
    if not request.url.path.startswith("/auth"):
        auth = request.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            return JSONResponse({"error": "missing bearer token"}, status_code=401)
        token = auth.removeprefix("Bearer ").strip()
        try:
            claims = verify_jwt(token)
        except Exception:
            return JSONResponse({"error": "invalid token"}, status_code=401)
        request.state.claims = claims

    body = await request.body()
    headers = dict(request.headers)
    # Forward original path for audit and tracing
    headers["x-forwarded-path"] = request.url.path

    url = f"{base}{downstream_path}"
    if request.url.query:
        url = f"{url}?{request.url.query}"

    async with httpx.AsyncClient(timeout=settings.grok_timeout_seconds) as client:
        resp = await client.request(request.method, url, content=body, headers=headers)

    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers={k: v for k, v in resp.headers.items() if k.lower() in ("content-type",)},
    )

