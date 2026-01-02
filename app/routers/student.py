from __future__ import annotations
from fastapi import APIRouter, Request, Form, UploadFile, File
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_302_FOUND

from app.deps import ensure_user, get_api
from app.web.flash import flash
from app.web.templates import templates, inject_globals
from app.web.session import get_token, get_user

router = APIRouter(prefix="/student", tags=["student"])

@router.get("/profile")
async def profile(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    ctx = {"request": request, "user": user, **inject_globals(request.session)}
    return templates.TemplateResponse("student/profile.html", ctx)

@router.get("/catalog")
async def catalog(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        types_ = await api.get_list(token, "scholarship_types")
        periods = await api.get_list(token, "scholarship_periods")
        reqs = await api.get_list(token, "requirements")
        ctx = {"request": request, "user": user, "types": types_, "periods": periods, "requirements": reqs, **inject_globals(request.session)}
        return templates.TemplateResponse("student/catalog.html", ctx)
    except Exception as e:
        flash(request.session, f"Gagal memuat katalog: {e}", "error")
        return RedirectResponse("/", status_code=HTTP_302_FOUND)

@router.get("/applications")
async def my_applications(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    apps = await api.get_list(token, "student_applications")
    ctx = {"request": request, "user": user, "apps": apps, **inject_globals(request.session)}
    return templates.TemplateResponse("student/applications.html", ctx)

@router.get("/applications/new")
async def application_new(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    types_ = await api.get_list(token, "scholarship_types")
    periods = await api.get_list(token, "scholarship_periods")
    ctx = {"request": request, "user": user, "types": types_, "periods": periods, **inject_globals(request.session)}
    return templates.TemplateResponse("student/application_new.html", ctx)

@router.post("/applications/new")
async def application_create(
    request: Request,
    scholarship_type_id: int = Form(...),
    period_id: int = Form(...),
    notes: str = Form(""),
):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        await api.post_json(token, "applications_create", {
            "scholarship_type_id": scholarship_type_id,
            "period_id": period_id,
            "notes": notes,
        })
        flash(request.session, "Pengajuan berhasil dibuat.", "success")
        return RedirectResponse("/student/applications", status_code=HTTP_302_FOUND)
    except Exception as e:
        flash(request.session, f"Gagal membuat pengajuan: {e}", "error")
        return RedirectResponse("/student/applications/new", status_code=HTTP_302_FOUND)

@router.get("/documents/upload")
async def document_upload_page(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    apps = await api.get_list(token, "student_applications")
    reqs = await api.get_list(token, "requirements")
    ctx = {"request": request, "user": user, "apps": apps, "requirements": reqs, **inject_globals(request.session)}
    return templates.TemplateResponse("student/document_upload.html", ctx)

@router.post("/documents/upload")
async def document_upload(
    request: Request,
    application_id: int = Form(...),
    requirement_id: int = Form(...),
    file: UploadFile = File(...),
):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        content = await file.read()
        await api.upload_document(token, application_id, requirement_id, file.filename or "file.bin", content)
        flash(request.session, "Dokumen berhasil diunggah.", "success")
        return RedirectResponse("/student/applications", status_code=HTTP_302_FOUND)
    except Exception as e:
        flash(request.session, f"Gagal upload: {e}", "error")
        return RedirectResponse("/student/documents/upload", status_code=HTTP_302_FOUND)

@router.get("/status")
async def status_page(request: Request, application_id: int | None = None):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    apps = await api.get_list(token, "student_applications")
    selected = application_id or (apps[0]["id"] if apps else None)
    status = None
    history = []
    if selected is not None:
        status = await api.get_list(token, "application_status", params={"application_id": selected})
        history = await api.get_list(token, "status_history", params={"application_id": selected})
    ctx = {"request": request, "user": user, "apps": apps, "selected": selected, "status": status, "history": history, **inject_globals(request.session)}
    return templates.TemplateResponse("student/status.html", ctx)

@router.get("/announcements")
async def announcements_page(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    anns = await api.get_list(token, "announcements")
    ctx = {"request": request, "user": user, "announcements": anns, **inject_globals(request.session)}
    return templates.TemplateResponse("student/announcements.html", ctx)

@router.get("/notifications")
async def notifications_page(request: Request):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    notifs = await api.get_list(token, "notifications")
    ctx = {"request": request, "user": user, "notifications": notifs, **inject_globals(request.session)}
    return templates.TemplateResponse("student/notifications.html", ctx)

@router.post("/notifications/{notif_id}/read")
async def mark_notification_read(request: Request, notif_id: int):
    user = await ensure_user(request)
    if not user:
        return RedirectResponse("/login", status_code=HTTP_302_FOUND)
    api = get_api()
    token = get_token(request.session) or ""
    try:
        # some APIs use a specific endpoint; in mock we map with payload id
        await api.post_json(token, "notifications_mark_read", {"id": notif_id})
    except Exception:
        pass
    return RedirectResponse("/student/notifications", status_code=HTTP_302_FOUND)
