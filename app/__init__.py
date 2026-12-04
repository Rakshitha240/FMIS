"""Application factory for the Local Farmer Market Information System."""

from flask import Flask, render_template

from config import get_config

from .extensions import db, login_manager, migrate


def create_app(config_object=None):
    """Create and configure a Flask application.

    ``config_object`` is optional and is mainly useful in tests, e.g.
    ``create_app(TestingConfig)``. Normal runs use the environment-driven
    configuration returned by ``get_config()``.
    """
    app = Flask(__name__)

    config = config_object or get_config()
    app.config.from_object(config)
    config.validate()

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Flask-Login expects a loader to exist. Until Phase 2 adds real users,
    # this keeps every request anonymous; it does not implement authentication.
    @login_manager.user_loader
    def load_placeholder_user(user_id):
        return None

    from .routes.home import home_bp

    app.register_blueprint(home_bp)
    _register_error_handlers(app)

    return app


def _register_error_handlers(app: Flask) -> None:
    """Render friendly pages for the most common HTTP errors."""

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        # A failed database transaction can leave the session unusable.
        db.session.rollback()
        return render_template("errors/500.html"), 500
