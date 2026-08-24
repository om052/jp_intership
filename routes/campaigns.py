from __future__ import annotations

import os
from datetime import datetime, UTC

from flask import Blueprint, current_app, jsonify, request

from models import db
from models.campaign import Campaign
from models.campaign_recipient import CampaignRecipient
from models.delivery_log import DeliveryLog
from models.email import EmailRecord

campaigns_bp = Blueprint("campaigns", __name__)


def delivery_status_for_email(email: str) -> str:
    # deterministic simulation so testing is predictable
    score = sum(ord(ch) for ch in email) % 10
    if score < 7:
        return "SENT"
    if score < 9:
        return "PENDING"
    return "FAILED"


@campaigns_bp.post("")
def create_campaign() -> tuple:
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", "")).strip()
    content = str(data.get("content", "")).strip()
    audience = str(data.get("audience", "")).strip().upper()
    attachment = data.get("attachment")

    if not subject:
        return jsonify({"status": "error", "message": "Campaign subject is required"}), 400
    if not content:
        return jsonify({"status": "error", "message": "Campaign content is required"}), 400
    if audience not in {"BUSINESS", "INDIVIDUAL", "BOTH"}:
        return jsonify({"status": "error", "message": "audience must be BUSINESS, INDIVIDUAL, or BOTH"}), 400

    if attachment:
        upload_path = os.path.join(current_app.config.get("UPLOAD_FOLDER", "uploads"), str(attachment))
        if not os.path.exists(upload_path):
            # do not fail hard if attachment storage isn't used — warn and continue
            return jsonify({"status": "error", "message": "Attachment file does not exist"}), 400

    campaign = Campaign(subject=subject, content=content, audience=audience, attachment=attachment, status="DRAFT")
    try:
        db.session.add(campaign)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Database error: {str(e)}"}), 500

    return jsonify({"status": "success", "campaign": campaign.to_dict()}), 201


@campaigns_bp.get("")
def get_campaigns() -> tuple:
    campaigns = Campaign.query.order_by(Campaign.id.desc()).all()
    return jsonify({"status": "success", "count": len(campaigns), "campaigns": [c.to_dict() for c in campaigns]}), 200


@campaigns_bp.get("/<int:campaign_id>")
def get_campaign(campaign_id: int) -> tuple:
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign:
        return jsonify({"status": "error", "message": "Campaign not found"}), 404
    return jsonify({"status": "success", "campaign": campaign.to_dict()}), 200


@campaigns_bp.post("/<int:campaign_id>/send")
def send_campaign(campaign_id: int) -> tuple:
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign:
        return jsonify({"status": "error", "message": "Campaign not found"}), 404

    existing_logs = DeliveryLog.query.filter_by(campaign_id=campaign_id).count()
    if existing_logs > 0:
        return jsonify({"status": "error", "message": "Campaign already sent"}), 409

    query = EmailRecord.query
    if campaign.audience == "BUSINESS":
        query = query.filter_by(category="BUSINESS")
    elif campaign.audience == "INDIVIDUAL":
        query = query.filter_by(category="INDIVIDUAL")
    # BOTH -> no filter, include all

    recipients = query.order_by(EmailRecord.id.asc()).all()
    if not recipients:
        return jsonify({"status": "error", "message": "No recipients available for this campaign"}), 400

    summary = {"SENT": 0, "FAILED": 0, "PENDING": 0}
    try:
        for recipient in recipients:
            status = delivery_status_for_email(recipient.email)
            summary[status] += 1
            sent_time = datetime.now(UTC)

            # create campaign recipient (unique constraint prevents duplicates)
            cr = CampaignRecipient(campaign_id=campaign.id, email_id=recipient.id, status=status, sent_at=sent_time if status == "SENT" else None)
            db.session.add(cr)

            # create delivery log with optional message for failures
            msg = None
            if status == "FAILED":
                msg = "Simulated delivery failure"

            dl = DeliveryLog(campaign_id=campaign.id, recipient=recipient.email, status=status, message=msg, timestamp=sent_time)
            db.session.add(dl)

        # update campaign status to SENT for demo
        campaign.status = "SENT"
        db.session.add(campaign)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Error during sending simulation: {str(e)}"}), 500

    return (
        jsonify(
            {
                "status": "success",
                "campaign_id": campaign.id,
                "total_recipients": len(recipients),
                "sent": summary["SENT"],
                "failed": summary["FAILED"],
                "pending": summary["PENDING"],
            }
        ),
        200,
    )


@campaigns_bp.get("/<int:campaign_id>/report")
def campaign_report(campaign_id: int) -> tuple:
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign:
        return jsonify({"status": "error", "message": "Campaign not found"}), 404

    logs = DeliveryLog.query.filter_by(campaign_id=campaign_id).order_by(DeliveryLog.id.asc()).all()
    summary = {"SENT": 0, "FAILED": 0, "PENDING": 0}
    records = []
    for log in logs:
        summary[log.status] += 1
        records.append({
            "recipient": log.recipient,
            "status": log.status,
            "message": log.message,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
        })

    return (
        jsonify(
            {
                "status": "success",
                "campaign_id": campaign_id,
                "total": len(logs),
                "sent": summary["SENT"],
                "failed": summary["FAILED"],
                "pending": summary["PENDING"],
                "delivery_records": records,
            }
        ),
        200,
    )
