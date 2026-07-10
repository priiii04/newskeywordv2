import re
from urllib.parse import urlsplit, urlunsplit
from rapidfuzz.fuzz import ratio

def normalize_url(url):
    try:
        p = urlsplit(url or "")
        return urlunsplit((p.scheme, p.netloc.lower().replace("www.", ""), p.path.rstrip("/"), "", ""))
    except Exception:
        return url or ""

def normalize_title(title):
    return re.sub(r"[^a-z0-9 ]", "", (title or "").lower()).strip()

def deduplicate(rows, threshold=92):
    kept, urls, titles = [], set(), []
    for row in rows:
        url = normalize_url(row.get("link"))
        title = normalize_title(row.get("title"))
        if url and url in urls:
            continue
        if title and any(ratio(title, old) >= threshold for old in titles[-500:]):
            continue
        kept.append(row)
        if url: urls.add(url)
        if title: titles.append(title)
    return kept
