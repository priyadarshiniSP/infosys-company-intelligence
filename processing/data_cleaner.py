"""Small deterministic cleaning helpers used before saving records."""
import re
import unicodedata

def clean_text(value):
    if value is None: return ""
    text=unicodedata.normalize("NFKC",str(value))
    return re.sub(r"\s+"," ",text).strip()

def deduplicate(rows, keys):
    seen=set(); output=[]
    for row in rows:
        key=tuple(clean_text(row.get(k,"")).casefold() for k in keys)
        if key not in seen: seen.add(key); output.append({k:clean_text(v) if isinstance(v,str) else v for k,v in row.items()})
    return output
