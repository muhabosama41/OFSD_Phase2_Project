import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
import db  # noqa: E402
from seed import seed_demo  # noqa: E402


@pytest.fixture()
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.sqlite3")})
    with app.app_context():
        db.init_db()
        seed_demo()
    return app


class Client:
    """Thin wrapper that always sends a valid CSRF token."""

    def __init__(self, app):
        self.c = app.test_client()
        with self.c.session_transaction() as s:
            s["csrf"] = "tok"

    def get(self, url, **kw):
        return self.c.get(url, **kw)

    def post(self, url, data=None, **kw):
        data = dict(data or {})
        with self.c.session_transaction() as s:   # login clears the session -> re-arm token
            s["csrf"] = "tok"
        data.setdefault("csrf_token", "tok")
        return self.c.post(url, data=data, **kw)

    def login(self, user="admin", pw="admin123"):
        return self.post("/admin/login", {"username": user, "password": pw}, follow_redirects=True)


@pytest.fixture()
def client(app):
    return Client(app)


@pytest.fixture()
def admin(app):
    c = Client(app)
    c.login()
    return c


def ids(app):
    """Helper returning {name: id} maps from the seeded DB."""
    with app.app_context():
        d = db.get_db()
        uni = {r["name"]: r["university_id"] for r in d.execute("SELECT * FROM university")}
        dept = {(r["university_id"], r["name"]): r["department_id"]
                for r in d.execute("SELECT * FROM department")}
    return uni, dept
