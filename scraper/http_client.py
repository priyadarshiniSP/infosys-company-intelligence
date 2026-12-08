"""Polite HTTP client that checks robots.txt before fetching a page."""
from __future__ import annotations
from urllib.robotparser import RobotFileParser
from urllib.parse import urlparse
import requests

USER_AGENT="InfosysCompanyIntelligenceAssessment/1.0 (educational research; contact: local project owner)"
TIMEOUT=20
_robots: dict[str, RobotFileParser] = {}

def allowed_by_robots(url: str) -> bool:
    parsed=urlparse(url); base=f"{parsed.scheme}://{parsed.netloc}"
    if base not in _robots:
        parser=RobotFileParser(); parser.set_url(base+"/robots.txt")
        try:
            response=requests.get(base+"/robots.txt",headers={"User-Agent":USER_AGENT},timeout=TIMEOUT)
            response.raise_for_status()
            parser.parse(response.text.splitlines())
        except Exception as exc: raise RuntimeError(f"Could not read robots.txt for {base}: {exc}") from exc
        _robots[base]=parser
    return _robots[base].can_fetch(USER_AGENT,url)

def fetch_page(url: str) -> dict:
    if not allowed_by_robots(url): raise PermissionError(f"robots.txt does not allow collection of {url}")
    response=requests.get(url,headers={"User-Agent":USER_AGENT,"Accept":"text/html"},timeout=TIMEOUT)
    response.raise_for_status()
    if "text/html" not in response.headers.get("Content-Type","").lower():
        raise ValueError(f"Expected HTML at {url}, received {response.headers.get('Content-Type','unknown content type')}")
    return {"url":url,"html":response.text,"status_code":response.status_code}
