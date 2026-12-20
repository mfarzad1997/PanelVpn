"""Authentication API endpoints: login, logout, me.

JWT Bearer tokens are issued on login and validated on protected routes.
"""

import time
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import bearer_scheme, get_current_user, get_db
from app.core.security import create_access_token, decode_access_token, revoke_token, verify_password
from app.models.user import User

router = APIRouter()

# Simple in-memory login rate limit (per IP). Good enough for MVP/single instance.
_LOGIN_WINDOW_SECONDS = 300
_LOGIN_MAX_ATTEMPTS = 10
_login_attempts: dict[str, deque[float]] = defaultdict(deque)


def _check_login_rate_limit(ip: str) -> None:
    now = time.time()
    q = _login_attempts[ip]
    while q and now - q[0] > _LOGIN_WINDOW_SECONDS:
        q.popleft()
    if len(q) >= _LOGIN_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later.",
        )


def _record_login_failure(ip: str) -> None:
    _login_attempts[ip].append(time.time())


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


@router.post("/auth/login", response_model=TokenResponse, summary="Login")
def login(request: LoginRequest, http_request: Request, session: Session = Depends(get_db)) -> TokenResponse:
    client_ip = http_request.client.host if http_request.client else "unknown"
    _check_login_rate_limit(client_ip)

    # Generic error to avoid user enumeration.
    user = session.query(User).filter(User.email == request.email).first()
    if user is None or not verify_password(request.password, user.hashed_password):
        _record_login_failure(client_ip)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not user.is_active:
        _record_login_failure(client_ip)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is suspended")

    access_token = create_access_token(subject=str(user.id), role=user.role)
    return TokenResponse(access_token=access_token, token_type="bearer", role=user.role)


@router.post("/auth/logout", response_model=dict)
def logout(credentials=Depends(bearer_scheme)) -> dict:
    """Revoke the presented access token until its normal expiry."""
    if credentials is not None:
        payload = decode_access_token(credentials.credentials)
        if payload is not None:
            revoke_token(payload.jti)
    return {"message": "Logged out"}


@router.get("/auth/me")
def get_me(user: User = Depends(get_current_user)) -> dict:
    return {"id": str(user.id), "email": user.email, "role": user.role}
