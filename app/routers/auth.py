from __future__ import annotations
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_302_FOUND

from app.services.api_client import APIError
from app.deps import get_api
from app.web.session import set_token, clear_auth, set_user
from app.web.flash import flash
from app.web.templates import templates, inject_globals

router = APIRouter()

@router.get("/login")
async def login_page(request: Request):
    ctx = {"request": request, **inject_globals(request.session)}
    return templates.TemplateResponse("auth/login.html", ctx)

@router.post("/login")
async def login_action(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    api = get_api()
    try:
        data = await api.login(username=username, password=password)
        token = data.get("access_token") or data.get("token") or data.get("accessToken")
        if not token:
            flash(request.session, "Login berhasil tapi token tidak ditemukan di response.", "error")
            return RedirectResponse("/login", status_code=HTTP_302_FOUND)

        set_token(request.session, token)
        me = await api.me(token)
        set_user(request.session, me)
        flash(request.session, f"Selamat datang, {me.get('name','User')}!", "success")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)

    except APIError as e:
        flash(request.session, f"{e}", "error")
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)

@router.post("/logout")
async def logout(request: Request):
    clear_auth(request.session)
    flash(request.session, "Kamu sudah logout.", "info")
    return RedirectResponse("/login", status_code=HTTP_302_FOUND)
