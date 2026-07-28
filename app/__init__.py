from flask import Flask
from app.extensions import db, migrate
from app.config import Config


def create_app(config_object: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.routes import routes_bp

    app.register_blueprint(routes_bp, url_prefix="/")

    return app
