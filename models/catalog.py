from __future__ import annotations

from datetime import datetime, UTC
import os

from models import db


class Catalog(db.Model):
    __tablename__ = "catalogs"

    id = db.Column(db.Integer, primary_key=True)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False, unique=True)
    file_path = db.Column(db.String(1024), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    uploaded_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "filename": self.original_filename,
            "stored_filename": self.stored_filename,
            "size": self.file_size,
            "uploaded_at": self.uploaded_at.isoformat(),
        }
