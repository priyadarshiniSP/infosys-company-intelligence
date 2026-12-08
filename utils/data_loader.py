"""Load local datasets and run the collection-to-storage pipeline."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from processing.data_cleaner import deduplicate
from processing.validator import validate_records
from scraper.company_scraper import collect_company
from scraper.leadership_scraper import collect_leadership
from utils.helpers import project_root, utc_now, write_json

def _processed_dir() -> Path: return project_root()/"data"/"processed"

def load_json(name: str, default):
    path=_processed_dir()/name
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError,json.JSONDecodeError): return default

def load_table(name: str) -> pd.DataFrame:
    path=_processed_dir()/name
    try: return pd.read_csv(path,keep_default_na=False)
    except (FileNotFoundError,pd.errors.EmptyDataError): return pd.DataFrame()

def _save_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows,columns=columns).to_csv(path,index=False,encoding="utf-8-sig")

def refresh_pipeline() -> dict:
    root=project_root(); raw_dir=root/"data"/"raw"; out=_processed_dir()
    raw_dir.mkdir(parents=True,exist_ok=True); out.mkdir(parents=True,exist_ok=True)
    previous_status=load_json("pipeline_status.json",{})
    errors=[]; sources=[]; company={}; leadership=[]; raw=[]
    try:
        company, company_records, company_sources=collect_company(); raw.extend(company_records); sources.extend(company_sources)
    except Exception as exc:
        errors.append(f"Company overview: {type(exc).__name__}: {exc}")
        sources.append({"label":"Infosys About Us","url":"https://www.infosys.com/about/","status_code":"Unavailable","records":0,"message":str(exc)})
        sources.append({"label":"Infosys Shareholder FAQs","url":"https://www.infosys.com/investors/shareholder-services/faqs.html","status_code":"Not attempted","records":0,"message":"Not attempted because the About page request failed first."})
    try:
        leadership, leadership_sources=collect_leadership(); sources.extend(leadership_sources)
        raw.extend({"record_type":"leadership","field":"person","value":r["name"],"designation":r["designation"],"source_url":r["source_url"],"collected_at":r["collected_at"]} for r in leadership)
    except Exception as exc:
        errors.append(f"Leadership: {type(exc).__name__}: {exc}")
        sources.append({"label":"Infosys management profiles","url":"https://www.infosys.com/about/management-profiles.html","status_code":"Unavailable","records":0,"message":str(exc)})
        sources.append({"label":"Infosys executive committee","url":"https://www.infosys.com/about/management-profiles/executive-committee.html","status_code":"Not attempted","records":0,"message":"Not attempted because the management profile request failed first."})
    if not company: company=load_json("company.json",{})
    if not leadership:
        previous=load_table("leadership.csv")
        leadership=previous.to_dict(orient="records") if not previous.empty else []
    leadership=deduplicate(leadership,["name","designation"])
    checks=validate_records(company,leadership)
    if company: write_json(out/"company.json",company)
    # Keep the last usable dataset when a remote source is blocked or unavailable.
    if leadership or not (out/"leadership.csv").exists():
        _save_csv(out/"leadership.csv",leadership,["name","designation","profile_url","source_url","collected_at"])
        (out/"leadership.json").write_text(json.dumps(leadership,ensure_ascii=False,indent=2),encoding="utf-8")
    if not (out/"locations.csv").exists(): _save_csv(out/"locations.csv",[],["location","country","source_url","collected_at"])
    if not (out/"relationships.csv").exists(): _save_csv(out/"relationships.csv",[],["organization","relationship_type","description","source_url","collected_at"])
    if raw:
        _save_csv(out/"raw_records.csv",raw,["record_type","field","value","designation","source_url","collected_at"])
        (raw_dir/"raw_records.json").write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding="utf-8")
    successes=sum(1 for s in sources if s.get("status_code")==200)
    current_urls={s.get("url") for s in sources}
    if errors:
        sources.extend({**s,"status_code":"Retained snapshot","message":"Previously reviewed official reference retained; automated refresh could not access this URL."} for s in previous_status.get("sources",[]) if s.get("url") not in current_urls)
    attempted=sum(1 for s in sources if s.get("status_code") not in {"Not attempted","Retained snapshot"})
    status={"completed_at":utc_now(),"sources_attempted":attempted,"sources_succeeded":successes,"records_collected":len(raw),"sources":sources,"errors":errors,"ai_mode":company.get("processing_mode","Rule-based source extraction; optional API module available"),"validation_summary":f"{sum(1 for c in checks if c['passed'])}/{len(checks)} checks passed","validation":checks}
    write_json(out/"pipeline_status.json",status)
    if not sources and errors: raise RuntimeError("All sources failed. See data/processed/pipeline_status.json: "+"; ".join(errors))
    return status
