"""Meta Ad Library (public transparency tool): active ads, start dates, formats, CTAs."""
from __future__ import annotations

import json
import re
from datetime import date, datetime
from urllib.parse import parse_qs, quote_plus, unquote, urlparse

from agency_growth.integrations import browser
from agency_growth.models.ads import Ad, AdLibraryResult

LIB = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country={country}"
       "&q={q}&search_type=keyword_unordered&media_type=all")

CTAS = ["Shop now", "Shop Now", "Learn more", "Learn More", "Sign up", "Sign Up", "Send message", "Send WhatsApp message",
        "Book now", "Order now", "Download", "Get offer", "Apply now", "Contact us", "Watch more", "Subscribe",
        "Get quote", "Install now", "Buy now", "Call now", "Get directions", "See menu", "Send WhatsApp Message"]

# Collect card-like blocks: the smallest element whose text has one "Library ID".
CARD_JS = r"""
() => {
  const out = [];
  const all = Array.from(document.querySelectorAll('div'));
  const cands = all.filter(d => {
    const t = d.innerText || '';
    return (t.match(/Library ID/g) || []).length === 1 && t.length < 4000;
  });
  const cards = cands.filter(d => !cands.some(o => o !== d && d.contains(o)));
  const seen = new Set();
  for (const c of cards) {
    let el = c;
    for (let i = 0; i < 6 && el.parentElement; i++) {
      const t = el.parentElement.innerText || '';
      if ((t.match(/Library ID/g) || []).length > 1) break;
      el = el.parentElement;
    }
    if (seen.has(el)) continue; seen.add(el);
    out.push({
      text: el.innerText,
      has_video: !!el.querySelector('video'),
      img_count: el.querySelectorAll('img').length,
      links: Array.from(el.querySelectorAll('a[href]')).map(a => a.href).slice(0, 10),
    });
  }
  const m = (document.body.innerText || '').match(/~?\s?([\d,]+)\s+results?/i);
  return {cards: out, total: m ? m[1] : null};
}
"""

DATE_RX = re.compile(r"(\d{1,2}\s+[A-Z][a-z]{2,8}\s+\d{4}|[A-Z][a-z]{2,8}\s+\d{1,2},\s+\d{4})")


def library_url(query: str, country: str = "IN") -> str:
    return LIB.format(country=country.upper(), q=quote_plus(query))


def parse_date(s: str) -> date | None:
    s = s.strip().replace(",", "")
    for fmt in ("%d %b %Y", "%d %B %Y", "%b %d %Y", "%B %d %Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def _landing(links: list[str]) -> str | None:
    for h in links:
        u = urlparse(h)
        if u.netloc.endswith("l.facebook.com") and "u" in parse_qs(u.query):
            return unquote(parse_qs(u.query)["u"][0])
        if "facebook.com" not in u.netloc and "fbcdn" not in u.netloc and u.scheme.startswith("http"):
            return h
    return None


def parse_card(card: dict) -> Ad:
    text = card.get("text", "")
    ad = Ad()
    m = re.search(r"Library ID:\s*(\d+)", text)
    ad.id = m.group(1) if m else None
    ad.active = not text.lstrip().lower().startswith("inactive")
    m = re.search(r"Started running on\s+" + DATE_RX.pattern, text)
    if m:
        ad.start_date = parse_date(m.group(1))
    else:
        m = re.search(DATE_RX.pattern + r"\s*[-–]\s*" + DATE_RX.pattern, text)
        if m:
            ad.start_date, ad.end_date = parse_date(m.group(1)), parse_date(m.group(2))
            ad.active = False
    m = re.search(r"(\d+)\s+ads?\s+use\s+this\s+creative", text, re.I)
    ad.variants = int(m.group(1)) if m else None
    ad.cta = next((c for c in CTAS if c in text), None)
    if ad.cta:
        ad.cta = ad.cta[0].upper() + ad.cta[1:].lower()
    if card.get("has_video"):
        ad.format = "video"
    elif "multiple versions" in text.lower():
        ad.format = "dco"
    elif card.get("img_count", 0) >= 4:
        ad.format = "carousel"
    elif card.get("img_count", 0) >= 1:
        ad.format = "image"
    ad.landing_url = _landing(card.get("links", []))
    head, _, body = text.partition("Sponsored")
    head_lines = [ln.strip() for ln in head.splitlines() if ln.strip()]
    ad.page_name = head_lines[-1][:120] if head_lines else None
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    if lines:
        ad.primary_text = lines[0][:500]
    return ad


def _norm(s: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def from_cards(raw: dict, brand: str, query: str, country: str) -> AdLibraryResult:
    """Parse cards; keep only ads whose advertiser page matches the query (keyword search mixes in others)."""
    ads = [a for a in (parse_card(c) for c in raw.get("cards", [])) if a.id or a.start_date]
    total = raw.get("total")
    q = _norm(query)
    own = [a for a in ads if q and (q in _norm(a.page_name) or _norm(a.page_name) in q and _norm(a.page_name))]
    pages = sorted({a.page_name for a in own if a.page_name})
    res = AdLibraryResult(
        brand=brand, network="meta", query=query, country=country, url=library_url(query, country),
        collected_on=date.today(), source="python", page_name=", ".join(pages) or None,
        total_active=int(str(total).replace(",", "")) if total else None, ads=own)
    other = len(ads) - len(own)
    if other:
        res.error = (f"{other} of {len(ads)} ads on the keyword search belong to other advertisers and were dropped; "
                     "total_active is the keyword-search count, not the brand's own")
    return res


# ---------- structured data (preferred): the JSON the Ad Library page embeds / loads ----------

PAGE_VIEW = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country={country}"
             "&view_all_page_id={page_id}&search_type=page&media_type=all")
FORMAT_MAP = {"VIDEO": "video", "IMAGE": "image", "CAROUSEL": "carousel", "DCO": "dco", "DPA": "catalog",
              "MULTI_IMAGES": "carousel", "TEXT": "text"}


def extract_json_values(s: str, key: str) -> list:
    """Every JSON value that follows `"key":` in a text blob (HTML with embedded JSON or a GraphQL response)."""
    dec, out, i, needle = json.JSONDecoder(), [], 0, f'"{key}":'
    while True:
        i = s.find(needle, i)
        if i < 0:
            return out
        j = i + len(needle)
        while j < len(s) and s[j].isspace():
            j += 1
        try:
            val, end = dec.raw_decode(s, j)
            out.append(val)
            i = end
        except json.JSONDecodeError:
            i += len(needle)


def raw_ads(blobs: list[str]) -> tuple[list[dict], int | None]:
    """Unique ad records + the result count from the page HTML and its XHR responses."""
    ads, seen, count = [], set(), None
    for blob in blobs:
        for conn in extract_json_values(blob, "search_results_connection"):
            if not isinstance(conn, dict):
                continue
            if count is None and isinstance(conn.get("count"), int):
                count = conn["count"]
            for edge in conn.get("edges") or []:
                for ad in (edge.get("node") or {}).get("collated_results") or []:
                    aid = ad.get("ad_archive_id")
                    if aid and aid not in seen:
                        seen.add(aid)
                        ads.append(ad)
    return ads, count


def _day(ts):
    return date.fromtimestamp(ts) if isinstance(ts, (int, float)) and ts > 0 else None


def _templated(s: str | None) -> str | None:
    return None if not s or "{{" in s else s


def ad_from_raw(raw: dict) -> Ad:
    snap = raw.get("snapshot") or {}
    cards = snap.get("cards") or []
    body = (snap.get("body") or {}).get("text") if isinstance(snap.get("body"), dict) else snap.get("body")
    if not _templated(body) and cards:
        body = cards[0].get("body")
    bc = snap.get("branded_content")
    partner = None
    if isinstance(bc, dict):
        # branded_content names the sponsor; the creator is whichever side is not the advertiser page
        own = raw.get("page_name") or snap.get("page_name")
        other = bc.get("page_name")
        if other and other != own:
            partner = other
        else:
            text = " ".join(filter(None, [body, snap.get("byline"), snap.get("caption")]))
            handles = [h for h in re.findall(r"@([A-Za-z0-9_.]{3,30})", text)
                       if _norm(own) not in _norm(h) and _norm(h) not in _norm(own)]
            partner = "@" + handles[0] if handles else "creator (name not shown)"
    fmt = FORMAT_MAP.get(str(snap.get("display_format") or "").upper(), "unknown")
    if fmt == "unknown" and (snap.get("videos") or any(c.get("video_sd_url") for c in cards)):
        fmt = "video"
    return Ad(
        id=raw.get("ad_archive_id"), page_name=raw.get("page_name") or snap.get("page_name"),
        start_date=_day(raw.get("start_date")), end_date=None if raw.get("is_active") else _day(raw.get("end_date")),
        active=bool(raw.get("is_active", True)), format=fmt,
        platforms=[p.lower() for p in raw.get("publisher_platform") or []],
        cta=snap.get("cta_text") or (cards[0].get("cta_text") if cards else None),
        landing_url=snap.get("link_url") or (cards[0].get("link_url") if cards else None),
        primary_text=(_templated(body) or "")[:500] or None,
        headline=_templated(snap.get("title")) or (_templated(cards[0].get("title")) if cards else None),
        variants=raw.get("collation_count"), branded_content_partner=partner,
        ai_or_digital_media=raw.get("contains_digital_created_media"))


def _pages(ads: list[dict]) -> dict[str, dict]:
    pages: dict[str, dict] = {}
    for a in ads:
        snap = a.get("snapshot") or {}
        pid = a.get("page_id") or snap.get("page_id")
        if not pid:
            continue
        pg = pages.setdefault(pid, {"page_id": pid, "page_name": a.get("page_name") or snap.get("page_name"),
                                    "page_url": snap.get("page_profile_uri"), "likes": snap.get("page_like_count"),
                                    "categories": snap.get("page_categories") or [], "ads": 0})
        pg["ads"] += 1
    return pages


def pick_page(pages: dict[str, dict], query: str, page_url: str | None = None) -> dict | None:
    """The brand's own advertiser page: matching Facebook URL first, then name match, then most likes."""
    if page_url:
        want = _norm(re.sub(r"^https?://(www\.|m\.)?facebook\.com/", "", page_url))
        for pg in pages.values():
            if want and want == _norm(re.sub(r"^https?://(www\.|m\.)?facebook\.com/", "", pg["page_url"] or "")):
                return pg
    q = _norm(query)
    exact = [pg for pg in pages.values() if _norm(pg["page_name"]) == q]
    loose = [pg for pg in pages.values() if q and (q in _norm(pg["page_name"]) or _norm(pg["page_name"]) in q)]
    cands = exact or loose
    return max(cands, key=lambda pg: (pg["likes"] or 0, pg["ads"])) if cands else None


NO_RESULTS = re.compile(r"No ads match your search criteria|(?<![\d,.])~?0 results", re.I)


def fetch_meta_ads(query: str, brand: str | None = None, country: str = "IN", page_url: str | None = None,
                   page_id: str | None = None, max_ads: int = 80) -> AdLibraryResult:
    """1) keyword search -> find the brand's advertiser page; 2) brand-only page view -> its ads + count."""
    search_url = library_url(query, country)
    base = dict(brand=brand or query, query=query, country=country, collected_on=date.today(), source="python")
    try:
        pg = None
        if not page_id:
            cap = browser.capture_page(search_url, scrolls=1)
            ads, _ = raw_ads([cap["html"], *cap["responses"]])
            pg = pick_page(_pages(ads), query, page_url)
            if pg is None:
                if not ads and NO_RESULTS.search(cap.get("text") or ""):
                    # the library answered "no ads": a real zero, not a read failure
                    return AdLibraryResult(**base, url=search_url, total_active=0,
                                           error=f"no active ads found for '{query}' in {country.upper()} "
                                                 "(Ad Library: no results). Inactive ads are not shown in India.")
                if not ads:  # JSON not found: fall back to reading the visible cards
                    raw = browser.run_page(search_url, CARD_JS, scrolls=5)
                    res = from_cards(raw or {}, brand or query, query, country)
                    res.error = (res.error or "") + " (parsed from visible cards; structured data not found)"
                    return res
                return AdLibraryResult(**base, url=search_url, total_active=0,
                                       error=f"no advertiser page matching '{query}' among "
                                             f"{len(_pages(ads))} pages in the keyword results; "
                                             "pass --page-url or --page-id")
            page_id = pg["page_id"]
        url = PAGE_VIEW.format(country=country.upper(), page_id=page_id)
        scrolls = max(1, min(12, max_ads // 10))
        cap = browser.capture_page(url, scrolls=scrolls)
    except browser.Unavailable as e:
        return AdLibraryResult(**base, url=search_url, available=False, error=str(e))
    raws, count = raw_ads([cap["html"], *cap["responses"]])
    raws = [a for a in raws if (a.get("page_id") or (a.get("snapshot") or {}).get("page_id")) == page_id] or raws
    info = _pages(raws).get(page_id) or pg or {}
    head = cap["text"].split("results", 1)[0][-1500:]   # page header, before the ad cards
    handle = re.search(r"@([A-Za-z0-9_.]{2,30})", head)
    res = AdLibraryResult(
        **base, url=url, page_id=page_id, page_name=info.get("page_name"), page_url=info.get("page_url"),
        page_like_count=info.get("likes"), page_categories=info.get("categories") or [],
        instagram_handle=handle.group(1) if handle else None, total_active=count,
        ads=[ad_from_raw(a) for a in raws[:max_ads]])
    if not res.ads:
        res.error = "advertiser page found but no active ads were returned"
    return res
