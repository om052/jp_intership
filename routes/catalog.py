from __future__ import annotations

import os
import uuid
import mimetypes

from flask import Blueprint, current_app, jsonify, request, url_for
from werkzeug.utils import secure_filename

from models import db
from models.catalog import Catalog

catalog_bp = Blueprint("catalog", __name__)

MAX_CATALOG_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_MIME = {"application/pdf"}
ALLOWED_EXT = {".pdf"}


def _make_upload_dir() -> str:
    base = current_app.config.get("UPLOAD_FOLDER", "uploads")
    upload_dir = os.path.join(base, "catalogs")
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir


@catalog_bp.post("/upload")
def upload_catalog() -> tuple:
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "PDF file is required"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"status": "error", "message": "Filename is required"}), 400

    filename = secure_filename(file.filename)
    name_lower = filename.lower()
    _, ext = os.path.splitext(name_lower)
    if ext not in ALLOWED_EXT:
        return jsonify({"status": "error", "message": "Only PDF files are allowed"}), 400

    # MIME check
    mimetype = file.mimetype or mimetypes.guess_type(filename)[0]
    if mimetype not in ALLOWED_MIME:
        return jsonify({"status": "error", "message": "Only PDF files are allowed"}), 400

    # size check
    try:
        file.stream.seek(0, os.SEEK_END)
        size = file.stream.tell()
        file.stream.seek(0)
    except Exception:
        return jsonify({"status": "error", "message": "Unable to read file size"}), 400

    if size > MAX_CATALOG_SIZE:
        return jsonify({"status": "error", "message": "File exceeds size limit (10 MB)"}), 400

    upload_dir = _make_upload_dir()

    # ensure unique stored filename
    stored_filename = filename
    stored_path = os.path.join(upload_dir, stored_filename)
    if os.path.exists(stored_path):
        unique_suffix = uuid.uuid4().hex
        stored_filename = f"{os.path.splitext(filename)[0]}-{unique_suffix}{ext}"
        stored_path = os.path.join(upload_dir, stored_filename)

    try:
        file.save(stored_path)
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to save file: {str(e)}"}), 500

    # Persist metadata in DB
    try:
        catalog = Catalog(
            original_filename=filename,
            stored_filename=stored_filename,
            file_path=stored_path,
            file_size=size,
        )
        db.session.add(catalog)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        # cleanup saved file
        try:
            os.remove(stored_path)
        except Exception:
            pass
        return jsonify({"status": "error", "message": f"Database error: {str(e)}"}), 500

    return (
        jsonify(
            {
                "status": "success",
                "message": "Catalog uploaded successfully",
                "catalog": {"id": catalog.id, "filename": catalog.original_filename, "size": catalog.file_size},
            }
        ),
        201,
    )
