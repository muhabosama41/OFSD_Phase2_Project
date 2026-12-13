"""OFSD - Online Faculty Staff Directory (Flask, MVC). Application Factory pattern."""
import click
from flask import Flask, render_template

import db
from config import Config
from security import csrf_token, protect_csrf


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    db.init_app(app)
    app.before_request(protect_csrf)
    app.jinja_env.globals["csrf_token"] = csrf_token

    from controllers import auth, department_admin, faculty_admin, public, university_admin
    for module in (public, auth, faculty_admin, university_admin, department_admin):
        app.register_blueprint(module.bp)

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("error.html", code=404,
                               message="The page or record you requested was not found."), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("error.html", code=400, message=e.description), 400

    @app.cli.command("init-db")
    @click.option("--seed/--no-seed", default=True)
    def init_db_cmd(seed):
        """Create tables (and optionally demo data + default admin)."""
        db.init_db()
        if seed:
            from seed import seed_demo
            seed_demo()
        click.echo("Database ready.")

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
