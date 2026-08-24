from __future__ import annotations

from datetime import datetime, UTC

from models import db


class CampaignRecipient(db.Model):
    __tablename__ = "campaign_recipients"

    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer, db.ForeignKey("campaigns.id"), nullable=False)
    email_id = db.Column(db.Integer, db.ForeignKey("emails.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="PENDING")
    sent_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))

    __table_args__ = (db.UniqueConstraint("campaign_id", "email_id", name="uq_campaign_email"),)

    campaign = db.relationship("Campaign", back_populates="recipients")
    email = db.relationship("EmailRecord", back_populates="recipients")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "campaign_id": self.campaign_id,
            "email_id": self.email_id,
            "status": self.status,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "created_at": self.created_at.isoformat(),
        }
