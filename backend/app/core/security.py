"""Security helpers: Argon2 password hashing and JWT access tokens.

- Passwords are hashed with the Argon2 low-level API (type ID).
- Access tokens are JWT signed with ``SECRET_KEY`` and expire after
  ``ACCESS_TOKEN_EXPIRE_MINUTES`` (24 hours by default).
"""

import os
from uuid import uuid4
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import low_level
from pydantic import BaseModel

from app.core.config import settings

ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
_ARGON2_TYPE = low_level.Type.ID


class TokenPayload(BaseModel):
    """Decoded JWT claims."""

    sub: str
    role: str
    iat: int
    exp: int
    jti: str


_revoked_tokens: set[str] = set()


def revoke_token(jti: str) -> None:
    _revoked_tokens.add(jti)


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using Argon2 and return the encoded hash."""
    secret = plain_password.encode("utf-8")
    encoded = low_level.hash_secret(
        secret,
        os.urandom(16),
        time_cost=3,
        memory_cost=65536,
        parallelism=1,
        hash_len=32,
        type=_ARGON2_TYPE,
    )
    return encoded.decode("ascii")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against an Argon2 hash. Returns False on any error."""
    try:
        low_level.verify_secret(hashed_password.encode("utf-8"), plain_password.encode("utf-8"), _ARGON2_TYPE)
        return True
    except Exception:
        return False


def create_access_token(subject: str, role: str) -> str:
    """Create a signed JWT access token for the given user id/subject and role."""
    now = datetime.now(timezone.utc)
    issued_at = int(now.timestamp())
    expires_at = int((now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp())
    payload = {"sub": subject, "role": role, "iat": issued_at, "exp": expires_at, "jti": str(uuid4())}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> TokenPayload | None:
    """Decode and validate a JWT access token. Returns ``None`` if invalid/expired."""
    try:
        claims = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        if claims.get("jti") in _revoked_tokens:
            return None
        return TokenPayload(
            sub=str(claims["sub"]),
            role=str(claims["role"]),
            iat=int(claims["iat"]),
            exp=int(claims["exp"]),
            jti=str(claims["jti"]),
        )
    except Exception:
        return None
