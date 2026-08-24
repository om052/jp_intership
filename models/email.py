from __future__ import annotations

import enum
from datetime import datetime, UTC

from models import db


class EmailRecord(db.Model):
    __tablename__ = "emails"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    category = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))

    recipients = db.relationship("CampaignRecipient", back_populates="email", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "category": self.category,
            "created_at": self.created_at.isoformat(),
        }
