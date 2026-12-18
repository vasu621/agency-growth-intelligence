"""Crawl a brand website: home + a few product/collection/about pages -> WebsiteSnapshot."""
from __future__ import annotations

import re
from datetime import date
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from agency_growth.config import research_config
from agency_growth.integrations.http import Blocked, PoliteClient
from agency_growth.models.website import PageInfo, Product, WebsiteSnapshot
from agency_growth.paths import normalize_url
from agency_growth.research import shopify, stack, structured_data
from agency_growth.research.socials import find_socials

OFFER_RX = re.compile(
    r"(\d{1,2}\s?%\s?off|flat\s+\d+|free\s+(?:shipping|delivery)|buy\s+\d+\s+get|bogo|use\s+code|coupon|sale\b|"
    r"cod\s+available|cash\s+on\s+delivery|extra\s+\d+\s?%|upto\s+\d+|up\s+to\s+\d+\s?%|gift\s+with)", re.I)
PRIORITY_PATHS = ("/collections/all", "/collections", "/products/", "/shop", "/pages/about", "/about",
                  "/our-story", "/courses", "/programs", "/pricing", "/services", "/category")


def _text(el) -> str:
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()


def _page_info(soup: BeautifulSoup, url: str, status: int) -> PageInfo:
    desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", property="og:description")
    return PageInfo(url=url, title=_text(soup.title) if soup.title else None,
                    description=(desc.get("content") or "").strip()[:300] if desc else None,
                    h1=[_text(h)[:150] for h in soup.find_all("h1")][:3], status=status)


PRICE_NOISE = re.compile(r"regular price|sale price|unit price|get it for|add to cart", re.I)
MONEY_RX = re.compile(r"(?:₹|Rs\.?|INR)\s?([\d,]{2,9})(?:\.\d{1,2})?", re.I)
SKIP_EXT = (".pdf", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".zip", ".mp4", ".svg")


def _offers(soup: BeautifulSoup) -> list[str]:
    cands = []
    for el in soup.find_all(["div", "p", "span", "a", "h2", "h3", "strong", "marquee"]):
        t = _text(el)
        if not (4 <= len(t) <= 120) or not OFFER_RX.search(t) or PRICE_NOISE.search(t):
            continue
        if len(MONEY_RX.findall(t)) >= 2:  # product card with old/new price
            continue
        cands.append(t)
    kept: list[str] = []
    for t in sorted(set(cands), key=len):  # shortest first; drop longer texts that repeat a kept one
        if not any(k.lower() in t.lower() for k in kept):
            kept.append(t)
    return kept[:12]


def _text_prices(soup: BeautifulSoup) -> list[float]:
    vals = []
    for m in MONEY_RX.finditer(soup.get_text(" ", strip=True)):
        try:
            v = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        if 49 <= v <= 1_000_000:
            vals.append(v)
    return vals


def _internal_links(soup: BeautifulSoup, base: str) -> list[str]:
    host = urlparse(base).netloc
    links = []
    for a in soup.find_all("a", href=True):
        u = urljoin(base, a["href"].split("#")[0])
        path = urlparse(u).path.lower()
        if path.endswith(SKIP_EXT) or "/cdn/" in path:
            continue
        if urlparse(u).netloc == host and u.rstrip("/") != base.rstrip("/"):
            links.append(u)
    ranked = []
    for pref in PRIORITY_PATHS:
        for u in links:
            if pref in urlparse(u).path and u not in ranked:
                ranked.append(u)
                break
    return ranked


def crawl(url: str, client: PoliteClient | None = None, max_pages: int | None = None) -> WebsiteSnapshot:
    url = normalize_url(url)
    cfg = research_config().crawl
    max_pages = max_pages or cfg["max_pages_per_site"]
    own = client is None
    client = client or PoliteClient()
    snap = WebsiteSnapshot(url=url, collected_on=date.today(), source="python")
    try:
        try:
            r = client.get(url)
        except Blocked as e:
            snap.blocked, snap.error = True, str(e)
            return snap
        snap.final_url = str(r.url)
        base = f"{r.url.scheme}://{r.url.host}"
        soup = BeautifulSoup(r.text, "lxml")
        home = _page_info(soup, str(r.url), r.status_code)
        snap.pages.append(home)
        snap.title, snap.description = home.title, home.description
        snap.headlines = [_text(h)[:150] for h in soup.find_all(["h1", "h2"]) if _text(h)][:15]
        snap.offers = _offers(soup)
        snap.socials = find_socials(soup)
        snap.stack = stack.detect_stack(r.text)
        products = structured_data.products_from_jsonld(soup, str(r.url))
        rating = structured_data.rating_from_jsonld(soup)
        text_prices = _text_prices(soup)

        if snap.stack.platform == "shopify":
            sp = shopify.fetch_shopify_products(client, base)
            if sp:
                products = sp
                snap.notes.append(f"Shopify catalogue read from {base}/products.json ({len(sp)} products)")

        for link in _internal_links(soup, base)[: max_pages - 1]:
            try:
                pr = client.get(link)
            except Blocked:
                snap.notes.append(f"blocked: {link}")
                continue
            ps = BeautifulSoup(pr.text, "lxml")
            text_prices += _text_prices(ps)
            op, cur = structured_data.og_price(ps)
            if op and "/products/" in link:
                og_title = ps.find("meta", property="og:title")
                products.append(Product(title=(og_title.get("content") if og_title else link)[:200], price=op,
                                        currency=cur, url=link))
            snap.pages.append(_page_info(ps, link, pr.status_code))
            snap.stack = stack.merge(snap.stack, stack.detect_stack(pr.text))
            if snap.stack.platform != "shopify" or not products:
                products += structured_data.products_from_jsonld(ps, link)
            if rating == (None, None):
                rating = structured_data.rating_from_jsonld(ps)
            for o in _offers(ps):
                if o not in snap.offers and len(snap.offers) < 15:
                    snap.offers.append(o)
            s2 = find_socials(ps)
            for k, v in s2.model_dump().items():
                if v and not getattr(snap.socials, k):
                    setattr(snap.socials, k, v)

        # dedupe products by title
        seen, uniq = set(), []
        for p in products:
            if p.title.lower() not in seen:
                seen.add(p.title.lower())
                uniq.append(p)
        snap.products = uniq[:60]
        snap.price_stats = shopify.price_stats(uniq, "INR" if ".in" in base or "INR" in r.text[:200000] else None)
        snap.categories = shopify.top_categories(uniq)
        snap.rating, snap.review_count = rating
        if not uniq and text_prices:
            stats = shopify.price_stats([Product(title=str(i), price=v) for i, v in enumerate(text_prices)], "INR")
            stats.discounted_share = None
            snap.price_stats = stats
            snap.notes.append(f"no product feed or structured data; price band estimated from {len(text_prices)} "
                              "₹ amounts in page text (approximate, includes old/compare prices)")
        elif not uniq:
            snap.notes.append("no products/prices found (services, courses or JS-rendered site?)")
        return snap
    finally:
        if own:
            client.close()
