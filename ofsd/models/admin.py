from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db


class AdminModel:
    """Administrator account used only for authentication (FR-01, NFR-03)."""

    @staticmethod
    def create(username, password, full_name):
        db = get_db()
        db.execute(
            "INSERT INTO admin (username, password_hash, full_name) VALUES (?,?,?)",
            (username, generate_password_hash(password), full_name),
        )
        db.commit()

    @staticmethod
    def authenticate(username, password):
        """Return the admin row if credentials are valid, otherwise None."""
        row = get_db().execute(
            "SELECT * FROM admin WHERE username = ?", (username,)
        ).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            return row
        return None

    @staticmethod
    def get(admin_id):
        return get_db().execute(
            "SELECT * FROM admin WHERE admin_id = ?", (admin_id,)
        ).fetchone()
