from flask import Blueprint, g, jsonify
from app.auth.decorators import login_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.route("/ping", methods=["GET"])
@login_required
def admin_ping():
    if getattr(g, "current_user_role", None) != "admin":
        return jsonify({
            "code": "FORBIDDEN",
            "message": "Admin access required"
        }), 403

    return jsonify ({
        "status": "ok",
        "message": "pong",
        "user_id": g.current_user_id,
        "role": g.current_user_role,
    }), 200