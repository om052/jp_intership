from app import create_app
from models import db
from models.email import EmailRecord
from models.lead import Lead
from models.campaign import Campaign
from models.campaign_recipient import CampaignRecipient
from models.delivery_log import DeliveryLog
from services.classifier import classify_email

app = create_app()

DEMO_EMAILS = [
    ("owner@demo-business.com", "BUSINESS"),
    ("sales@demo-wholesale.com", "BUSINESS"),
    ("contact@demo-store.com", "BUSINESS"),
    ("user1@gmail.com", "INDIVIDUAL"),
    ("user2@yahoo.com", "INDIVIDUAL"),
]

DEMO_LEADS = [
    {"name": "Demo Shop A", "email": "leadA@demo.com", "phone": "+1-555-000-0001", "country": "USA", "website": "https://demoA.example"},
    {"name": "Demo Shop B", "email": "leadB@demo.co.uk", "phone": "+44-20-0000-0002", "country": "UK", "website": "https://demoB.example"},
    {"name": "Demo Shop C", "email": "leadC@demo.ca", "phone": "+1-416-000-0003", "country": "Canada", "website": "https://demoC.example"},
    {"name": "Demo Shop D", "email": "leadD@demo.in", "phone": "+91-80-0000-0004", "country": "India", "website": "https://demoD.example"},
    {"name": "Demo Shop E", "email": "leadE@demo.au", "phone": "+61-2-0000-0005", "country": "Australia", "website": "https://demoE.example"},
]

DEMO_CAMPAIGNS = [
    {"subject": "Demo Catalog", "content": "Please see our demo catalog.", "audience": "business", "attachment": None, "status": "DRAFT"},
    {"subject": "Demo Offer", "content": "Special offers for partners.", "audience": "all", "attachment": None, "status": "DRAFT"},
]


def seed():
    with app.app_context():
        # create tables if not exist
        db.create_all()

        # Emails
        for email, category in DEMO_EMAILS:
            exists = EmailRecord.query.filter_by(email=email).first()
            if not exists:
                rec = EmailRecord(email=email, category=category)
                db.session.add(rec)

        # Leads
        for lead in DEMO_LEADS:
            exists = Lead.query.filter_by(email=lead["email"]).first()
            if not exists:
                db.session.add(Lead(name=lead["name"], email=lead["email"], phone=lead["phone"], country=lead["country"], website=lead["website"]))

        # Campaigns
        for c in DEMO_CAMPAIGNS:
            exists = Campaign.query.filter_by(subject=c["subject"]).first()
            if not exists:
                db.session.add(Campaign(subject=c["subject"], content=c["content"], audience=c["audience"], attachment=c["attachment"], status=c["status"]))

        db.session.commit()

        print("Seeding complete")


if __name__ == "__main__":
    seed()
