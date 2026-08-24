from __future__ import annotations

from flask import Blueprint, jsonify, request

from models import db
from models.lead import Lead
from services.email_service import is_valid_email, normalize_email
from services.lead_service import is_valid_country, is_valid_url, search_mock_leads

leads_bp = Blueprint("leads", __name__)


@leads_bp.post("/search")
def search_leads() -> tuple:
    data = request.get_json(silent=True) or {}
    keyword = str(data.get("keyword", "")).strip()
    # accept either a single country string or a list of countries
    countries_input = data.get("countries")
    country_single = data.get("country")
    countries = []
    if isinstance(countries_input, list):
        countries = countries_input
    elif isinstance(country_single, str) and country_single.strip():
        countries = [country_single.strip()]

    limit = data.get("limit", 10)
    seed_urls = data.get("seed_urls", [])

    if not keyword:
        return jsonify({"status": "error", "message": "keyword is required"}), 400
    if not isinstance(countries, list):
        return jsonify({"status": "error", "message": "countries must be a list"}), 400
    if not isinstance(seed_urls, list):
        return jsonify({"status": "error", "message": "seed_urls must be a list"}), 400
    if not isinstance(limit, int) or limit < 1 or limit > 100:
        return jsonify({"status": "error", "message": "limit must be between 1 and 100"}), 400

    for country in countries:
        if not isinstance(country, str) or not is_valid_country(country):
            return jsonify({"status": "error", "message": f"Invalid country value: {country}"}), 400
    for url in seed_urls:
        if not isinstance(url, str) or not is_valid_url(url):
            return jsonify({"status": "error", "message": f"Invalid seed URL: {url}"}), 400

    results = search_mock_leads(keyword, countries, limit)
    saved_count = 0
    for lead_data in results:
        normalized = normalize_email(lead_data.get("email", ""))
        existing = Lead.query.filter_by(email=normalized).first()
        if existing:
            continue
        lead = Lead(
            name=lead_data.get("name"),
            email=normalized,
            phone=lead_data.get("phone"),
            country=lead_data.get("country"),
            website=lead_data.get("website"),
            keyword=lead_data.get("keyword"),
            contacted=False,
        )
        db.session.add(lead)
        saved_count += 1

    db.session.commit()
    return jsonify({
        "status": "success",
        "keyword": keyword,
        "country": countries[0] if countries else None,
        "count": len(results),
        "saved": saved_count,
        "leads": results,
    }), 200


@leads_bp.get("")
def get_leads() -> tuple:
    country = request.args.get("country", "").strip()
    contacted = request.args.get("contacted", "").strip().lower()

    query = Lead.query
    if country:
        query = query.filter(Lead.country.ilike(country))
    if contacted:
        if contacted not in {"true", "false"}:
            return jsonify({"status": "error", "message": "contacted must be true or false"}), 400
        query = query.filter_by(contacted=contacted == "true")

    leads = query.order_by(Lead.id.asc()).all()
    return jsonify({"status": "success", "count": len(leads), "leads": [lead.to_dict() for lead in leads]}), 200


@leads_bp.get("/<int:lead_id>")
def get_lead(lead_id: int) -> tuple:
    lead = db.session.get(Lead, lead_id)
    if not lead:
        return jsonify({"status": "error", "message": "Lead not found"}), 404
    return jsonify({"status": "success", "lead": lead.to_dict()}), 200


@leads_bp.post("")
def create_lead() -> tuple:
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    phone = str(data.get("phone", "")).strip()
    country = str(data.get("country", "")).strip()
    website = str(data.get("website", "")).strip()
    keyword = str(data.get("keyword", "")).strip() or None

    if not name:
        return jsonify({"status": "error", "message": "name is required"}), 400
    if not email:
        return jsonify({"status": "error", "message": "email is required"}), 400
    normalized = normalize_email(email)
    if not is_valid_email(normalized):
        return jsonify({"status": "error", "message": "Email address is invalid"}), 400
    if not country or not is_valid_country(country):
        return jsonify({"status": "error", "message": "country is required and must be valid"}), 400
    if website and not is_valid_url(website):
        return jsonify({"status": "error", "message": "Invalid website URL"}), 400

    existing = Lead.query.filter_by(email=normalized).first()
    if existing:
        return jsonify({"status": "error", "message": "Lead with this email already exists"}), 409

    lead = Lead(name=name, email=normalized, phone=phone, country=country, website=website, keyword=keyword, contacted=False)
    db.session.add(lead)
    db.session.commit()
    return jsonify({"status": "success", "lead": lead.to_dict()}), 201


@leads_bp.put("/<int:lead_id>")
def update_lead(lead_id: int) -> tuple:
    lead = db.session.get(Lead, lead_id)
    if not lead:
        return jsonify({"status": "error", "message": "Lead not found"}), 404

    data = request.get_json(silent=True) or {}
    if "name" in data:
        if not str(data["name"]).strip():
            return jsonify({"status": "error", "message": "name cannot be empty"}), 400
        lead.name = str(data["name"]).strip()
    if "email" in data:
        normalized = normalize_email(str(data["email"]))
        if not is_valid_email(normalized):
            return jsonify({"status": "error", "message": "Email address is invalid"}), 400
        existing = Lead.query.filter(Lead.email == normalized, Lead.id != lead.id).first()
        if existing:
            return jsonify({"status": "error", "message": "Lead email already exists"}), 409
        lead.email = normalized
    if "phone" in data:
        lead.phone = str(data["phone"]).strip()
    if "country" in data:
        if not is_valid_country(str(data["country"])):
            return jsonify({"status": "error", "message": "Invalid country"}), 400
        lead.country = str(data["country"]).strip()
    if "website" in data:
        website = str(data["website"]).strip()
        if website and not is_valid_url(website):
            return jsonify({"status": "error", "message": "Invalid website URL"}), 400
        lead.website = website
    if "contacted" in data:
        if not isinstance(data["contacted"], bool):
            return jsonify({"status": "error", "message": "contacted must be boolean"}), 400
        lead.contacted = data["contacted"]

    db.session.commit()
    return jsonify({"status": "success", "lead": lead.to_dict()}), 200


@leads_bp.delete("/<int:lead_id>")
def delete_lead(lead_id: int) -> tuple:
    lead = db.session.get(Lead, lead_id)
    if not lead:
        return jsonify({"status": "error", "message": "Lead not found"}), 404
    db.session.delete(lead)
    db.session.commit()
    return jsonify({"status": "success", "message": "Lead deleted successfully"}), 200


@leads_bp.patch("/<int:lead_id>/contacted")
def mark_contacted(lead_id: int) -> tuple:
    lead = db.session.get(Lead, lead_id)
    if not lead:
        return jsonify({"status": "error", "message": "Lead not found"}), 404
    data = request.get_json(silent=True) or {}
    if "contacted" not in data or not isinstance(data["contacted"], bool):
        return jsonify({"status": "error", "message": "contacted must be a boolean"}), 400
    lead.contacted = data["contacted"]
    db.session.commit()
    return jsonify({"status": "success", "lead": lead.to_dict()}), 200


@leads_bp.post("/reset")
def reset_leads() -> tuple:
    deleted = Lead.query.delete()
    db.session.commit()
    return jsonify({"status": "success", "message": "Leads reset", "deleted": deleted}), 200
