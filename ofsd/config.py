import os
from datetime import timedelta
from pathlib import Path

BASE = Path(__file__).parent


class Config:
    SECRET_KEY = os.environ.get("OFSD_SECRET", "dev-only-change-me")
    DATABASE = os.environ.get("OFSD_DB", str(BASE / "ofsd.sqlite3"))
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=15)  # NFR-04
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
