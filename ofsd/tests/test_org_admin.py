"""Modules 4 & 5 - Universities and Departments (FR-09..FR-11, BR-01, BR-05)."""
import db
from conftest import ids


def _count(app, table):
    with app.app_context():
        return db.get_db().execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_TC40_add_university(app, admin):
    r = admin.post("/admin/universities/", dict(name="Alex Uni", city="Alexandria", country="Egypt"),
                   follow_redirects=True)
    assert b"University added" in r.data and _count(app, "university") == 4


def test_TC41_university_name_unique(app, admin):
    r = admin.post("/admin/universities/", dict(name="nile science university", country="Egypt"))
    assert b"already exists" in r.data and _count(app, "university") == 3


def test_TC42_university_required_fields(admin):
    r = admin.post("/admin/universities/", dict(name="", country=""))
    assert b"University name is required" in r.data and b"Country is required" in r.data


def test_TC43_update_university(app, admin):
    uni, _ = ids(app)
    uid = uni["Nile Science University"]
    r = admin.post(f"/admin/universities/{uid}/edit", dict(name="Nile Science Univ.", city="Giza", country="Egypt"),
                   follow_redirects=True)
    assert b"University updated" in r.data and b"Nile Science Univ." in r.data


def test_TC44_cannot_delete_university_with_departments(app, admin):
    uni, _ = ids(app)
    r = admin.post(f"/admin/universities/{uni['Nile Science University']}/delete", follow_redirects=True)
    assert b"still has departments" in r.data and _count(app, "university") == 3


def test_TC45_delete_empty_university(app, admin):
    admin.post("/admin/universities/", dict(name="Temp Uni", country="Egypt"))
    uni, _ = ids(app)
    r = admin.post(f"/admin/universities/{uni['Temp Uni']}/delete", follow_redirects=True)
    assert b"University deleted" in r.data and _count(app, "university") == 3


def test_TC46_add_department(app, admin):
    uni, _ = ids(app)
    r = admin.post("/admin/departments/", dict(university_id=uni["Delta Technical University"], name="Chemistry"),
                   follow_redirects=True)
    assert b"Department added" in r.data and _count(app, "department") == 8


def test_TC47_department_unique_within_university_only(app, admin):
    uni, _ = ids(app)
    r = admin.post("/admin/departments/", dict(university_id=uni["Delta Technical University"], name="computer science"))
    assert b"already exists" in r.data
    r = admin.post("/admin/departments/", dict(university_id=uni["Red Sea College of Engineering"], name="Computer Science"),
                   follow_redirects=True)
    assert b"Department added" in r.data                     # same name, other university: allowed


def test_TC48_department_requires_university_and_name(admin):
    r = admin.post("/admin/departments/", dict(university_id="", name=""))
    assert b"Please select a university" in r.data and b"Department name is required" in r.data


def test_TC49_cannot_delete_department_with_faculty(app, admin):
    uni, dept = ids(app)
    d = dept[(uni["Delta Technical University"], "Computer Science")]
    r = admin.post(f"/admin/departments/{d}/delete", follow_redirects=True)
    assert b"still has faculty members" in r.data and _count(app, "department") == 7


def test_TC50_delete_empty_department_removes_its_courses(app, admin):
    uni, _ = ids(app)
    u = uni["Delta Technical University"]
    admin.post("/admin/departments/", dict(university_id=u, name="Temp Dept"))
    _, dept = ids(app)
    d = dept[(u, "Temp Dept")]
    with app.app_context():
        db.get_db().execute("INSERT INTO course (department_id, course_code, course_name) VALUES (?,?,?)",
                            (d, "TMP1", "Temp"))
        db.get_db().commit()
    before = _count(app, "course")
    r = admin.post(f"/admin/departments/{d}/delete", follow_redirects=True)
    assert b"Department deleted" in r.data and _count(app, "course") == before - 1   # BR-05 cascade


def test_TC51_update_department(app, admin):
    uni, dept = ids(app)
    u = uni["Nile Science University"]
    d = dept[(u, "Physics")]
    r = admin.post(f"/admin/departments/{d}/edit", dict(university_id=u, name="Applied Physics"), follow_redirects=True)
    assert b"Department updated" in r.data and b"Applied Physics" in r.data
