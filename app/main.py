from __future__ import annotations
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse
from starlette.status import HTTP_302_FOUND

from app.core import config
from app.routers.auth import router as auth_router
from app.routers.common import router as common_router
from app.routers.student import router as student_router
from app.routers.admin import router as admin_router
from app.web.flash import flash

app = FastAPI(title=config.APP_NAME)

app.add_middleware(
    SessionMiddleware,
    secret_key=config.SESSION_SECRET,
    same_site="lax",
    https_only=False,  # set True in production
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth_router)
app.include_router(common_router)
app.include_router(student_router)
app.include_router(admin_router)

@app.exception_handler(PermissionError)
async def permission_error_handler(request: Request, exc: PermissionError):
    # unify our custom guards
    if str(exc) == "login_required":
        flash(request.session, "Silakan login dulu.", "error")
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if str(exc) == "admin_required":
        flash(request.session, "Akses admin diperlukan.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    flash(request.session, "Akses ditolak.", "error")
    return RedirectResponse("/", status_code=HTTP_302_FOUND)
