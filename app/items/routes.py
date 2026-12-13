from flask import g, jsonify, request
from app.auth.decorators import login_required
from app.extensions import db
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


@items_bp.route("", methods=["POST"])
@login_required
def create_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "INVALID_JSON", "message": "Request body must be a JSON object"}), 400

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return jsonify ({"error": "VALIDATION_ERROR", "message": "name is required"}), 400

    quantity = data.get("quantity", 0)
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
        return jsonify({"error": "VALIDATION_ERROR", "message": "quantity must be a non-negative integer"}), 400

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
        return jsonify({"error": "NOT_FOUND", "message": "Item not found"}), 404

    return jsonify(item.to_dict()), 200


@items_bp.route("/<int:item_id>", methods=["PATCH"])
@login_required
def update_item(item_id):
    item = InventoryItem.query.filter_by(id=item_id, user_id=g.current_user_id).first()
    if item is None:
        return jsonify({"error": "NOT_FOUND", "message": "Item not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "INVALID_JSON", "message": "Request body must be a JSON object"}), 400

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return jsonify({"error": "VALIDATION_ERROR", "message": "Name must be a non-empty string"}), 400
        item.name = name.strip()

    if "quantity" in data:
        quantity = data["quantity"]
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            return jsonify({"error": "VALIDATION_ERROR", "message": "Quantity must be a non-negative integer"}), 400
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
        return jsonify({"error": "NOT_FOUND", "message": "Item not found"}), 404

    db.session.delete(item)
    db.session.commit()
    return "", 204