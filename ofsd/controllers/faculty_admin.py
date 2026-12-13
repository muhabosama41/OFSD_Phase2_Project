from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   url_for)

from models import (CourseModel, DepartmentModel, ExpertiseModel, FacultyModel,
                    InterestModel, UniversityModel, ValidationError)
from security import login_required

bp = Blueprint("faculty_admin", __name__, url_prefix="/admin")


@bp.route("/")
@login_required
def dashboard():
    page = request.args.get("page", 1, type=int)
    result = FacultyModel.search(None, page)
    return render_template("admin/faculty_list.html", result=result)


def _form_context(f=None, form=None):
    return dict(
        f=f, form=form,
        universities=UniversityModel.all(),
        departments=DepartmentModel.all(),
        courses=CourseModel.all(),
        expertise=ExpertiseModel.all(),
        interests=InterestModel.all(),
    )


@bp.route("/faculty/new", methods=["GET", "POST"])
@login_required
def add():
    """UC-02."""
    if request.method == "POST":
        try:
            fid = FacultyModel.create(request.form)
            flash("Faculty member added successfully.", "success")
            return redirect(url_for("faculty_admin.view", faculty_id=fid))
        except ValidationError as e:
            for msg in e.errors:
                flash(msg, "danger")
        return render_template("admin/faculty_form.html", **_form_context(form=request.form))
    return render_template("admin/faculty_form.html", **_form_context())


@bp.route("/faculty/<int:faculty_id>")
@login_required
def view(faculty_id):
    f = FacultyModel.get(faculty_id)
    if f is None:
        abort(404)
    return render_template("admin/faculty_view.html", f=f)


@bp.route("/faculty/<int:faculty_id>/edit", methods=["GET", "POST"])
@login_required
def edit(faculty_id):
    """UC-03 (update)."""
    f = FacultyModel.get(faculty_id)
    if f is None:
        abort(404)
    if request.method == "POST":
        try:
            FacultyModel.update(faculty_id, request.form)
            flash("Faculty member updated successfully.", "success")
            return redirect(url_for("faculty_admin.view", faculty_id=faculty_id))
        except ValidationError as e:
            for msg in e.errors:
                flash(msg, "danger")
        return render_template("admin/faculty_form.html",
                               **_form_context(f=f, form=request.form))
    return render_template("admin/faculty_form.html", **_form_context(f=f))


@bp.route("/faculty/<int:faculty_id>/delete", methods=["POST"])
@login_required
def delete(faculty_id):
    """UC-03 (delete) - the UI asks for confirmation before posting (FR-08)."""
    if FacultyModel.get(faculty_id) is None:
        abort(404)
    FacultyModel.delete(faculty_id)
    flash("Faculty member deleted.", "success")
    return redirect(url_for("faculty_admin.dashboard"))
