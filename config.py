import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'database' / 'demo_api.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_SIZE_BYTES", 5 * 1024 * 1024))
    UPLOAD_FOLDER = str(BASE_DIR / "uploads")
    SECRET_KEY = os.getenv("SECRET_KEY", "demo-api-dev-key")
