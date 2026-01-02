from __future__ import annotations
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_302_FOUND

from app.deps import ensure_user, get_api
from app.web.flash import flash
from app.web.templates import templates, inject_globals
from app.web.session import get_token

router = APIRouter(prefix="/admin", tags=["admin"])

async def _require_admin(request: Request):
    user = await ensure_user(request)
    if not user:
        raise PermissionError("login_required")
    if user.get("role") != "admin":
        raise PermissionError("admin_required")
    return user

@router.get("/queue")
async def review_queue(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    queue = await api.get_list(token, "review_queue")
    ctx = {"request": request, "user": user, "queue": queue, **inject_globals(request.session)}
    return templates.TemplateResponse("admin/review_queue.html", ctx)

@router.post("/decide")
async def decide(request: Request, application_id: int = Form(...), decision: str = Form(...), reason: str = Form("")):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        await api.post_json(token, "decisions", {"application_id": application_id, "decision": decision, "reason": reason})
        flash(request.session, "Keputusan berhasil disimpan.", "success")
    except Exception as e:
        flash(request.session, f"Gagal simpan keputusan: {e}", "error")
    return RedirectResponse("/admin/queue", status_code=HTTP_302_FOUND)

@router.get("/announcements")
async def announcements_manage(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    anns = await api.get_list(token, "announcements")
    periods = await api.get_list(token, "scholarship_periods")
    ctx = {"request": request, "user": user, "announcements": anns, "periods": periods, **inject_globals(request.session)}
    return templates.TemplateResponse("admin/announcements_manage.html", ctx)

@router.post("/announcements")
async def announcements_create(request: Request, title: str = Form(...), content: str = Form(""), period_id: int = Form(...)):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        await api.post_json(token, "announcements_create", {"title": title, "content": content, "period_id": period_id})
        flash(request.session, "Pengumuman dibuat.", "success")
    except Exception as e:
        flash(request.session, f"Gagal membuat pengumuman: {e}", "error")
    return RedirectResponse("/admin/announcements", status_code=HTTP_302_FOUND)

@router.post("/announcements/{ann_id}/delete")
async def announcements_delete(request: Request, ann_id: int):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        await api.delete(token, "announcements_delete", id=ann_id)
        flash(request.session, "Pengumuman dihapus.", "success")
    except Exception as e:
        flash(request.session, f"Gagal hapus: {e}", "error")
    return RedirectResponse("/admin/announcements", status_code=HTTP_302_FOUND)

@router.get("/metrics")
async def metrics(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    metrics = await api.get_list(token, "dashboard_metrics")
    ctx = {"request": request, "user": user, "metrics": metrics, **inject_globals(request.session)}
    return templates.TemplateResponse("admin/metrics.html", ctx)

@router.get("/notifications")
async def admin_notifications(request: Request):
    # uses same notifications endpoint
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    if user.get("role") != "admin":
        flash(request.session, "Halaman ini hanya untuk admin.", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    notifs = await api.get_list(token, "notifications")
    ctx = {"request": request, "user": user, "notifications": notifs, **inject_globals(request.session)}
    return templates.TemplateResponse("admin/notifications.html", ctx)
