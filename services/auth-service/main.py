from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from grokocr_shared.config import settings
from grokocr_shared.logging import configure_logging, get_logger
from grokocr_shared.security import build_access_token


configure_logging(settings.log_level)
log = get_logger(service="auth-service")

app = FastAPI(title="GrokOCR Auth Service", version="0.1.0")


class LoginRequest(BaseModel):
    username: str
    password: str
    tenant_id: str = "default"


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/login", response_model=LoginResponse)
async def login(req: LoginRequest) -> LoginResponse:
    # Production: replace with enterprise IdP (OIDC/SAML/LDAP), password hashing, lockouts, MFA.
    if not req.username or not req.password:
        raise HTTPException(status_code=400, detail="missing credentials")

    # Simple role mapping for demo
    roles = ["user"]
    if req.username.lower() in ("admin", "superadmin"):
        roles = ["admin"]
    permissions = ["chat:read", "chat:write", "docs:read", "docs:write"]
    if "admin" in roles:
        permissions += ["admin:*", "users:*", "audit:*"]

    token = build_access_token(
        sub=req.username,
        tenant_id=req.tenant_id,
        roles=roles,
        permissions=permissions,
    )
    return LoginResponse(access_token=token)

