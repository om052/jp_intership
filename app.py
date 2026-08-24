from __future__ import annotations

from datetime import datetime, UTC

from flask import Flask, jsonify, request
from flask_cors import CORS

from config import Config
from models import db
from models.campaign import Campaign
from models.campaign_recipient import CampaignRecipient
from models.delivery_log import DeliveryLog
from models.email import EmailRecord
from models.lead import Lead
from routes.campaigns import campaigns_bp
from routes.catalog import catalog_bp
from routes.catalogs import catalogs_bp
from routes.emails import emails_bp
from routes.export import export_bp
from routes.leads import leads_bp
from routes.delivery_logs import delivery_logs_bp
from services.classifier import classify_email


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    CORS(app)
    db.init_app(app)

    # Ensure database directory exists and create tables on startup (no data deletion)
    try:
        from pathlib import Path

        db_path = None
        if app.config.get("SQLALCHEMY_DATABASE_URI", "").startswith("sqlite:///"):
            db_path = app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        with app.app_context():
            db.create_all()
    except Exception:
        # If creating the DB fails at startup, continue and let /api/db/status report errors
        pass

    app.register_blueprint(emails_bp, url_prefix="/api/emails")
    app.register_blueprint(leads_bp, url_prefix="/api/leads")
    app.register_blueprint(campaigns_bp, url_prefix="/api/campaigns")
    app.register_blueprint(catalog_bp, url_prefix="/api/catalog")
    app.register_blueprint(catalogs_bp, url_prefix="/api/catalogs")
    app.register_blueprint(export_bp, url_prefix="/api/export")
    app.register_blueprint(delivery_logs_bp, url_prefix="/api/delivery-logs")

    @app.get("/api/health")
    def health() -> tuple:
        return jsonify({"status": "success", "message": "Demo API is running"}), 200

    @app.get("/api/db/status")
    def db_status() -> tuple:
        try:
            # simple query to test DB connectivity
            with app.app_context():
                from sqlalchemy import text

                db.session.execute(text("SELECT 1"))
            return jsonify({"status": "success", "database": "connected"}), 200
        except Exception as e:
            return jsonify({"status": "error", "database": "disconnected", "message": str(e)}), 500

    @app.post("/api/demo/seed")
    def seed_demo_endpoint() -> tuple:
        reset = request.args.get("reset", "true").lower() == "true"
        seed_demo_data(reset=reset)
        return jsonify({"status": "success", "message": "Demo data inserted"}), 201

    @app.cli.command("init-db")
    def init_db_command() -> None:
        with app.app_context():
            db.create_all()
        print("Database tables created.")

    @app.cli.command("seed-demo")
    def seed_demo_command() -> None:
        with app.app_context():
            seed_demo_data(reset=True)
        print("Demo data seeded.")

    @app.errorhandler(404)
    def not_found(_error):  # type: ignore[no-untyped-def]
        return jsonify({"status": "error", "message": "Resource not found"}), 404

    return app


def seed_demo_data(reset: bool = True) -> None:
    if reset:
        db.session.query(DeliveryLog).delete()
        db.session.query(CampaignRecipient).delete()
        db.session.query(Campaign).delete()
        db.session.query(Lead).delete()
        db.session.query(EmailRecord).delete()
        db.session.commit()

    demo_emails = [
        "owner@himalayanimports.com",
        "sales@tibetcrafts.co.uk",
        "contact@zenwholesale.in",
        "hello@gmail.com",
        "support@yahoo.com",
        "buyer@mindfulgifts.ca",
        "orders@artisantraders.com",
        "person@hotmail.com",
        "admin@soundhealinghub.org",
        "team@bellcraft.jp",
    ]
    for email in demo_emails:
        db.session.add(EmailRecord(email=email, category=classify_email(email)))

    demo_leads = [
        Lead(name="Zen Imports", email="info@zenimports.com", phone="+1-212-555-0101", country="USA", website="https://zenimports.com", keyword="singing bowls wholesale", contacted=False),
        Lead(name="UK Bowl Mart", email="hello@ukbowlmart.co.uk", phone="+44-20-5555-1002", country="UK", website="https://ukbowlmart.co.uk", keyword="handicrafts", contacted=True),
        Lead(name="Calm House", email="team@calmhouse.ca", phone="+1-416-555-1003", country="Canada", website="https://calmhouse.ca", keyword="craft products", contacted=False),
        Lead(name="Bowl Source", email="sales@bowlsource.in", phone="+91-80-5550-1004", country="India", website="https://bowlsource.in", keyword="export", contacted=True),
        Lead(name="Meditation Trade", email="contact@medtrade.com", phone="+1-310-555-1005", country="USA", website="https://medtrade.com", keyword="craft products", contacted=False),
        Lead(name="Healing Retail", email="retail@healingretail.com", phone="+1-617-555-1006", country="USA", website="https://healingretail.com", keyword="handicrafts", contacted=False),
        Lead(name="London Gifts", email="buyers@londongifts.co.uk", phone="+44-161-555-1007", country="UK", website="https://londongifts.co.uk", keyword="export", contacted=True),
        Lead(name="Harmony Shop", email="reach@harmonyshop.com.au", phone="+61-2-5550-1008", country="Australia", website="https://harmonyshop.com.au", keyword="craft products", contacted=False),
        Lead(name="Aura Deals", email="hello@auradeals.de", phone="+49-30-5550-1009", country="Germany", website="https://auradeals.de", keyword="handicrafts", contacted=False),
        Lead(name="Bodhi Traders", email="sales@bodhitraders.com", phone="+1-703-555-1010", country="USA", website="https://bodhitraders.com", keyword="singing bowls wholesale", contacted=True),
        Lead(name="Global Exports Ltd", email="info@globalexports.example", phone="+1-555-000-1013", country="USA", website="https://globalexports.example", keyword="export", contacted=False),
        Lead(name="Artisan Traders", email="sales@artisantraders.example", phone="+44-20-555-1014", country="UK", website="https://artisantraders.example", keyword="handicrafts", contacted=False),
        Lead(name="Crafts Wholesale", email="contact@craftswholesale.example", phone="+61-2-555-1015", country="Australia", website="https://craftswholesale.example", keyword="singing bowls wholesale", contacted=False),
        Lead(name="Sourcing Hub", email="info@sourcinghub.example", phone="+1-800-555-1016", country="USA", website="https://sourcinghub.example", keyword="export", contacted=False),
        Lead(name="Export House", email="contact@exporthouse.example", phone="+44-20-555-1017", country="UK", website="https://exporthouse.example", keyword="export", contacted=False),
    ]
    db.session.add_all(demo_leads)
    db.session.flush()

    campaign1 = Campaign(
        subject="Singing Bowl Catalog",
        content="Hello, please find our latest catalog attached.",
        audience="BUSINESS",
        attachment="demo-catalog.pdf",
        status="SENT",
    )
    campaign2 = Campaign(
        subject="New Season Offers",
        content="We have new products for your store this season.",
        audience="BOTH",
        attachment=None,
        status="DRAFT",
    )
    db.session.add_all([campaign1, campaign2])
    db.session.flush()

    recipients = EmailRecord.query.limit(4).all()
    for recipient in recipients:
        # create a campaign recipient
        created_at = datetime.now(UTC)
        # simple deterministic status for demo: every 3rd is FAILED
        status = "SENT" if recipient.id % 3 != 0 else "FAILED"
        db.session.add(CampaignRecipient(campaign_id=campaign1.id, email_id=recipient.id, status=status, sent_at=created_at))
        # create a delivery log entry
        db.session.add(
            DeliveryLog(
                campaign_id=campaign1.id,
                recipient=recipient.email,
                status=status,
                message=None,
                timestamp=created_at,
            )
        )

    db.session.commit()


app = create_app()


@app.get('/')
def index():
    return jsonify({"status": "success", "message": "Welcome to Demo API - use /api/health"}), 200

if __name__ == "__main__":
    app.run(debug=True)

