from urllib.parse import urlparse

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models import AdminModel

bp = Blueprint("auth", __name__, url_prefix="/admin")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:                       # UC-01 A1
            flash("Please enter both username and password.", "danger")
        else:
            admin = AdminModel.authenticate(username, password)
            if admin is None:                                  # UC-01 E1
                flash("Invalid username or password.", "danger")
            else:
                session.clear()
                session.permanent = True
                session["admin_id"] = admin["admin_id"]
                session["admin_name"] = admin["full_name"]
                nxt = request.args.get("next", "")
                if nxt.startswith("/admin") and not urlparse(nxt).netloc:
                    return redirect(nxt)
                return redirect(url_for("faculty_admin.dashboard"))
    return render_template("admin/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
