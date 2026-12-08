"""Path and serialization helpers."""
from pathlib import Path
import json
from datetime import datetime, timezone

def project_root() -> Path:
    return Path(__file__).resolve().parents[1]

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
