from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from jose import jwt

from grokocr_shared.config import settings


@dataclass(frozen=True)
class TokenClaims:
    sub: str
    tenant_id: str
    roles: list[str]
    permissions: list[str]


def sign_jwt(claims: dict[str, Any]) -> str:
    if not settings.jwt_private_key_pem:
        # Dev-only fallback; in production provide RSA/ECDSA keys.
        secret = "dev-secret"
        return jwt.encode(claims, secret, algorithm="HS256")
    return jwt.encode(claims, settings.jwt_private_key_pem, algorithm="RS256")


def verify_jwt(token: str) -> dict[str, Any]:
    opts = {"verify_aud": True, "verify_iss": True}
    if not settings.jwt_public_key_pem:
        secret = "dev-secret"
        return jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options=opts,
        )
    return jwt.decode(
        token,
        settings.jwt_public_key_pem,
        algorithms=["RS256"],
        audience=settings.jwt_audience,
        issuer=settings.jwt_issuer,
        options=opts,
    )


def build_access_token(*, sub: str, tenant_id: str, roles: list[str], permissions: list[str]) -> str:
    now = int(time.time())
    payload = {
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "exp": now + settings.jwt_ttl_seconds,
        "sub": sub,
        "tenant_id": tenant_id,
        "roles": roles,
        "permissions": permissions,
    }
    return sign_jwt(payload)

