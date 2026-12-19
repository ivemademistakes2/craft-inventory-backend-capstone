from flask import Blueprint, g, jsonify
from app.auth.decorators import login_required


main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    return "Main blueprint is up and running!"

@main_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@main_bp.route("/protected-echo", methods=["GET"])
@login_required 
def protected_echo():
    return jsonify ({
        "message": "authenticated",
        "user_id": g.current_user_id,
        "role": g.current_user_role,
    }), 200