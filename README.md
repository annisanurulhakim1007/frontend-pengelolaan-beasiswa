# Beasiswa Frontend (Jinja2 + Tailwind) – FastAPI

This project is a **server-rendered frontend** using **Jinja2** templates and **Tailwind** (CDN) that calls your existing API.

It includes pages for all 15 resources you listed:

1. auth (login/logout)
2. student-profile / me
3. scholarship-types
4. scholarship-periods
5. requirements
6. applications (create)
7. student-applications (list)
8. documents (upload)
9. application-status (current status)
10. status-history
11. review-queue (admin)
12. decisions (admin decision)
13. announcements (view + admin manage)
14. notifications
15. dashboard-metrics

## Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# copy env
# Windows (PowerShell): copy .env.example .env
# macOS/Linux: cp .env.example .env
uvicorn app.main:app --reload --port 9000
```

Open: http://localhost:9000

## Mock mode (no backend needed)
Set:
```
API_BASE_URL=mock
```
Then run the app. All pages will work with built-in fake data.

## Integrating with your real API
Because you did not provide exact endpoint paths + request/response schema, this frontend uses a single adapter mapping in:
- `app/services/endpoints.py`

Adjust those paths (and field names) to match your OpenAPI.

If your API already matches common conventions (e.g. `/api/auth/login`, etc.) it may work without changes.
