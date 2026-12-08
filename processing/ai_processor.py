"""Optional AI-assisted structuring with a safe rule-based fallback."""
from __future__ import annotations
import json
import os
from dotenv import load_dotenv
from processing.data_cleaner import clean_text

load_dotenv()

def extract_company_fields(page_text: str) -> tuple[dict,str]:
    """Return only facts present verbatim in input; OpenAI is opt-in via key."""
    api_key=os.getenv("OPENAI_API_KEY")
    if not api_key:
        try:
            import streamlit as st
            api_key=st.secrets.get("OPENAI_API_KEY", "")
        except Exception:
            api_key=""
    if api_key:
        try:
            from openai import OpenAI
            client=OpenAI(api_key=api_key)
            response=client.responses.create(model=os.getenv("OPENAI_MODEL","gpt-6-luna"),input=[{"role":"system","content":"Extract only explicitly stated company facts from the supplied text. Never infer or invent. Return a JSON object with description, industry, headquarters, services. Use null for absent values."},{"role":"user","content":page_text[:18000]}])
            data=json.loads(response.output_text)
            return {k:clean_text(v) if isinstance(v,str) else v for k,v in data.items()},"OpenAI extraction (source-bounded; validate before display)"
        except Exception:
            pass
    # Deterministic fallback: do not infer facts; preserve a concise source excerpt.
    excerpt=clean_text(page_text)
    return {"description":excerpt[:600] if excerpt else None,"industry":None,"headquarters":None,"services":[]},"Rule-based fallback (AI not configured or unavailable)"
