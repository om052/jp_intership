import io
import tempfile
from pathlib import Path

import pytest

from app import create_app
from models import db


@pytest.fixture()
def client():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "UPLOAD_FOLDER": tempfile.mkdtemp(prefix="demo-api-tests-"),
        }
    )
    with app.app_context():
        db.create_all()
    with app.test_client() as test_client:
        yield test_client
    upload_dir = Path(app.config["UPLOAD_FOLDER"])
    for file_path in upload_dir.glob("*"):
        file_path.unlink()
    upload_dir.rmdir()
    with app.app_context():
        db.drop_all()


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "success"


def test_upload_emails_and_stats(client):
    csv_content = "email\nowner@shop.com\nowner@shop.com\nuser@gmail.com\ninvalid-email\n"
    data = {"file": (io.BytesIO(csv_content.encode("utf-8")), "emails.csv")}
    upload_response = client.post("/api/emails/upload", data=data, content_type="multipart/form-data")
    assert upload_response.status_code == 201
    body = upload_response.get_json()
    assert body["total_uploaded"] == 2
    assert body["duplicates_removed"] == 1

    stats_response = client.get("/api/emails/stats")
    assert stats_response.status_code == 200
    stats = stats_response.get_json()
    assert stats["total"] == 2
    assert stats["business"] == 1
    assert stats["individual"] == 1


def test_lead_search_and_filters(client):
    search_payload = {
        "keyword": "singing bowl",
        "countries": ["USA", "UK"],
        "limit": 5,
        "seed_urls": ["https://example.com"],
    }
    response = client.post("/api/leads/search", json=search_payload)
    assert response.status_code == 200
    body = response.get_json()
    assert body["count"] >= 1

    usa_response = client.get("/api/leads?country=USA")
    assert usa_response.status_code == 200
    usa_body = usa_response.get_json()
    assert usa_body["count"] >= 1


def test_campaign_send_and_report(client):
    csv_content = "email\nowner@shop.com\nuser@gmail.com\nsales@company.com\n"
    data = {"file": (io.BytesIO(csv_content.encode("utf-8")), "emails.csv")}
    client.post("/api/emails/upload", data=data, content_type="multipart/form-data")

    create_response = client.post(
        "/api/campaigns",
        json={
            "subject": "Demo Campaign",
            "content": "Hello from demo campaign.",
            "audience": "all",
        },
    )
    assert create_response.status_code == 201
    campaign_id = create_response.get_json()["campaign"]["id"]

    send_response = client.post(f"/api/campaigns/{campaign_id}/send")
    assert send_response.status_code == 200

    report_response = client.get(f"/api/campaigns/{campaign_id}/report")
    assert report_response.status_code == 200
    report = report_response.get_json()
    assert report["total"] == 3

    export_response = client.get(f"/api/export/campaign/{campaign_id}")
    assert export_response.status_code == 200
    assert export_response.mimetype == "text/csv"


def test_lead_crud(client):
    search_payload = {"keyword": "usa", "countries": ["USA"], "limit": 1, "seed_urls": []}
    client.post("/api/leads/search", json=search_payload)
    first_lead = client.get("/api/leads").get_json()["leads"][0]

    update_response = client.put(
        f"/api/leads/{first_lead['id']}",
        json={"contacted": True, "country": "USA"},
    )
    assert update_response.status_code == 200
    assert update_response.get_json()["lead"]["contacted"] is True

    delete_response = client.delete(f"/api/leads/{first_lead['id']}")
    assert delete_response.status_code == 200


def test_catalog_upload_validation(client):
    fake_pdf = b"%PDF-1.4 demo file"
    response = client.post(
        "/api/catalog/upload",
        data={"file": (io.BytesIO(fake_pdf), "catalog.pdf")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 201

    dup_response = client.post(
        "/api/catalog/upload",
        data={"file": (io.BytesIO(fake_pdf), "catalog.pdf")},
        content_type="multipart/form-data",
    )
    assert dup_response.status_code == 409
