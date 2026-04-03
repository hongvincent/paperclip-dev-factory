import sqlite3
from contextlib import closing

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["health"])

_VERSION = "0.1.0"


@router.get("/health")
def health() -> dict:
    return {"status": "healthy", "version": _VERSION}


@router.get("/health/ready")
def readiness() -> dict:
    checks = {"database": _check_database()}
    all_ok = all(c["ok"] for c in checks.values())
    return {
        "status": "ready" if all_ok else "degraded",
        "checks": checks,
    }


def _check_database() -> dict:
    settings = get_settings()
    try:
        with closing(sqlite3.connect(settings.database_path)) as conn:
            conn.execute("SELECT 1")
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
