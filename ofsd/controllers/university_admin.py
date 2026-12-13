from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from models import UniversityModel, ValidationError
from security import login_required

bp = Blueprint("university_admin", __name__, url_prefix="/admin/universities")


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    """UC-04: list + add."""
    if request.method == "POST":
        try:
            UniversityModel.create(request.form.get("name"), request.form.get("city"),
                                   request.form.get("country"))
            flash("University added.", "success")
            return redirect(url_for("university_admin.index"))
        except ValidationError as e:
            for m in e.errors:
                flash(m, "danger")
    return render_template("admin/universities.html", universities=UniversityModel.all(),
                           edit=None, form=request.form if request.method == "POST" else None)


@bp.route("/<int:university_id>/edit", methods=["GET", "POST"])
@login_required
def edit(university_id):
    u = UniversityModel.get(university_id)
    if u is None:
        abort(404)
    if request.method == "POST":
        try:
            UniversityModel.update(university_id, request.form.get("name"),
                                   request.form.get("city"), request.form.get("country"))
            flash("University updated.", "success")
            return redirect(url_for("university_admin.index"))
        except ValidationError as e:
            for m in e.errors:
                flash(m, "danger")
    return render_template("admin/universities.html", universities=UniversityModel.all(),
                           edit=u, form=request.form if request.method == "POST" else None)


@bp.route("/<int:university_id>/delete", methods=["POST"])
@login_required
def delete(university_id):
    if UniversityModel.get(university_id) is None:
        abort(404)
    try:
        UniversityModel.delete(university_id)
        flash("University deleted.", "success")
    except ValidationError as e:           # BR-05 / FR-11
        flash(e.errors[0], "danger")
    return redirect(url_for("university_admin.index"))
