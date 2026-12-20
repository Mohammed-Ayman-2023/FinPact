"""FinPact application factory. Owner: Mohammed Ayman.

Run from the src/ folder:
    flask --app app init-db             # create tables + load demo data (first time)
    flask --app app run --cert=adhoc    # https://127.0.0.1:5000
"""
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

    import models  # noqa: F401  (registers all models and the user loader)

    from controllers.auth import auth_bp
    from controllers.dashboard import dashboard_bp
    from controllers.expenses import expenses_bp
    from controllers.history import history_bp
    from controllers.shared_expenses import shared_expenses_bp
    from controllers.budgets import budgets_bp
    from controllers.notifications import notifications_bp
    from controllers.analytics import analytics_bp
    from controllers.trends import trends_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(shared_expenses_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(trends_bp)
    
    

    register_error_pages(app)
    register_template_helpers(app)
    register_cli(app)
    return app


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
    @app.template_filter("money")
    def money(value):
        """1234.5 -> '1,234.50 EGP'"""
        return f"{value or 0:,.2f} EGP"


def register_cli(app):
    @app.cli.command("init-db")
    @click.option("--no-seed", is_flag=True, help="Create the tables only.")
    def init_db(no_seed):
        """Run database/schema.sql (and seed.sql) against the SQLALCHEMY_DATABASE_URI server."""
        from database.runner import run_sql_files

        files = ["schema.sql"] if no_seed else ["schema.sql", "seed.sql"]
        run_sql_files(app.config["SQLALCHEMY_DATABASE_URI"], files)
        click.echo("Database ready: " + ", ".join(files))


app = create_app()
