import re

from db import get_db
from .course import CourseModel
from .department import DepartmentModel
from .errors import ValidationError
from .lookup import ExpertiseModel, InterestModel
from .search import FacultySearchBuilder, SearchCriteria

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PER_PAGE = 10


class FacultyModel:
    """Faculty entity + persistence (FR-03..FR-08, FR-13..FR-19, BR-02..BR-07)."""

    # ---------- reading ----------
    @staticmethod
    def search(criteria: SearchCriteria | None = None, page=1, per_page=PER_PAGE):
        criteria = criteria or SearchCriteria()
        b = FacultySearchBuilder().from_criteria(criteria)
        count_sql, params = b.build("COUNT(*) AS n")
        total = get_db().execute(count_sql, params).fetchone()["n"]
        pages = max(1, -(-total // per_page))
        page = min(max(1, page), pages)
        sql, params = b.build(
            "f.faculty_id, f.full_name, f.academic_title, f.email, "
            "u.name AS university_name, d.name AS department_name",
            "ORDER BY f.full_name LIMIT ? OFFSET ?",
        )
        rows = get_db().execute(sql, params + [per_page, (page - 1) * per_page]).fetchall()
        return {"items": rows, "total": total, "page": page, "pages": pages}

    @staticmethod
    def get(faculty_id):
        """Full profile (FR-14) including linked courses, expertise and interests."""
        db = get_db()
        f = db.execute(
            """SELECT f.*, d.name AS department_name, d.department_id,
                      u.name AS university_name, u.university_id
               FROM faculty f JOIN department d USING (department_id)
               JOIN university u USING (university_id) WHERE f.faculty_id = ?""",
            (faculty_id,),
        ).fetchone()
        if not f:
            return None
        data = dict(f)
        data["courses"] = db.execute(
            """SELECT c.* FROM course c JOIN faculty_course USING (course_id)
               WHERE faculty_id=? ORDER BY c.course_code""", (faculty_id,)).fetchall()
        data["expertise"] = db.execute(
            """SELECT e.* FROM expertise_area e JOIN faculty_expertise USING (expertise_id)
               WHERE faculty_id=? ORDER BY e.name""", (faculty_id,)).fetchall()
        data["interests"] = db.execute(
            """SELECT p.* FROM professional_interest p JOIN faculty_interest USING (interest_id)
               WHERE faculty_id=? ORDER BY p.name""", (faculty_id,)).fetchall()
        return data

    # ---------- validation ----------
    @staticmethod
    def _validate(form, exclude_id=None):
        errors = []
        v = {k: (form.get(k) or "").strip() for k in
             ("full_name", "academic_title", "email", "phone", "office_location")}
        dept_id = (form.get("department_id") or "").strip()
        dept = DepartmentModel.get(int(dept_id)) if dept_id.isdigit() else None
        if not form.get("university_id"):
            errors.append("Please select a university.")
        if not dept:
            errors.append("Please select a department.")
        elif str(dept["university_id"]) != str(form.get("university_id")):
            errors.append("The department does not belong to the selected university.")  # BR-02/03
        if not v["full_name"]:
            errors.append("Full name is required.")
        if not v["academic_title"]:
            errors.append("Academic title is required.")
        if not v["email"]:
            errors.append("Email is required.")
        elif not EMAIL_RE.match(v["email"]):
            errors.append("Email format is invalid.")
        else:
            row = get_db().execute(
                "SELECT faculty_id FROM faculty WHERE email = ?", (v["email"],)
            ).fetchone()
            if row and row["faculty_id"] != exclude_id:
                errors.append("A faculty member with this email already exists.")  # BR-07
        if errors:
            raise ValidationError(errors)
        return v, dept

    @staticmethod
    def _link(faculty_id, dept_id, form, replace_courses):
        db = get_db()
        # courses (BR-04): only courses of the faculty member's own department
        ids = [int(x) for x in form.getlist("course_ids") if str(x).isdigit()]
        for code, name in CourseModel.parse_new(form.get("new_courses")):
            ids.append(CourseModel.get_or_create(dept_id, code, name))
        ids = CourseModel.ids_in_department(dept_id, ids)
        if replace_courses:
            db.execute("DELETE FROM faculty_course WHERE faculty_id=?", (faculty_id,))
        for cid in dict.fromkeys(ids):
            db.execute("INSERT OR IGNORE INTO faculty_course VALUES (?,?)", (faculty_id, cid))
        # expertise + interests (FR-05): existing ids and/or new names
        for model, ids_key, new_key in (
            (ExpertiseModel, "expertise_ids", "new_expertise"),
            (InterestModel, "interest_ids", "new_interests"),
        ):
            db.execute(f"DELETE FROM {model.junction} WHERE faculty_id=?", (faculty_id,))
            chosen = [int(x) for x in form.getlist(ids_key) if str(x).isdigit()]
            for name in model.parse(form.get(new_key)):
                chosen.append(model.get_or_create(name))
            for xid in dict.fromkeys(chosen):
                exists = db.execute(
                    f"SELECT 1 FROM {model.table} WHERE {model.id_col}=?", (xid,)).fetchone()
                if exists:
                    db.execute(f"INSERT OR IGNORE INTO {model.junction} VALUES (?,?)",
                               (faculty_id, xid))

    # ---------- writing ----------
    @classmethod
    def create(cls, form):
        v, dept = cls._validate(form)
        db = get_db()
        try:
            cur = db.execute(
                """INSERT INTO faculty (department_id, full_name, academic_title, email,
                                        phone, office_location) VALUES (?,?,?,?,?,?)""",
                (dept["department_id"], v["full_name"], v["academic_title"], v["email"],
                 v["phone"] or None, v["office_location"] or None),
            )
            cls._link(cur.lastrowid, dept["department_id"], form, replace_courses=False)
            db.commit()
        except Exception:
            db.rollback()
            raise
        return cur.lastrowid

    @classmethod
    def update(cls, faculty_id, form):
        current = get_db().execute(
            "SELECT department_id FROM faculty WHERE faculty_id=?", (faculty_id,)).fetchone()
        if not current:
            raise ValidationError("This faculty member no longer exists.")
        v, dept = cls._validate(form, exclude_id=faculty_id)
        db = get_db()
        try:
            db.execute(
                """UPDATE faculty SET department_id=?, full_name=?, academic_title=?, email=?,
                          phone=?, office_location=? WHERE faculty_id=?""",
                (dept["department_id"], v["full_name"], v["academic_title"], v["email"],
                 v["phone"] or None, v["office_location"] or None, faculty_id),
            )
            # BR-04: a department change clears old course links; they must be re-selected
            cls._link(faculty_id, dept["department_id"], form, replace_courses=True)
            db.commit()
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete(faculty_id):
        """Removes only the links to courses/expertise/interests (BR-06)."""
        db = get_db()
        db.execute("DELETE FROM faculty WHERE faculty_id = ?", (faculty_id,))
        db.commit()
