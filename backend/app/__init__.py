"""CareGap Flask app factory."""

from flask import Flask

from .config import Config, DevConfig
from .extensions import db, server_session


def create_app(config_class: type[Config] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class or DevConfig)

    db.init_app(app)
    app.config["SESSION_SQLALCHEMY"] = db
    server_session.init_app(app)

    from .api import api_bp
    from .auth import auth_bp

    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/auth")

    return app
