from db import get_db


class CourseModel:
    """Course entity: belongs to exactly one department (BR-04)."""

    @staticmethod
    def by_department(department_id):
        return get_db().execute(
            "SELECT * FROM course WHERE department_id = ? ORDER BY course_code",
            (department_id,),
        ).fetchall()

    @staticmethod
    def all():
        return get_db().execute(
            "SELECT * FROM course ORDER BY course_code"
        ).fetchall()

    @staticmethod
    def get_or_create(department_id, code, name):
        db = get_db()
        row = db.execute(
            "SELECT course_id FROM course WHERE department_id=? AND course_code=?",
            (department_id, code),
        ).fetchone()
        if row:
            return row["course_id"]
        cur = db.execute(
            "INSERT INTO course (department_id, course_code, course_name) VALUES (?,?,?)",
            (department_id, code, name),
        )
        return cur.lastrowid

    @staticmethod
    def ids_in_department(department_id, course_ids):
        """Keep only the ids that really belong to the department (BR-04)."""
        if not course_ids:
            return []
        marks = ",".join("?" * len(course_ids))
        rows = get_db().execute(
            f"SELECT course_id FROM course WHERE department_id=? AND course_id IN ({marks})",
            [department_id, *course_ids],
        ).fetchall()
        return [r["course_id"] for r in rows]

    @staticmethod
    def parse_new(text):
        """Parse lines like 'CS101: Intro to Programming' -> (code, name)."""
        out = []
        for line in (text or "").splitlines():
            line = line.strip()
            if not line:
                continue
            if ":" in line:
                code, name = (p.strip() for p in line.split(":", 1))
            else:
                code, name = line, line
            if code:
                out.append((code[:20], (name or code)[:150]))
        return out
