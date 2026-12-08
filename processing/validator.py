"""Validation checks for provenance and required structured fields."""
def validate_records(company: dict, leadership: list[dict], founders: list[dict] | None = None,
                     locations: list[dict] | None = None, relationships: list[dict] | None = None,
                     investors: list[dict] | None = None) -> list[dict]:
    checks=[]
    for field in ["company_name","description","source_url","collected_at"]:
        val=company.get(field)
        checks.append({"check":f"Company {field} present","passed":bool(val),"detail":"Present" if val else "Missing; field remains unavailable"})
    seen=set(); dupes=0
    for row in leadership:
        identity=(str(row.get("name","")).casefold(),str(row.get("designation","")).casefold())
        if identity in seen: dupes+=1
        seen.add(identity)
    checks.extend([
        {"check":"Leadership rows have names","passed":all(bool(x.get("name")) for x in leadership),"detail":f"{sum(bool(x.get('name')) for x in leadership)} of {len(leadership)} named"},
        {"check":"Leadership rows retain source URLs","passed":all(bool(x.get("source_url")) for x in leadership),"detail":f"{sum(bool(x.get('source_url')) for x in leadership)} of {len(leadership)} sourced"},
        {"check":"LinkedIn status is recorded","passed":all(bool(x.get("linkedin_url")) for x in leadership),"detail":f"{sum(bool(x.get('linkedin_url')) for x in leadership)} of {len(leadership)} have a URL or are marked not collected"},
        {"check":"Duplicate leadership rows","passed":dupes==0,"detail":f"{dupes} duplicates detected"},
    ])
    if founders is not None:
        checks.extend([
            {"check":"Founder rows have names","passed":all(bool(x.get("name")) for x in founders),"detail":f"{sum(bool(x.get('name')) for x in founders)} of {len(founders)} named"},
            {"check":"Founder rows retain source URLs","passed":all(bool(x.get("source_url")) for x in founders),"detail":f"{sum(bool(x.get('source_url')) for x in founders)} of {len(founders)} sourced"},
        ])
    if locations is not None:
        checks.extend([
            {"check":"Location sample rows have city and country","passed":all(bool(x.get("location")) and bool(x.get("country")) for x in locations),"detail":f"{sum(bool(x.get('location')) and bool(x.get('country')) for x in locations)} of {len(locations)} complete"},
            {"check":"Location rows retain source URLs","passed":all(bool(x.get("source_url")) for x in locations),"detail":f"{sum(bool(x.get('source_url')) for x in locations)} of {len(locations)} sourced"},
        ])
    if relationships is not None:
        checks.append({"check":"Company network rows retain source URLs","passed":all(bool(x.get("source_url")) for x in relationships),"detail":f"{sum(bool(x.get('source_url')) for x in relationships)} of {len(relationships)} sourced"})
    if investors is not None:
        valid_percent=all(0 <= float(x.get("holding_percent",-1)) <= 100 for x in investors)
        checks.extend([
            {"check":"Shareholder rows have names and sources","passed":all(bool(x.get("name")) and bool(x.get("source_url")) for x in investors),"detail":f"{sum(bool(x.get('name')) and bool(x.get('source_url')) for x in investors)} of {len(investors)} sourced"},
            {"check":"Shareholding percentages are valid","passed":valid_percent,"detail":"All values are within 0–100%" if valid_percent else "A percentage is missing or outside 0–100%"},
        ])
    return checks
