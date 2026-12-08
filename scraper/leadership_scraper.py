"""Extract names, designations and profile URLs from the official leadership directory."""
from __future__ import annotations
from datetime import datetime, timezone
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from scraper.http_client import fetch_page

LEADERSHIP_URL = "https://www.infosys.com/about/management-profiles.html"
EXECUTIVE_URL = "https://www.infosys.com/about/management-profiles/executive-committee.html"

def _parse(soup: BeautifulSoup, source_url: str) -> list[dict]:
    found=[]; seen=set(); now=datetime.now(timezone.utc).isoformat()
    # Official directory cards expose the person and role in accessible image alt text.
    for image in soup.select("img[alt]"):
        alt=" ".join(image.get("alt", "").split())
        if "," not in alt: continue
        name, designation = (part.strip() for part in alt.split(",", 1))
        if not name or not designation or len(name)>90 or len(designation)>220: continue
        role_terms=("director","chairman","chief","ceo","executive","evp","global head","president")
        if not any(term in designation.casefold() for term in role_terms): continue
        container=image
        profile_url=source_url
        for _ in range(5):
            container=container.parent
            if container is None: break
            links=container.find_all("a",href=True)
            bio=next((a for a in links if "bio" in " ".join(a.stripped_strings).lower()),None)
            if bio:
                profile_url=urljoin(source_url,bio["href"]); break
        key=(name.casefold(),designation.casefold())
        if key not in seen:
            seen.add(key); found.append({"name":name,"designation":designation,"profile_url":profile_url,"source_url":source_url,"collected_at":now})
    for heading in soup.select("h2, h3, h4"):
        name=" ".join(heading.stripped_strings)
        if not name or len(name)>90: continue
        if any(term in name.casefold() for term in ["board of directors","executive committee","chairman","vice chairman","director","chief executive","chief financial","chief human resources","chief delivery","global head"]): continue
        # The profile link is commonly attached to the heading or its nearby card.
        card=heading.find_parent(class_=lambda c: c and any(k in str(c).lower() for k in ["profile","person","leader","card"])) or heading.parent
        link=heading.find("a", href=True) or (card.find("a", href=True) if card else None)
        profile_url=urljoin(source_url, link["href"]) if link else source_url
        designation=""
        if card:
            for node in card.select("p, h5, span, div"):
                val=" ".join(node.stripped_strings)
                if val and val != name and len(val)<220 and not val.lower().startswith("read bio"):
                    designation=val; break
        if not designation:
            next_node=heading.find_next(["p","h5"])
            if next_node: designation=" ".join(next_node.stripped_strings)
        key=(name.lower(),designation.lower())
        if key in seen: continue
        seen.add(key)
        found.append({"name":name,"designation":designation or "Not specified on listing page","profile_url":profile_url,"source_url":source_url,"collected_at":now})
    return found

def collect_leadership() -> tuple[list[dict], list[dict]]:
    all_rows=[]; sources=[]
    for url in (LEADERSHIP_URL, EXECUTIVE_URL):
        page=fetch_page(url); soup=BeautifulSoup(page["html"],"lxml")
        rows=_parse(soup,url); all_rows.extend(rows)
        sources.append({"label":"Infosys management profiles" if url==LEADERSHIP_URL else "Infosys executive committee","url":url,"status_code":page["status_code"],"records":len(rows),"message":"Fetched and parsed official public page"})
    unique={}
    for row in all_rows:
        unique[(row["name"].casefold(),row["designation"].casefold())]=row
    return list(unique.values()), sources
