from __future__ import annotations

from flask import Blueprint, jsonify

from models import db
from models.campaign import Campaign
from models.delivery_log import DeliveryLog
from models.lead import Lead
from models.email import EmailRecord
from services.export_service import csv_response

export_bp = Blueprint("export", __name__)


@export_bp.get("/campaign/<int:campaign_id>")
def export_campaign_report(campaign_id: int):
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign:
        return jsonify({"status": "error", "message": "Campaign not found"}), 404

    logs = DeliveryLog.query.filter_by(campaign_id=campaign_id).order_by(DeliveryLog.id.asc()).all()
    rows = []
    for log in logs:
        # try to find an EmailRecord to get category
        email_rec = EmailRecord.query.filter_by(email=log.recipient).first()
        category = email_rec.category if email_rec else None
        rows.append(
            {
                "recipient": log.recipient,
                "category": category,
                "campaign": campaign.subject,
                "status": log.status,
                "timestamp": log.timestamp.isoformat() if log.timestamp else None,
                "message": log.message,
            }
        )
    return csv_response(
        filename=f"campaign_{campaign_id}_report.csv",
        fieldnames=["recipient", "category", "campaign", "status", "timestamp", "message"],
        rows=rows,
    )


@export_bp.get("/leads")
def export_leads():
    leads = Lead.query.order_by(Lead.id.asc()).all()
    rows = [
        {
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "country": lead.country,
            "website": lead.website,
            "contacted": lead.contacted,
        }
        for lead in leads
    ]
    return csv_response(
        filename="leads_export.csv",
        fieldnames=["name", "email", "phone", "country", "website", "contacted"],
        rows=rows,
    )


@export_bp.get("/emails")
def export_emails():
    emails = EmailRecord.query.order_by(EmailRecord.id.asc()).all()
    rows = [
        {
            "id": e.id,
            "email": e.email,
            "category": e.category,
            "created_at": e.created_at.isoformat(),
        }
        for e in emails
    ]
    return csv_response(
        filename="emails_export.csv",
        fieldnames=["id", "email", "category", "created_at"],
        rows=rows,
    )
