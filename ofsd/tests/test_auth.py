"""Module 1 - Authentication (FR-01, FR-02, NFR-03, NFR-04, NFR-05/CSRF)."""
import db


def test_TC01_valid_login_shows_dashboard(client):
    r = client.login()
    assert b"Manage faculty" in r.data


def test_TC02_invalid_password_rejected(client):
    r = client.login(pw="wrong")
    assert b"Invalid username or password" in r.data


def test_TC03_empty_fields_rejected(client):
    r = client.post("/admin/login", {"username": "", "password": ""})
    assert b"Please enter both username and password" in r.data


def test_TC04_admin_pages_require_login(client):
    for url in ("/admin/", "/admin/faculty/new", "/admin/universities/", "/admin/departments/"):
        r = client.get(url)
        assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_TC05_logout_ends_session(admin):
    admin.post("/admin/logout")
    assert admin.get("/admin/").status_code == 302


def test_TC06_password_stored_hashed(app):
    with app.app_context():
        h = db.get_db().execute("SELECT password_hash FROM admin").fetchone()[0]
    assert h != "admin123" and h.startswith(("scrypt:", "pbkdf2:"))


def test_TC07_session_lifetime_is_15_minutes(app):
    assert app.config["PERMANENT_SESSION_LIFETIME"].total_seconds() == 900


def test_TC08_post_without_csrf_token_rejected(app):
    c = app.test_client()
    assert c.post("/admin/login", data={"username": "admin", "password": "admin123"}).status_code == 400


def test_TC09_open_redirect_blocked(client):
    r = client.post("/admin/login?next=https://evil.example", {"username": "admin", "password": "admin123"})
    assert "evil.example" not in r.headers["Location"]
