import json
import os
import re

import requests

from utils.extensions import cache

# Cache file (put next to the DIB cache in data/)
CACHE_FILE = os.path.join(
    os.path.dirname(__file__), "..", "data", "wikidata_desc_cache.json"
)

USER_AGENT = (
    "VRTI-Explorer/1.0 (https://kg.virtualtreasury.ie; research project) "
    "python-requests"
)

@cache.memoize(timeout=31536000)
def _load_cache() -> dict:
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save_cache(data: dict) -> None:
    tmp = CACHE_FILE + ".tmp"
    try:
        os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, CACHE_FILE)
    except OSError as exc:
        print(f"[wikidata] Error saving cache: {exc}")


def _extract_qid(wikidata_url: str) -> str | None:
    m = re.search(r"(Q\d+)", wikidata_url)
    return m.group(1) if m else None


def _fetch_wikidata_info(qid: str) -> dict:
    """Return {description, wikipedia_title} from the Wikidata API."""
    url = "https://www.wikidata.org/w/api.php"
    params = {
        "action": "wbgetentities",
        "ids": qid,
        "props": "descriptions|sitelinks",
        "languages": "en",
        "sitefilter": "enwiki",
        "format": "json",
    }
    resp = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=15)
    resp.raise_for_status()
    entity = resp.json().get("entities", {}).get(qid, {})

    description = (
        entity.get("descriptions", {}).get("en", {}).get("value", "")
    )
    wiki_title = (
        entity.get("sitelinks", {}).get("enwiki", {}).get("title", "")
    )
    return {"description": description, "wikipedia_title": wiki_title}


def _fetch_wikipedia_extract(title: str) -> str:
    """Return the first paragraph from Wikipedia's REST summary endpoint."""
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(title)}"
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
    if resp.status_code != 200:
        return ""
    data = resp.json()
    return data.get("extract", "")

def get_wikidata_description(wikidata_url: str) -> dict:
    if not wikidata_url:
        return {"short_desc": "", "extract": ""}

    file_cache = _load_cache()
    if wikidata_url in file_cache:
        return file_cache[wikidata_url]

    qid = _extract_qid(wikidata_url)
    if not qid:
        return {"short_desc": "", "extract": ""}

    result = {"short_desc": "", "extract": ""}

    try:
        info = _fetch_wikidata_info(qid)
        result["short_desc"] = info.get("description", "")

        wiki_title = info.get("wikipedia_title", "")
        if wiki_title:
            result["extract"] = _fetch_wikipedia_extract(wiki_title)
    except Exception as exc:
        print(f"[wikidata] Error fetching {wikidata_url}: {exc}")

    file_cache[wikidata_url] = result
    _save_cache(file_cache)

    return result
