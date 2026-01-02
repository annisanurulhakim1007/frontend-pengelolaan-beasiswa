from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import datetime as _dt
import itertools
import random

@dataclass
class MockUser:
    id: int
    name: str
    email: str
    role: str  # "student" | "admin"

class MockAPI:
    """In-memory mock backend so the frontend runs even without your real API."""

    def __init__(self):
        self._token_to_user: Dict[str, MockUser] = {}
        self._applications: List[Dict[str, Any]] = []
        self._documents: List[Dict[str, Any]] = []
        self._status_history: Dict[int, List[Dict[str, Any]]] = {}
        self._announcements: List[Dict[str, Any]] = []
        self._notifications: Dict[int, List[Dict[str, Any]]] = {}

        self._id_gen = itertools.count(1)

        # seed catalogs
        self._types = [
            {"id": 1, "name": "Beasiswa Prestasi", "description": "Untuk mahasiswa berprestasi akademik/non-akademik."},
            {"id": 2, "name": "Beasiswa Kebutuhan", "description": "Untuk mahasiswa dengan kendala ekonomi."},
        ]
        self._periods = [
            {"id": 1, "name": "Periode 2026 Ganjil", "start_date": "2026-01-10", "end_date": "2026-02-10"},
            {"id": 2, "name": "Periode 2026 Genap", "start_date": "2026-07-01", "end_date": "2026-08-01"},
        ]
        self._requirements = [
            {"id": 1, "name": "Transkrip Nilai", "type": "pdf", "mandatory": True},
            {"id": 2, "name": "Surat Keterangan Penghasilan", "type": "pdf", "mandatory": False},
            {"id": 3, "name": "KTM", "type": "image/pdf", "mandatory": True},
        ]
        self._announcements = [
            {"id": 1, "title": "Pembukaan Beasiswa Prestasi", "content": "Pendaftaran dibuka sesuai periode.", "period_id": 1, "created_at": "2026-01-02"},
        ]

    def _make_token(self, user: MockUser) -> str:
        token = f"mock-{user.role}-{user.id}-{random.randint(1000,9999)}"
        self._token_to_user[token] = user
        if user.id not in self._notifications:
            self._notifications[user.id] = []
        return token

    def login(self, email: str, password: str) -> Dict[str, Any]:
        # silly but predictable: any password works; email decides role
        role = "admin" if "admin" in email.lower() else "student"
        user = MockUser(id=1 if role=="admin" else 2, name=("Admin" if role=="admin" else "Mahasiswa"), email=email, role=role)
        token = self._make_token(user)
        return {"access_token": token, "token_type": "bearer", "role": role}

    def me(self, token: str) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user:
            raise PermissionError("Unauthorized")
        return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}

    def get_types(self, token: str) -> List[Dict[str, Any]]:
        self.me(token)
        return self._types

    def get_periods(self, token: str) -> List[Dict[str, Any]]:
        self.me(token)
        return self._periods

    def get_requirements(self, token: str) -> List[Dict[str, Any]]:
        self.me(token)
        return self._requirements

    def create_application(self, token: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user:
            raise PermissionError("Unauthorized")
        app_id = next(self._id_gen)
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        app = {
            "id": app_id,
            "student_id": user.id,
            "scholarship_type_id": int(payload.get("scholarship_type_id") or 1),
            "period_id": int(payload.get("period_id") or 1),
            "notes": payload.get("notes") or "",
            "created_at": now,
            "status": "SUBMITTED",
        }
        self._applications.append(app)
        self._status_history[app_id] = [
            {"at": now, "status": "SUBMITTED", "by": user.email, "note": "Pengajuan dibuat."}
        ]
        self._notifications[user.id].insert(0, {
            "id": next(self._id_gen),
            "title": "Pengajuan terkirim",
            "body": f"Pengajuan #{app_id} berhasil dibuat.",
            "created_at": now,
            "is_read": False,
        })
        return app

    def student_applications(self, token: str) -> List[Dict[str, Any]]:
        user = self._token_to_user.get(token)
        if not user:
            raise PermissionError("Unauthorized")
        return [a for a in self._applications if a["student_id"] == user.id]

    def upload_document(self, token: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user:
            raise PermissionError("Unauthorized")
        doc_id = next(self._id_gen)
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        doc = {
            "id": doc_id,
            "application_id": int(payload.get("application_id")),
            "requirement_id": int(payload.get("requirement_id")),
            "filename": payload.get("filename") or "uploaded-file.pdf",
            "uploaded_at": now,
        }
        self._documents.append(doc)
        self._notifications[user.id].insert(0, {
            "id": next(self._id_gen),
            "title": "Dokumen diunggah",
            "body": f"Dokumen untuk pengajuan #{doc['application_id']} berhasil diunggah.",
            "created_at": now,
            "is_read": False,
        })
        return doc

    def application_status(self, token: str, application_id: int) -> Dict[str, Any]:
        self.me(token)
        app = next((a for a in self._applications if a["id"] == application_id), None)
        if not app:
            return {"application_id": application_id, "status": "UNKNOWN"}
        return {"application_id": application_id, "status": app["status"]}

    def status_history(self, token: str, application_id: int) -> List[Dict[str, Any]]:
        self.me(token)
        return self._status_history.get(application_id, [])

    def review_queue(self, token: str) -> List[Dict[str, Any]]:
        user = self._token_to_user.get(token)
        if not user or user.role != "admin":
            raise PermissionError("Forbidden")
        return [a for a in self._applications if a["status"] in ("SUBMITTED", "UNDER_REVIEW")]

    def decide(self, token: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user or user.role != "admin":
            raise PermissionError("Forbidden")
        app_id = int(payload["application_id"])
        decision = payload.get("decision", "REJECTED")
        reason = payload.get("reason", "")
        app = next((a for a in self._applications if a["id"] == app_id), None)
        if not app:
            raise ValueError("Application not found")
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        app["status"] = "APPROVED" if decision == "APPROVED" else "REJECTED"
        self._status_history.setdefault(app_id, []).append({
            "at": now, "status": app["status"], "by": user.email, "note": reason or "Keputusan admin."
        })
        # notify student (in mock student id is 2)
        sid = app["student_id"]
        self._notifications.setdefault(sid, []).insert(0, {
            "id": next(self._id_gen),
            "title": "Keputusan seleksi",
            "body": f"Pengajuan #{app_id} diputuskan: {app['status']}.",
            "created_at": now,
            "is_read": False,
        })
        return {"application_id": app_id, "status": app["status"], "reason": reason}

    def announcements(self, token: str) -> List[Dict[str, Any]]:
        self.me(token)
        return list(self._announcements)

    def announcements_create(self, token: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user or user.role != "admin":
            raise PermissionError("Forbidden")
        ann_id = next(self._id_gen)
        now = _dt.datetime.now().strftime("%Y-%m-%d")
        ann = {
            "id": ann_id,
            "title": payload.get("title") or "Pengumuman",
            "content": payload.get("content") or "",
            "period_id": int(payload.get("period_id") or 1),
            "created_at": now,
        }
        self._announcements.insert(0, ann)
        return ann

    def announcements_delete(self, token: str, ann_id: int) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user or user.role != "admin":
            raise PermissionError("Forbidden")
        before = len(self._announcements)
        self._announcements = [a for a in self._announcements if a["id"] != ann_id]
        return {"deleted": before - len(self._announcements)}

    def notifications(self, token: str) -> List[Dict[str, Any]]:
        user = self._token_to_user.get(token)
        if not user:
            raise PermissionError("Unauthorized")
        return list(self._notifications.get(user.id, []))

    def notifications_mark_read(self, token: str, notif_id: int) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user:
            raise PermissionError("Unauthorized")
        items = self._notifications.get(user.id, [])
        for n in items:
            if n["id"] == notif_id:
                n["is_read"] = True
                return {"ok": True}
        return {"ok": False}

    def dashboard_metrics(self, token: str) -> Dict[str, Any]:
        user = self._token_to_user.get(token)
        if not user or user.role != "admin":
            raise PermissionError("Forbidden")
        total = len(self._applications)
        approved = sum(1 for a in self._applications if a["status"] == "APPROVED")
        rejected = sum(1 for a in self._applications if a["status"] == "REJECTED")
        pending = total - approved - rejected
        return {
            "total_applications": total,
            "pending": pending,
            "approved": approved,
            "rejected": rejected,
            "by_type": [
                {"scholarship_type_id": 1, "count": sum(1 for a in self._applications if a["scholarship_type_id"] == 1)},
                {"scholarship_type_id": 2, "count": sum(1 for a in self._applications if a["scholarship_type_id"] == 2)},
            ],
        }
