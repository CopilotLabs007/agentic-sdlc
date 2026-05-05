"""Flask application factory for the Task Management App MVP."""

import os
from flask import Flask
from .extensions import db, migrate
from .blueprints.auth import auth_bp
from .blueprints.tasks import tasks_bp
from .blueprints.users import users_bp
from .blueprints.views import views_bp


def create_app(config_override=None):
    """Create and configure the Flask application.

    Args:
        config_override: Optional dict of configuration values to override defaults.
                         Useful for testing.

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # Default configuration
    app.config.setdefault("SECRET_KEY", os.environ.get("SECRET_KEY", "dev-secret-change-in-production"))
    app.config.setdefault(
        "SQLALCHEMY_DATABASE_URI",
        os.environ.get("DATABASE_URL", "sqlite:///tasks.db"),
    )
    app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)
    app.config.setdefault("JWT_TTL_SECONDS", int(os.environ.get("JWT_TTL_SECONDS", 86400)))

    if config_override:
        app.config.update(config_override)

    # Initialise extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(views_bp)

    # Register error handlers
    _register_error_handlers(app)

    return app


def _register_error_handlers(app):
    from flask import jsonify

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": str(e.description)}), 400

    @app.errorhandler(401)
    def unauthorised(e):
        return jsonify({"error": "Authentication required"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "You do not have permission to perform this action"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "An unexpected error occurred"}), 500
