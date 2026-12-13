"""Module 3 - Add / Manage faculty (FR-03..FR-08, BR-02, BR-04, BR-06, BR-07)."""
import db
from conftest import ids


def _form(app, **over):
    uni, dept = ids(app)
    u = uni["Delta Technical University"]
    data = dict(university_id=u, department_id=dept[(u, "Computer Science")],
                full_name="Dr. Test Person", academic_title="Lecturer",
                email="test.person@delta.example", phone="", office_location="")
    data.update(over)
    return data


def _count(app, table="faculty"):
    with app.app_context():
        return db.get_db().execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_TC26_add_faculty_success(app, admin):
    r = admin.post("/admin/faculty/new", _form(
        app, new_courses="CS999: Test Course", new_expertise="Robotics, Machine Learning",
        new_interests="Space"), follow_redirects=True)
    assert b"added successfully" in r.data and b"CS999" in r.data and b"Robotics" in r.data
    assert _count(app) == 13


def test_TC27_required_fields_validated(app, admin):
    r = admin.post("/admin/faculty/new", _form(app, full_name="", academic_title="", email=""))
    assert b"Full name is required" in r.data and b"Email is required" in r.data
    assert _count(app) == 12


def test_TC28_invalid_email_rejected(app, admin):
    assert b"Email format is invalid" in admin.post("/admin/faculty/new", _form(app, email="not-an-email")).data


def test_TC29_duplicate_email_rejected_case_insensitive(app, admin):
    r = admin.post("/admin/faculty/new", _form(app, email="LAILA.HASSAN@delta.example"))
    assert b"already exists" in r.data and _count(app) == 12


def test_TC30_department_must_match_university(app, admin):
    uni, dept = ids(app)
    other = uni["Nile Science University"]
    r = admin.post("/admin/faculty/new", _form(app, university_id=other))   # dept of Delta
    assert b"does not belong to the selected university" in r.data and _count(app) == 12


def test_TC31_shared_expertise_not_duplicated(app, admin):
    before = _count(app, "expertise_area")
    admin.post("/admin/faculty/new", _form(app, new_expertise="machine learning"))
    assert _count(app, "expertise_area") == before            # BR-06 unique, reused


def test_TC32_only_own_department_courses_linked(app, admin):
    with app.app_context():       # a course of another department
        foreign = db.get_db().execute(
            "SELECT course_id FROM course WHERE course_code='MA101'").fetchone()[0]
    admin.post("/admin/faculty/new", _form(app, course_ids=[str(foreign)]))
    with app.app_context():
        n = db.get_db().execute(
            """SELECT COUNT(*) FROM faculty_course fc JOIN faculty f USING (faculty_id)
               WHERE f.email='test.person@delta.example'""").fetchone()[0]
    assert n == 0                                            # BR-04


def test_TC33_edit_faculty(app, admin):
    form = _form(app, full_name="Dr. Laila H. Updated", email="laila.hassan@delta.example")
    r = admin.post("/admin/faculty/1/edit", form, follow_redirects=True)
    assert b"updated successfully" in r.data and b"Laila H. Updated" in r.data


def test_TC34_edit_keeps_own_email_but_blocks_others(app, admin):
    r = admin.post("/admin/faculty/1/edit", _form(app, email="omar.farouk@delta.example"))
    assert b"already exists" in r.data


def test_TC35_department_change_clears_courses(app, admin):
    uni, dept = ids(app)
    u = uni["Delta Technical University"]
    admin.post("/admin/faculty/1/edit", _form(
        app, department_id=dept[(u, "Electrical Engineering")], email="laila.hassan@delta.example"))
    with app.app_context():
        n = db.get_db().execute("SELECT COUNT(*) FROM faculty_course WHERE faculty_id=1").fetchone()[0]
    assert n == 0                                            # BR-04


def test_TC36_delete_faculty_keeps_shared_entries(app, admin):
    exp_before = _count(app, "expertise_area")
    admin.post("/admin/faculty/1/delete", follow_redirects=True)
    assert _count(app) == 11 and _count(app, "expertise_area") == exp_before
    assert _count(app, "faculty_course") == 22               # only its links were removed


def test_TC37_delete_asks_for_confirmation_in_ui(admin):
    assert b"data-confirm" in admin.get("/admin/").data


def test_TC38_admin_list_is_paginated(admin):
    assert b"Pagination" in admin.get("/admin/").data


def test_TC39_forms_render_for_add_and_edit(admin):
    assert admin.get("/admin/faculty/new").status_code == 200
    r = admin.get("/admin/faculty/1/edit")
    assert r.status_code == 200 and b"laila.hassan@delta.example" in r.data
