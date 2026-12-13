from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from models import DepartmentModel, UniversityModel, ValidationError
from security import login_required

bp = Blueprint("department_admin", __name__, url_prefix="/admin/departments")


def _render(edit=None, form=None):
    return render_template("admin/departments.html", departments=DepartmentModel.all(),
                           universities=UniversityModel.all(), edit=edit, form=form)


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    """UC-05: list + add."""
    if request.method == "POST":
        try:
            DepartmentModel.create(request.form.get("university_id", type=int),
                                   request.form.get("name"))
            flash("Department added.", "success")
            return redirect(url_for("department_admin.index"))
        except ValidationError as e:
            for m in e.errors:
                flash(m, "danger")
        return _render(form=request.form)
    return _render()


@bp.route("/<int:department_id>/edit", methods=["GET", "POST"])
@login_required
def edit(department_id):
    d = DepartmentModel.get(department_id)
    if d is None:
        abort(404)
    if request.method == "POST":
        try:
            DepartmentModel.update(department_id, request.form.get("university_id", type=int),
                                   request.form.get("name"))
            flash("Department updated.", "success")
            return redirect(url_for("department_admin.index"))
        except ValidationError as e:
            for m in e.errors:
                flash(m, "danger")
        return _render(edit=d, form=request.form)
    return _render(edit=d)


@bp.route("/<int:department_id>/delete", methods=["POST"])
@login_required
def delete(department_id):
    if DepartmentModel.get(department_id) is None:
        abort(404)
    try:
        DepartmentModel.delete(department_id)
        flash("Department deleted.", "success")
    except ValidationError as e:           # BR-05 / FR-11
        flash(e.errors[0], "danger")
    return redirect(url_for("department_admin.index"))
