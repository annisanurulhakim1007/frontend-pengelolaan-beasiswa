from __future__ import annotations
from fastapi.templating import Jinja2Templates
from app.web.flash import pop_flashes

templates = Jinja2Templates(directory="app/templates")

def inject_globals(session: dict) -> dict:
    return {
        "flashes": pop_flashes(session),
    }
