from __future__ import annotations

from __future__ import annotations

from datetime import datetime, UTC

from models import db


class Campaign(db.Model):
    __tablename__ = "campaigns"

    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    audience = db.Column(db.String(30), nullable=True)
    attachment = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))

    recipients = db.relationship("CampaignRecipient", back_populates="campaign", cascade="all, delete-orphan")
    delivery_logs = db.relationship("DeliveryLog", back_populates="campaign", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject": self.subject,
            "content": self.content,
            "audience": self.audience,
            "attachment": self.attachment,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }
