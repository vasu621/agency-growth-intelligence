"""Quick check of every competitor URL right after S2: does it open, is it the real brand site, not a parked domain?

Catches a wrong domain (e.g. a .com that is a parked page while the brand lives on .in) before the scan and six
analysts spend time on it. One GET per site, sites in parallel.
"""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import httpx

from agency_growth.integrations.http import BLOCK_MARKERS, PoliteClient

PARKED = ("domain is for sale", "buy this domain", "this domain may be for sale", "domain for sale", "parked free",
          "hugedomains", "sedo.com", "sedoparking", "dan.com", "afternic", "godaddy.com/domainsearch", "parkingcrew",
          "bodis.com", "domain has expired", "this domain name has been registered", "coming soon",
          "website is under construction", "account suspended", "index of /")


def _host(url: str) -> str:
    h = urlparse(url if "//" in url else "https://" + url).netloc.lower()
    return h[4:] if h.startswith("www.") else h


def _visible_text(html: str) -> str:
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", html)).strip()


def check_site(url: str, name: str = "", client: httpx.Client | None = None) -> dict:
    """{"url", "ok", "problem", "final_url", "title"}; ok=False means look at this brand's URL again."""
    out = {"url": url, "ok": True, "problem": None, "final_url": None, "title": None}
    if not url:
        return out | {"ok": False, "problem": "no URL"}
    pc = PoliteClient(timeout=20, rate=0, client=client)
    try:
        r = pc.client.get(url if "//" in url else "https://" + url)
    except httpx.HTTPError as e:           # DNS error, timeout, TLS: the URL is probably wrong
        return out | {"ok": False, "problem": f"does not open: {type(e).__name__} {str(e)[:100]}"}
    finally:
        if client is None:
            pc.close()
    head = r.text[:4000].lower()
    if r.status_code in (401, 403, 429, 503) and any(m.lower() in head for m in BLOCK_MARKERS):
        return out | {"final_url": str(r.url), "problem": "bot protection page; fine, analysts use Firecrawl"}
    out["final_url"] = str(r.url)
    html = r.text if "html" in r.headers.get("content-type", "") else ""
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    out["title"] = re.sub(r"\s+", " ", m.group(1)).strip()[:120] if m else None
    text = _visible_text(html).lower()
    if r.status_code >= 400:
        return out | {"ok": False, "problem": f"HTTP {r.status_code}, page title '{out['title']}': open it to confirm the "
                                             "brand's real site (a parked or wrong domain often looks like this)"}
    hit = next((p for p in PARKED if p in text[:5000] or p in (out["title"] or "").lower()), None)
    if hit and len(text) < 3000:
        return out | {"ok": False, "problem": f"looks like a parked or empty domain ('{hit}')"}
    if len(text) < 200 and "<script" not in html.lower():
        return out | {"ok": False, "problem": f"almost no content ({len(text)} characters)"}
    if _host(url) != _host(str(r.url)) and _host(url).split(".")[0] not in _host(str(r.url)):
        out["problem"] = f"redirects to another site: {_host(str(r.url))} (check it is the same brand)"
        out["ok"] = False
    words = [w for w in re.findall(r"[a-z]{4,}", name.lower()) if w not in ("india", "private", "limited", "technologies")]
    if out["ok"] and words and not any(w in text[:20000] or w in str(r.url).lower() for w in words):
        out["problem"] = f"the brand name '{name}' does not appear on the home page (check the domain)"
        out["ok"] = False
    return out


def check_sites(brands: list[tuple[str, str, str]], workers: int = 6) -> dict:
    """brands = [(slug, name, url)] -> {"ok": bool, "sites": {slug: result}, "to_fix": [slug]}."""
    with ThreadPoolExecutor(max_workers=workers) as ex:
        res = dict(zip([b[0] for b in brands], ex.map(lambda b: check_site(b[2], b[1]), brands), strict=True))
    bad = [s for s, r in res.items() if not r["ok"]]
    return {"ok": not bad, "sites": res, "to_fix": bad}
