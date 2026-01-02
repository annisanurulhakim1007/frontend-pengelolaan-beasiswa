from __future__ import annotations
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_302_FOUND

from app.deps import ensure_user
from app.web.templates import templates, inject_globals

router = APIRouter()

@router.get("/")
async def home(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    # route based on role
    if user.get("role") == "admin":
        ctx = {"request": request, "user": user, **inject_globals(request.session)}
        return templates.TemplateResponse("admin/home.html", ctx)
    ctx = {"request": request, "user": user, **inject_globals(request.session)}
    return templates.TemplateResponse("student/home.html", ctx)
