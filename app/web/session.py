from __future__ import annotations
from typing import Optional, Dict, Any

TOKEN_KEY = "access_token"
USER_KEY = "user"

def set_token(session: dict, token: str) -> None:
    session[TOKEN_KEY] = token

def get_token(session: dict) -> Optional[str]:
    return session.get(TOKEN_KEY)

def clear_auth(session: dict) -> None:
    session.pop(TOKEN_KEY, None)
    session.pop(USER_KEY, None)

def set_user(session: dict, user: Dict[str, Any]) -> None:
    session[USER_KEY] = user

def get_user(session: dict) -> Optional[Dict[str, Any]]:
    return session.get(USER_KEY)
