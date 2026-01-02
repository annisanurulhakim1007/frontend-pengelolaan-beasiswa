from __future__ import annotations
from typing import List, Dict, Any

def flash(session: dict, message: str, category: str = "info") -> None:
    session.setdefault("_flashes", []).append({"message": message, "category": category})

def pop_flashes(session: dict) -> List[Dict[str, Any]]:
    return session.pop("_flashes", [])
