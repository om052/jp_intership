from __future__ import annotations

from flask import Blueprint, jsonify, request

from models import db
from models.email import EmailRecord
from services.classifier import classify_email
from services.email_service import parse_email_csv

emails_bp = Blueprint("emails", __name__)


@emails_bp.post("/upload")
def upload_emails() -> tuple:
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "CSV file is required"}), 400

    file = request.files["file"]
    if not file.filename or not file.filename.lower().endswith(".csv"):
        return jsonify({"status": "error", "message": "Only CSV files are allowed"}), 400

    try:
        file_bytes = file.read()
        parsed_emails, duplicate_in_file, invalid_count, total_rows = parse_email_csv(file_bytes)
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to parse CSV: {str(e)}"}), 400

    if total_rows == 0:
        return jsonify({"status": "error", "message": "No valid email addresses found"}), 400

    try:
        existing_emails = {
            row.email for row in EmailRecord.query.filter(EmailRecord.email.in_(parsed_emails)).all()
        }
        new_emails = [email for email in parsed_emails if email not in existing_emails]
        if not new_emails:
            # even if parsed_emails had valid entries, all may already exist
            return jsonify({"status": "error", "message": "All uploaded emails already exist"}), 409

        records = []
        business = 0
        individual = 0
        for email in new_emails:
            category = classify_email(email)
            records.append(EmailRecord(email=email, category=category))
            if category == "BUSINESS":
                business += 1
            else:
                individual += 1

        db.session.add_all(records)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Database error: {str(e)}"}), 500

    return (
        jsonify(
            {
                "status": "success",
                "total_rows": total_rows,
                "valid_emails": len(new_emails),
                "invalid_emails": invalid_count,
                "duplicates_removed": duplicate_in_file + len(existing_emails),
                "business": business,
                "individual": individual,
            }
        ),
        201,
    )


@emails_bp.get("")
def get_emails() -> tuple:
    category = request.args.get("category", "").strip().lower()
    query = EmailRecord.query

    if category:
        if category not in {"business", "individual"}:
            return jsonify({"status": "error", "message": "Invalid category filter"}), 400
        query = query.filter(EmailRecord.category == category.upper())

    records = query.order_by(EmailRecord.id.asc()).all()
    return jsonify({"status": "success", "count": len(records), "emails": [record.to_dict() for record in records]}), 200


@emails_bp.get("/stats")
def email_stats() -> tuple:
    total = EmailRecord.query.count()
    business = EmailRecord.query.filter_by(category="BUSINESS").count()
    individual = EmailRecord.query.filter_by(category="INDIVIDUAL").count()
    return jsonify({"status": "success", "total": total, "business": business, "individual": individual}), 200
