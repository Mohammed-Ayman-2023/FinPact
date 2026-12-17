"""FinPact application factory. Owner: Mohammed Ayman.

Run from the src/ folder:
    flask --app app init-db             # create tables + load demo data (first time)
    flask --app app run --cert=adhoc    # https://127.0.0.1:5000
"""
import importlib
import importlib.util
import os

import click
from cachelib import FileSystemCache
from flask import Flask, render_template

from config import Config
from extensions import bcrypt, csrf, db, login_manager, server_session


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Server-side session store (one small file per session).
    os.makedirs(app.config["SESSION_FOLDER"], exist_ok=True)
    app.config["SESSION_CACHELIB"] = FileSystemCache(app.config["SESSION_FOLDER"], threshold=1000)

    db.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    server_session.init_app(app)

    import models  # noqa: F401  (loads the user model and the login user loader)

    register_blueprints(app)
    register_error_pages(app)
    register_template_helpers(app)
    register_cli(app)
    return app


# Every feature lives in its own controller module with one Blueprint.
# (module, Blueprint variable, other modules it needs, owner)
# A Blueprint is registered as soon as its module (and what it needs) exists, so each member can
# add a feature in their own files without editing this one, and the app keeps running while the
# other features are still on their branches.
BLUEPRINTS = [
    ("controllers.auth", "auth_bp", [], "Mohammed, FR-01/FR-02"),
    ("controllers.dashboard", "dashboard_bp", [], "Mohammed"),
    ("controllers.expenses", "expenses_bp", [], "Jumana, FR-03 to FR-05, FR-07"),
    ("controllers.history", "history_bp", ["models.personal_expense"], "Mohammed, FR-06/FR-08"),
    ("controllers.shared_expenses", "shared_expenses_bp", [], "Haneen, FR-09 to FR-13, FR-20"),
    ("controllers.budgets", "budgets_bp", [], "Jumana, FR-14 to FR-16"),
    ("controllers.notifications", "notifications_bp", [], "Jumana, FR-17"),
    ("controllers.analytics", "analytics_bp", ["models.personal_expense"], "Mohammed, FR-18"),
    ("controllers.trends", "trends_bp", ["models.personal_expense"], "Haneen, FR-19"),
]


def _module_exists(name):
    try:
        return importlib.util.find_spec(name) is not None
    except ModuleNotFoundError:
        return False


def register_blueprints(app):
    for module_name, attribute, needs, _owner in BLUEPRINTS:
        if _module_exists(module_name) and all(_module_exists(n) for n in needs):
            module = importlib.import_module(module_name)
            app.register_blueprint(getattr(module, attribute))


def register_error_pages(app):
    """Friendly pages only: no stack traces or SQL are ever shown (NFR-02)."""

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(405)
    def not_allowed(_e):
        return render_template("errors/404.html"), 405

    @app.errorhandler(500)
    def server_error(_e):
        db.session.rollback()
        return render_template("errors/500.html"), 500


def register_template_helpers(app):
    @app.context_processor
    def inject_features():
        """Templates check `'budgets.index' in features` to show a link only when that feature exists."""
        return {"features": app.view_functions}

    @app.template_filter("money")
    def money(value):
        """1234.5 -> '1,234.50 EGP'"""
        return f"{value or 0:,.2f} EGP"


DEV_CATEGORIES = ["Food", "Transportation", "Shopping", "Bills", "Entertainment", "Education", "Other"]


def register_cli(app):
    @app.cli.command("create-tables")
    def create_tables():
        """Development shortcut: create all tables from the models + the 7 categories.

        Works with SQLite too (SQLALCHEMY_DATABASE_URI=sqlite:///finpact_dev.db), so a member can
        run the app before the MySQL schema files are merged. `init-db` is the real setup.
        """
        from models.category import ExpenseCategory

        db.create_all()
        for i, name in enumerate(DEV_CATEGORIES, start=1):
            if db.session.get(ExpenseCategory, i) is None:
                db.session.add(ExpenseCategory(categoryId=i, name=name))
        db.session.commit()
        click.echo("Tables created.")

    @app.cli.command("init-db")
    @click.option("--no-seed", is_flag=True, help="Create the tables only.")
    def init_db(no_seed):
        """Run database/schema.sql (and seed.sql) against the SQLALCHEMY_DATABASE_URI server."""
        from database.runner import run_sql_files

        files = ["schema.sql"] if no_seed else ["schema.sql", "seed.sql"]
        run_sql_files(app.config["SQLALCHEMY_DATABASE_URI"], files)
        click.echo("Database ready: " + ", ".join(files))


app = create_app()
