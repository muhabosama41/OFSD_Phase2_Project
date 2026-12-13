import sqlite3

from db import get_db
from .errors import ValidationError


class DepartmentModel:
    """Department entity + persistence (FR-10, FR-11, BR-01, BR-03, BR-05)."""

    @staticmethod
    def all():
        return get_db().execute(
            """SELECT d.*, u.name AS university_name,
                      (SELECT COUNT(*) FROM faculty f
                       WHERE f.department_id = d.department_id) AS faculty_count
               FROM department d JOIN university u USING (university_id)
               ORDER BY u.name, d.name"""
        ).fetchall()

    @staticmethod
    def by_university(university_id):
        return get_db().execute(
            "SELECT * FROM department WHERE university_id = ? ORDER BY name",
            (university_id,),
        ).fetchall()

    @staticmethod
    def get(department_id):
        return get_db().execute(
            """SELECT d.*, u.name AS university_name FROM department d
               JOIN university u USING (university_id) WHERE department_id = ?""",
            (department_id,),
        ).fetchone()

    @staticmethod
    def _validate(university_id, name, exclude_id=None):
        errors = []
        name = (name or "").strip()
        if not university_id:
            errors.append("Please select a university.")
        elif not get_db().execute(
            "SELECT 1 FROM university WHERE university_id = ?", (university_id,)
        ).fetchone():
            errors.append("The selected university does not exist.")
        if not name:
            errors.append("Department name is required.")
        if name and university_id:
            row = get_db().execute(
                "SELECT department_id FROM department WHERE university_id=? AND name=?",
                (university_id, name),
            ).fetchone()
            if row and row["department_id"] != exclude_id:
                errors.append("This department already exists in the selected university.")
        if errors:
            raise ValidationError(errors)
        return name

    @classmethod
    def create(cls, university_id, name):
        name = cls._validate(university_id, name)
        db = get_db()
        cur = db.execute(
            "INSERT INTO department (university_id, name) VALUES (?,?)",
            (university_id, name),
        )
        db.commit()
        return cur.lastrowid

    @classmethod
    def update(cls, department_id, university_id, name):
        name = cls._validate(university_id, name, department_id)
        db = get_db()
        db.execute(
            "UPDATE department SET university_id=?, name=? WHERE department_id=?",
            (university_id, name, department_id),
        )
        db.commit()

    @staticmethod
    def delete(department_id):
        """BR-05: refuse while faculty exist; remaining courses cascade."""
        db = get_db()
        try:
            db.execute("DELETE FROM department WHERE department_id = ?", (department_id,))
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            raise ValidationError(
                "This department cannot be deleted because it still has faculty members. "
                "Delete them or move them to another department first."
            )
