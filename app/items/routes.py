from flask import g, jsonify
from app.auth.decorators import login_required
from app.items import items_bp
from app.models import InventoryItem


@items_bp.route("", methods=["GET"])
@login_required
def list_items():
    items = (
        InventoryItem.query
        .filter_by(user_id=g.current_user_id)
        .order_by(InventoryItem.created_at.desc())
        .all()
    )
    return jsonify([item.to_dict() for item in items]), 200
