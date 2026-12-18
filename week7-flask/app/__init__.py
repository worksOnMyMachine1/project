import os

from flask import Flask

from app.assets.routes import assets_bp
from app.config import CONFIGS
from app.db import init_db
from app.errors import register_error_handlers
from app.logging_setup import setup_logging


def create_app(config_name: str = "development") -> Flask:
    if config_name not in CONFIGS:
        raise ValueError(f"Unknown config: {config_name}")

    app = Flask(__name__, static_folder=None)
    app.config.from_object(CONFIGS[config_name])
    app.config["DATABASE_URL"] = os.environ.get("DATABASE_URL")
    if not app.config["DATABASE_URL"]:
        raise RuntimeError("Set the DATABASE_URL environment variable.")

    setup_logging(app)
    init_db(app)
    register_error_handlers(app)
    app.register_blueprint(assets_bp, url_prefix="/api/assets")
    return app
