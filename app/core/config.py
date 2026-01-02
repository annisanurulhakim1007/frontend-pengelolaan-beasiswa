import os

def _env(name: str, default: str = "") -> str:
    v = os.getenv(name)
    return v if v is not None and v != "" else default

API_BASE_URL = _env("API_BASE_URL", "mock").rstrip("/")
API_PREFIX = _env("API_PREFIX", "/api")
SESSION_SECRET = _env("SESSION_SECRET", "change-me-please")
APP_NAME = "Layanan Beasiswa – Frontend"
