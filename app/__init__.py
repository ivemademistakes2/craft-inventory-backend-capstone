from config import Config, DevelopmentConfig, ProductionConfig, TestingConfig
from flask import Flask
from .extensions import db, migrate


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def create_app(config_name=None):
    app = Flask(__name__)

    key = (config_name or "development").lower()
    selected_config = CONFIG_MAP.get(key, Config)
    app.config.from_object(selected_config)
    print("SHOW_ENV is:", app.config.get("SHOW_ENV"))

    db.init_app(app)
    migrate.init_app(app,db)

    from . import models

    from .main import main_bp
    from app.auth import auth_bp
    from app.items import items_bp
    from app.users.routes import users_bp

    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(items_bp)
    app.register_blueprint(users_bp)
    
    return app  