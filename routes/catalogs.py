from __future__ import annotations

import os
from flask import Blueprint, current_app, jsonify, send_from_directory
from models import db
from models.catalog import Catalog

catalogs_bp = Blueprint("catalogs", __name__)


@catalogs_bp.get("")
def list_catalogs() -> tuple:
    catalogs = Catalog.query.order_by(Catalog.id.desc()).all()
    return jsonify({"status": "success", "count": len(catalogs), "catalogs": [c.to_dict() for c in catalogs]}), 200


@catalogs_bp.get("/<int:catalog_id>")
def get_catalog(catalog_id: int) -> tuple:
    catalog = db.session.get(Catalog, catalog_id)
    if not catalog:
        return jsonify({"status": "error", "message": "Catalog not found"}), 404
    return jsonify({"status": "success", "catalog": catalog.to_dict()}), 200


@catalogs_bp.get("/<int:catalog_id>/download")
def download_catalog(catalog_id: int):
    catalog = db.session.get(Catalog, catalog_id)
    if not catalog:
        return jsonify({"status": "error", "message": "Catalog not found"}), 404

    directory = os.path.dirname(catalog.file_path)
    filename = catalog.stored_filename
    # ensure that file exists and path is inside uploads folder
    uploads_root = os.path.abspath(current_app.config.get("UPLOAD_FOLDER", "uploads"))
    file_path = os.path.abspath(catalog.file_path)
    if not file_path.startswith(uploads_root):
        return jsonify({"status": "error", "message": "Unauthorized file path"}), 403
    if not os.path.exists(file_path):
        return jsonify({"status": "error", "message": "File not found on disk"}), 404

    return send_from_directory(directory, filename, as_attachment=True)


@catalogs_bp.delete("/<int:catalog_id>")
def delete_catalog(catalog_id: int) -> tuple:
    catalog = db.session.get(Catalog, catalog_id)
    if not catalog:
        return jsonify({"status": "error", "message": "Catalog not found"}), 404

    # remove file
    try:
        if os.path.exists(catalog.file_path):
            os.remove(catalog.file_path)
    except Exception:
        # don't fail if file removal fails, continue to remove DB record
        pass

    db.session.delete(catalog)
    db.session.commit()
    return jsonify({"status": "success", "message": "Catalog deleted successfully"}), 200
