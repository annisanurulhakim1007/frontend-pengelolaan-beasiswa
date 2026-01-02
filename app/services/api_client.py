from __future__ import annotations
from typing import Any, Dict, Optional, Tuple, Union
import httpx

from app.core import config
from app.services.endpoints import ENDPOINTS
from app.services.mock_api import MockAPI

class APIError(Exception):
    def __init__(self, message: str, status_code: int = 0, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload

class APIClient:
    """Small adapter to call the real API or the Mock API."""

    def __init__(self):
        self._mock = MockAPI() if config.API_BASE_URL == "mock" else None

    def _full_url(self, path: str) -> str:
        base = config.API_BASE_URL
        prefix = config.API_PREFIX.rstrip("/")
        path = path if path.startswith("/") else "/" + path
        return f"{base}{prefix}{path}"

    async def login(self, username: str, password: str) -> Dict[str, Any]:
        if self._mock:
            return self._mock.login(username, password)

        url = self._full_url(ENDPOINTS["login"])
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(
                url,
                data={"username": username, "password": password},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )

        if r.status_code >= 400:
            raise APIError("Login gagal. Username/NIM atau password salah.", r.status_code, _safe_json(r))

        return r.json()

    async def me(self, token: str) -> Dict[str, Any]:
        if self._mock:
            return self._mock.me(token)
        url = self._full_url(ENDPOINTS["me"])
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url, headers=_auth(token))
        if r.status_code == 401:
            raise APIError("Sesi habis / unauthorized.", r.status_code, _safe_json(r))
        if r.status_code >= 400:
            raise APIError("Gagal mengambil profil.", r.status_code, _safe_json(r))
        return r.json()

    async def get_list(self, token: str, key: str, params: Optional[Dict[str, Any]] = None) -> Any:
        if self._mock:
            return await _mock_list(self._mock, key, token, params)
        url = self._full_url(ENDPOINTS[key])
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url, headers=_auth(token), params=params or {})
        if r.status_code >= 400:
            raise APIError(f"Gagal mengambil data: {key}", r.status_code, _safe_json(r))
        return r.json()

    async def post_json(self, token: str, key: str, payload: Dict[str, Any]) -> Any:
        if self._mock:
            return await _mock_post(self._mock, key, token, payload)
        url = self._full_url(ENDPOINTS[key])
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(url, headers=_auth(token), json=payload)
        if r.status_code >= 400:
            raise APIError("Request gagal.", r.status_code, _safe_json(r))
        return r.json()

    async def delete(self, token: str, key: str, **path_params: Any) -> Any:
        if self._mock:
            if key == "announcements_delete":
                return self._mock.announcements_delete(token, int(path_params["id"]))
            raise APIError("Mock delete belum tersedia.", 0, None)
        path = ENDPOINTS[key].format(**path_params)
        url = self._full_url(path)
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.delete(url, headers=_auth(token))
        if r.status_code >= 400:
            raise APIError("Delete gagal.", r.status_code, _safe_json(r))
        return r.json()

    async def upload_document(self, token: str, application_id: int, requirement_id: int, filename: str, file_bytes: bytes) -> Any:
        if self._mock:
            return self._mock.upload_document(token, {
                "application_id": application_id,
                "requirement_id": requirement_id,
                "filename": filename,
            })
        url = self._full_url(ENDPOINTS["documents_upload"])
        files = {"file": (filename, file_bytes)}
        data = {"application_id": str(application_id), "requirement_id": str(requirement_id)}
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, headers=_auth(token), data=data, files=files)
        if r.status_code >= 400:
            raise APIError("Upload gagal.", r.status_code, _safe_json(r))
        return r.json()

def _auth(token: str) -> Dict[str, str]:
    return {"Authorization": f"Bearer {token}"}

def _safe_json(r: httpx.Response):
    try:
        return r.json()
    except Exception:
        return {"text": r.text}

async def _mock_list(mock, key: str, token: str, params: Optional[Dict[str, Any]]):
    if key == "scholarship_types":
        return mock.get_types(token)
    if key == "scholarship_periods":
        return mock.get_periods(token)
    if key == "requirements":
        return mock.get_requirements(token)
    if key == "student_applications":
        return mock.student_applications(token)
    if key == "review_queue":
        return mock.review_queue(token)
    if key == "announcements":
        return mock.announcements(token)
    if key == "notifications":
        return mock.notifications(token)
    if key == "application_status":
        return mock.application_status(token, int((params or {}).get("application_id", 0)))
    if key == "status_history":
        return mock.status_history(token, int((params or {}).get("application_id", 0)))
    if key == "dashboard_metrics":
        return mock.dashboard_metrics(token)
    raise APIError(f"Mock list belum tersedia untuk: {key}", 0, None)

async def _mock_post(mock, key: str, token: str, payload: Dict[str, Any]):
    if key == "applications_create":
        return mock.create_application(token, payload)
    if key == "decisions":
        return mock.decide(token, payload)
    if key == "announcements_create":
        return mock.announcements_create(token, payload)
    if key == "notifications_mark_read":
        # payload contains id
        return mock.notifications_mark_read(token, int(payload["id"]))
    raise APIError(f"Mock post belum tersedia untuk: {key}", 0, None)
