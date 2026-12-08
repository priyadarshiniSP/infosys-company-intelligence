"""Fetch and parse the public Infosys company overview page."""
from __future__ import annotations
from datetime import datetime, timezone
import os
import re
from bs4 import BeautifulSoup
from scraper.http_client import fetch_page
from processing.ai_processor import extract_company_fields

ABOUT_URL = "https://www.infosys.com/about/"
OFFICE_URL = "https://www.infosys.com/investors/shareholder-services/faqs.html"

def collect_company() -> tuple[dict, list[dict], list[dict]]:
    page = fetch_page(ABOUT_URL)
    soup = BeautifulSoup(page["html"], "lxml")
    text = " ".join(soup.stripped_strings)
    desc = ""
    for p in soup.select("main p, #main p, article p"):
        candidate = " ".join(p.stripped_strings)
        if "global leader" in candidate.lower() and "consulting" in candidate.lower():
            desc = candidate
            break
    if not desc:
        desc = "Not available in collected source"
    services = []
    for term in ["digital services", "consulting", "cloud", "artificial intelligence", "engineering", "cybersecurity", "data and analytics"]:
        if term in text.lower(): services.append(term.title())
    office_page = None
    office_error = ""
    try:
        office_page = fetch_page(OFFICE_URL)
        office_text = " ".join(BeautifulSoup(office_page["html"], "lxml").stripped_strings)
        office_match = re.search(r"Infosys Limited\s+Electronics City\s+Hosur Road\s+Bengaluru\s+(\d{3}\s?\d{3}),?\s*India", office_text, flags=re.I)
    except Exception as exc:
        office_text = ""
        office_match = None
        office_error = f"{type(exc).__name__}: {exc}"
    headquarters = ("Electronics City, Hosur Road, Bengaluru, Karnataka " + office_match.group(1) + ", India") if office_match else "Not available in collected source"
    founded_match = re.search(r"Established in\s+(\d{4})", text, flags=re.I)
    ai_fields, processing_mode = extract_company_fields(text) if os.getenv("OPENAI_API_KEY") else ({}, "Rule-based extraction (default)")
    # Accept optional AI values only when the exact non-empty value is present in source text.
    ai_description = ai_fields.get("description")
    if isinstance(ai_description, str) and ai_description.strip() and ai_description.strip().casefold() in text.casefold():
        desc = ai_description.strip()
    facts = {
        "company_name": "Infosys Limited",
        "description": desc,
        "headquarters": headquarters,
        "headquarters_source_url": OFFICE_URL,
        "industry": "Global consulting and IT services" if "global consulting and it services" in text.lower() else "Not available in collected source",
        "website": "www.infosys.com",
        "website_url": "https://www.infosys.com/",
        "founded": founded_match.group(1) if founded_match else "Not available in collected source",
        "services": services,
        "source_url": ABOUT_URL,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "http_status": page["status_code"],
        "processing_mode": processing_mode,
    }
    records = []
    if desc != "Not available in collected source":
        records.append({"record_type":"company_profile", "field":"description", "value":desc, "source_url":ABOUT_URL, "collected_at":facts["collected_at"]})
    if office_match:
        records.append({"record_type":"company_profile", "field":"headquarters", "value":headquarters, "source_url":OFFICE_URL, "collected_at":facts["collected_at"]})
    source_rows = [
        {"label":"Infosys About Us","url":ABOUT_URL,"status_code":page["status_code"],"records":1 if desc != "Not available in collected source" else 0,"message":"Fetched and parsed official public page"},
        {"label":"Infosys Shareholder FAQs","url":OFFICE_URL,"status_code":office_page["status_code"] if office_page else "Unavailable","records":1 if office_match else 0,"message":"Parsed registered office address" if office_match else (office_error or "Registered office address pattern not found")},
    ]
    return facts, records, source_rows
