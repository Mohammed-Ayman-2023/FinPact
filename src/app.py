"""FinPact application factory.

Run from src/ with: flask --app app run --cert=adhoc
"""
from flask import Flask, render_template

from config import Config
from extensions import bcrypt, csrf, db, login_manager


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    from controllers.auth import auth_bp
    from controllers.dashboard import dashboard_bp
    from controllers.expenses import expenses_bp
    from controllers.shared import shared_bp

    from controllers.shared_expenses import shared_expenses_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(shared_bp)
    app.register_blueprint(shared_expenses_bp)
    app.register_blueprint(dashboard_bp)

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500
    with app.app_context():
        db.create_all()
    return app


app = create_app()
