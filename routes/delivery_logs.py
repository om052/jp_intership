from __future__ import annotations

from flask import Blueprint, jsonify, request

from models import db
from models.delivery_log import DeliveryLog


delivery_logs_bp = Blueprint("delivery_logs", __name__)


@delivery_logs_bp.get("")
def list_delivery_logs() -> tuple:
    status = request.args.get("status", "").strip().upper()
    query = DeliveryLog.query
    if status:
        if status not in {"SENT", "FAILED", "PENDING"}:
            return jsonify({"status": "error", "message": "Invalid status filter"}), 400
        query = query.filter(DeliveryLog.status == status)

    logs = query.order_by(DeliveryLog.id.desc()).all()
    return (
        jsonify({
            "status": "success",
            "count": len(logs),
            "delivery_logs": [l.to_dict() for l in logs],
        }),
        200,
    )
