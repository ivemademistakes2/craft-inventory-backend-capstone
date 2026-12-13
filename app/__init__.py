import click
from werkzeug.security import generate_password_hash
from config import Config, DevelopmentConfig, ProductionConfig, TestingConfig
from flask import Flask, jsonify
from .extensions import db, migrate
from app.models import User
from app.auth.routes import auth_bp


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
    from app.auth.routes import auth_bp
    from app.items.routes import items_bp
    from app.users.routes import users_bp
    from app.admin.routes import admin_bp

    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(items_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(admin_bp)

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True, help="Admin username")
    @click.option(
        "--password",
        prompt=True,
        hide_input=True,
        confirmation_prompt=True,
        help="Admin password",
    )
    def create_admin(username, password):
        username = username.strip()

        if len(username) < 8 or len(username) > 24:
            raise click.ClickException("Username must be between 8 and 24 characters.")

        if len(password) < 8 or not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
            raise click.ClickException(
                "Password must be at least 8 characters and contain at least one letter and one number."
            )

        user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()

        if user:
            user.role = "admin"
            db.session.commit()
            click.echo(f"Updated {username} to admin.")
        else:
            new_admin = User(
                username=username,
                password_hash=generate_password_hash(password),
                role="admin",
            )
            db.session.add(new_admin)
            db.session.commit()
            click.echo(f"Created admin user {username}.")


    @app.errorhandler(400)
    def handle_400(err):
        return jsonify({"code": "BAD_REQUEST", "message": "Bad request"}), 400

    @app.errorhandler(401)
    def handle_401(err):
        return jsonify({"code": "UNAUTHORIZED", "message": "Authentication required"}), 401

    @app.errorhandler(403)
    def handle_403(err):
        return jsonify({"code": "FORBIDDEN", "message": "Forbidden"}), 403


    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({"code": "NOT_FOUND", "message": "Resource not found"}), 404


    @app.errorhandler(405)
    def handle_405(err):
        return jsonify({"code": "METHOD_NOT_ALLOWED", "message": "Method not allowed"}), 405


    @app.errorhandler(500)
    def handle_500(err):
        return jsonify({"code": "SERVER_ERROR", "message": "Internal server error"}), 500
    

    return app  