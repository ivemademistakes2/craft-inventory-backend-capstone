from flask import Blueprint, g, jsonify, request
from app.auth.decorators import login_required
from app.auth.routes import validation_error
from app.extensions import db
from app.models import InventoryItem


items_bp = Blueprint("items", __name__, url_prefix="/items")

@items_bp.route("", methods=["GET"])
@login_required
def list_items():
    raw_page = request.args.get("page", "1")
    raw_per_page = request.args.get("per_page", "20")

    try:
        page = int(raw_page)
    except (TypeError, ValueError):
        return validation_error("page must be a positive integer")

    if page < 1:
        return validation_error("page must be a positive integer")

    try:
        per_page = int(raw_per_page)
    except (TypeError, ValueError):
        return validation_error("per_page must be between 1 and 50")

    if per_page < 1 or per_page > 50:
        return validation_error("per_page must be between 1 and 50")

    base_query = InventoryItem.query.filter_by(user_id=g.current_user_id)
    total = base_query.count()
    pages = (total + per_page - 1) // per_page

    offset = (page - 1) * per_page
    items = (
        base_query
        .order_by(InventoryItem.created_at.desc())
        .limit(per_page)
        .offset(offset)
        .all()
    )
    
    return jsonify({
        "items": [item.to_dict() for item in items],
        "page": page,
        "per_page": per_page,
        "total": total, 
        "pages": pages,
    }), 200

@items_bp.route("", methods=["POST"])
@login_required
def create_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"code": "INVALID_JSON", "message": "Request body must be a JSON object"}), 400

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return validation_error("name is required")
    
    quantity = data.get("quantity", 0)
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
        return validation_error("quantity must be a non-negative integer")
    
    item = InventoryItem(
        user_id=g.current_user_id, 
        name=name.strip(),
        category=data.get("category"),
        quantity=quantity,
        unit=data.get("unit"),
        notes=data.get("notes"),
    )
    db.session.add(item)
    db.session.commit()

    return jsonify(item.to_dict()), 201


@items_bp.route("/<int:item_id>", methods=["GET"])
@login_required
def get_item(item_id):
    item = InventoryItem.query.filter_by(
        id=item_id,
        user_id=g.current_user_id,
    ).first()
    if item is None:
        return jsonify({"code": "NOT_FOUND", "message": "Item not found"}), 404

    return jsonify(item.to_dict()), 200


@items_bp.route("/<int:item_id>", methods=["PATCH"])
@login_required
def update_item(item_id):
    item = InventoryItem.query.filter_by(id=item_id, user_id=g.current_user_id).first()
    if item is None:
        return jsonify({"code": "NOT_FOUND", "message": "Item not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"code": "INVALID_JSON", "message": "Request body must be a JSON object"}), 400

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return validation_error("Name must be a non-empty string")
        item.name = name.strip()

    if "quantity" in data:
        quantity = data["quantity"]
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            return validation_error("Quantity must be a non-negative integer")
        item.quantity = quantity

    if "category" in data:
        item.category = data["category"]

    if "unit" in data:
        item.unit = data["unit"]

    if "notes" in data:
        item.notes = data["notes"]

    db.session.commit()
    return jsonify(item.to_dict()), 200


@items_bp.route("/<int:item_id>", methods=["DELETE"])
@login_required
def delete_item(item_id):
    item = InventoryItem.query.filter_by(
       id=item_id,
       user_id=g.current_user_id, 
    ).first()
    if item is None:
        return jsonify({"code": "NOT_FOUND", "message": "Item not found"}), 404

    db.session.delete(item)
    db.session.commit()
    return "", 204