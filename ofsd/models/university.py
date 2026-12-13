import sqlite3

from db import get_db
from .errors import ValidationError


class UniversityModel:
    """University entity + persistence (FR-09, FR-11, BR-01, BR-05)."""

    @staticmethod
    def all():
        return get_db().execute(
            """SELECT u.*, (SELECT COUNT(*) FROM department d
                            WHERE d.university_id = u.university_id) AS dept_count
               FROM university u ORDER BY u.name"""
        ).fetchall()

    @staticmethod
    def get(university_id):
        return get_db().execute(
            "SELECT * FROM university WHERE university_id = ?", (university_id,)
        ).fetchone()

    @staticmethod
    def _validate(name, city, country, exclude_id=None):
        errors = []
        name, country = (name or "").strip(), (country or "").strip()
        if not name:
            errors.append("University name is required.")
        if not country:
            errors.append("Country is required.")
        if name:
            row = get_db().execute(
                "SELECT university_id FROM university WHERE name = ?", (name,)
            ).fetchone()
            if row and row["university_id"] != exclude_id:
                errors.append("A university with this name already exists.")
        if errors:
            raise ValidationError(errors)
        return name, (city or "").strip() or None, country

    @classmethod
    def create(cls, name, city, country):
        name, city, country = cls._validate(name, city, country)
        db = get_db()
        cur = db.execute(
            "INSERT INTO university (name, city, country) VALUES (?,?,?)",
            (name, city, country),
        )
        db.commit()
        return cur.lastrowid

    @classmethod
    def update(cls, university_id, name, city, country):
        name, city, country = cls._validate(name, city, country, university_id)
        db = get_db()
        db.execute(
            "UPDATE university SET name=?, city=?, country=? WHERE university_id=?",
            (name, city, country, university_id),
        )
        db.commit()

    @staticmethod
    def delete(university_id):
        """BR-05: refuse while departments exist."""
        db = get_db()
        try:
            db.execute("DELETE FROM university WHERE university_id = ?", (university_id,))
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            raise ValidationError(
                "This university cannot be deleted because it still has departments. "
                "Delete its departments first."
            )
