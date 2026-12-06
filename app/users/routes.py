from flask import Blueprint, g, jsonify, request
from app.auth.decorators import login_required
from app.extensions import db
from app.models import User


users_bp = Blueprint("users", __name__, url_prefix="/users")


def validation_error(message: str):
    return jsonify({"code": "VALIDATION_ERROR", "message": message}), 400


@users_bp.route("/me", methods=["GET"])
@login_required
def get_my_profile():
    user = db.session.execute(
        db.select(User).filter_by(id=g.current_user_id)
    ).scalar_one_or_none()

    if not user:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User not found"
        }), 404

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat() + "Z" if user.created_at else None,
    }), 200


@users_bp.route("/me", methods=["PATCH"])
@login_required
def update_my_profile():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error("Request body must be JSON")

    user = db.session.execute(
        db.select(User).filter_by(id=g.current_user_id)
    ).scalar_one_or_none()

    if not user:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User not found"
        }), 404

    if "username" in data:
        username = data.get("username")

        if not isinstance(username, str) or not username.strip():
            return validation_error("Username is required")

        username = username.strip()
        if len(username) < 8 or len(username) > 24:
            return validation_error("Username must be between 8 and 24 characters")

        existing_user = db.session.execute(
            db.select(User).filter(
                User.username == username,
                User.id != user.id
            )
        ).scalar_one_or_none()

        if existing_user:
            return jsonify({
                "code": "USERNAME_TAKEN",
                "message": "Username already exists"
            }), 409

        user.username = username
        db.session.commit()

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat() + "Z" if user.created_at else None,
    }), 200