from datetime import datetime, timedelta, timezone
import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from app.extensions import db
from app.models import User
from app.auth.decorators import login_required


def validation_error(message: str):
    return jsonify({"code": "VALIDATION_ERROR", "message": message}), 400

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")



@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    # Body check
    if not isinstance(data, dict):
        return validation_error("Request body must be JSON")

    username = data.get("username")
    password = data.get("password")

    # Username checks
    if not isinstance(username, str) or not username.strip():
        return validation_error("Username is required")

    # Username length checks
    username = username.strip()
    if len(username) < 8 or len(username) > 24:
        return validation_error("Username must be between 8 and 24 characters")

    # Password checks
    if not isinstance(password, str) or not password:
        return validation_error("Password is required")

    # Password length checks
    if len(password) < 8:
        return validation_error("Password must be at least 8 characters long")

    # Letter and number check
    has_letter = any(char.isalpha() for char in password)
    has_digit = any(char.isdigit() for char in password)

    if not has_letter or not has_digit:
        return validation_error("Password must contain at least one letter and one number")

    # Duplicate username check
    existing_user = db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()

    if existing_user:
        return jsonify({
            "error": "USERNAME_TAKEN",
            "message": "Username already exists"
        }), 409

    # Hash password
    password_hash = generate_password_hash(password)

    # Create user object
    user = User(username=username, password_hash=password_hash)

    # Save to DB
    db.session.add(user)
    db.session.commit()

    # Format timestamp
    created_at_iso = user.created_at.isoformat() + "Z"

    # Success response 
    return jsonify({
        "id": user.id,
        "username": user.username, 
        "created_at": created_at_iso,
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error("Request body must be JSON")

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not password:
        return validation_error("Password is required")

    username = username.strip()

    user = db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "code": "INVALID_CREDENTIALS",
            "message": "Invalid username or password"
        }), 401

    secret = current_app.config.get("JWT_SECRET")
    if not secret:
        return jsonify({
            "code": "SERVER_MISCONFIGURED",
            "message": "JWT_SECRET is not configured"
        }), 500

    lifetime = current_app.config.get("JWT_LIFETIME_SECONDS", 3600)
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "iat": now, 
        "exp": now + timedelta(seconds=lifetime),
    }

    token = jwt.encode(payload, secret, algorithm="HS256")

    return jsonify({
        "access_token": token, 
        "token_type": "Bearer",
        "expires_in": lifetime,
    }), 200