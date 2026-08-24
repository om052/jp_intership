from __future__ import annotations

import re

COUNTRY_REGEX = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,79}$")
URL_REGEX = re.compile(r"^https?://.+")

MOCK_LEADS = [
    {"name": "Singing Bowl Wholesale Inc", "email": "wholesale@singingbowlusa.com", "phone": "+1-212-000-1001", "country": "USA", "website": "https://singingbowlusa.com", "keyword": "singing bowls wholesale"},
    {"name": "Himalayan Crafts UK", "email": "contact@himalayancrafts.co.uk", "phone": "+44-20-000-1002", "country": "UK", "website": "https://himalayancrafts.co.uk", "keyword": "handicrafts"},
    {"name": "Zen Store Canada", "email": "sales@zenstore.ca", "phone": "+1-416-000-1003", "country": "Canada", "website": "https://zenstore.ca", "keyword": "craft products"},
    {"name": "Nepal Bell House", "email": "hello@nepalbellhouse.com", "phone": "+977-1-000-1004", "country": "Nepal", "website": "https://nepalbellhouse.com", "keyword": "export"},
    {"name": "Sound Healing Shop", "email": "info@soundhealingshop.com", "phone": "+1-617-000-1005", "country": "USA", "website": "https://soundhealingshop.com", "keyword": "singing bowls wholesale"},
    {"name": "Mindful Gifts AU", "email": "buyers@mindfulgifts.au", "phone": "+61-2-000-1006", "country": "Australia", "website": "https://mindfulgifts.au", "keyword": "handicrafts"},
    {"name": "Bowl Traders Germany", "email": "trade@bowltraders.de", "phone": "+49-30-000-1007", "country": "Germany", "website": "https://bowltraders.de", "keyword": "singing bowls wholesale"},
    {"name": "Meditation Store UK", "email": "team@meditationstore.co.uk", "phone": "+44-161-000-1008", "country": "UK", "website": "https://meditationstore.co.uk", "keyword": "craft products"},
    {"name": "Yoga Retail USA", "email": "retail@yogaretail.com", "phone": "+1-702-000-1009", "country": "USA", "website": "https://yogaretail.com", "keyword": "export"},
    {"name": "Calm Commerce", "email": "support@calmcommerce.in", "phone": "+91-80-000-1010", "country": "India", "website": "https://calmcommerce.in", "keyword": "export"},
    {"name": "Temple Market", "email": "hello@templemarket.jp", "phone": "+81-3-000-1011", "country": "Japan", "website": "https://templemarket.jp", "keyword": "handicrafts"},
    {"name": "Healing Partners", "email": "contact@healingpartners.fr", "phone": "+33-1-000-1012", "country": "France", "website": "https://healingpartners.fr", "keyword": "craft products"},
    {"name": "Global Exports Ltd", "email": "info@globalexports.example", "phone": "+1-555-000-1013", "country": "USA", "website": "https://globalexports.example", "keyword": "export"},
    {"name": "Artisan Traders", "email": "sales@artisantraders.example", "phone": "+44-20-555-1014", "country": "UK", "website": "https://artisantraders.example", "keyword": "handicrafts"},
    {"name": "Crafts Wholesale", "email": "contact@craftswholesale.example", "phone": "+61-2-555-1015", "country": "Australia", "website": "https://craftswholesale.example", "keyword": "singing bowls wholesale"},
]


def is_valid_country(country: str) -> bool:
    return bool(COUNTRY_REGEX.match(country.strip()))


def is_valid_url(url: str) -> bool:
    return bool(URL_REGEX.match(url.strip()))


def search_mock_leads(keyword: str, countries: list[str] | None, limit: int) -> list[dict]:
    lowered_keyword = keyword.lower().strip()
    filtered = []
    country_set = {c.lower() for c in countries} if countries else set()

    for lead in MOCK_LEADS:
        searchable = f"{lead.get('name','')} {lead.get('email','')} {lead.get('website','')} {lead.get('country','')} {lead.get('keyword','')}".lower()
        if lowered_keyword and lowered_keyword not in searchable:
            continue
        if country_set and lead["country"].lower() not in country_set:
            continue
        filtered.append(lead)
        if len(filtered) >= limit:
            break
    return filtered
