from __future__ import annotations
from fastapi import Request
from app.services.api_client import APIClient, APIError
from app.web.session import get_token, get_user, set_user, clear_auth
from app.web.flash import flash

_api_singleton: APIClient | None = None

def get_api() -> APIClient:
    global _api_singleton
    if _api_singleton is None:
        _api_singleton = APIClient()
    return _api_singleton

async def ensure_user(request: Request) -> dict | None:
    """Loads user into session if token exists; returns user dict or None."""
    token = get_token(request.session)
    if not token:
        return None
    user = get_user(request.session)
    if user:
        return user
    api = get_api()
    try:
        me = await api.me(token)
        set_user(request.session, me)
        return me
    except APIError:
        clear_auth(request.session)
        return None

def require_login(request: Request) -> None:
    if not get_token(request.session):
        raise PermissionError("login_required")

def require_admin(request: Request) -> None:
    user = get_user(request.session) or {}
    if user.get("role") != "admin":
        raise PermissionError("admin_required")
