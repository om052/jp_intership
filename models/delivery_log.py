from __future__ import annotations

from datetime import datetime, UTC

from models import db


class DeliveryLog(db.Model):
    __tablename__ = "delivery_logs"

    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer, db.ForeignKey("campaigns.id"), nullable=False, index=True)
    recipient = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    message = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))

    campaign = db.relationship("Campaign", back_populates="delivery_logs")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "campaign_id": self.campaign_id,
            "recipient": self.recipient,
            "status": self.status,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
        }
