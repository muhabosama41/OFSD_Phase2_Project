from flask import Blueprint, abort, jsonify, render_template, request

from models import (CourseModel, DepartmentModel, FacultyModel, SearchCriteria,
                    UniversityModel)

bp = Blueprint("public", __name__)


@bp.route("/")
def faculty_list():
    """UC-06 / UC-07: list + refine (all criteria combined, FR-18)."""
    criteria = SearchCriteria.from_args(request.args)
    page = request.args.get("page", 1, type=int)
    result = FacultyModel.search(criteria, page)
    universities = UniversityModel.all()
    departments = (DepartmentModel.by_university(criteria.university_id)
                   if criteria.university_id else [])
    return render_template("public/list.html", result=result, c=criteria,
                           universities=universities, departments=departments)


@bp.route("/faculty/<int:faculty_id>")
def profile(faculty_id):
    """UC-08."""
    f = FacultyModel.get(faculty_id)
    if f is None:
        abort(404)
    return render_template("public/profile.html", f=f)


@bp.route("/api/departments")
def api_departments():
    """Departments of one university (FR-16, BR-03)."""
    uid = request.args.get("university_id", type=int)
    rows = DepartmentModel.by_university(uid) if uid else []
    return jsonify([{"id": r["department_id"], "name": r["name"]} for r in rows])


@bp.route("/api/courses")
def api_courses():
    did = request.args.get("department_id", type=int)
    rows = CourseModel.by_department(did) if did else []
    return jsonify([{"id": r["course_id"], "code": r["course_code"],
                     "name": r["course_name"]} for r in rows])
