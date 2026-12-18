"""JSON-LD / OpenGraph product, price and rating extraction."""
from __future__ import annotations

import json

from bs4 import BeautifulSoup

from agency_growth.models.website import Product


def _iter_jsonld(soup: BeautifulSoup):
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or tag.get_text() or "")
        except (json.JSONDecodeError, TypeError):
            continue
        stack = [data]
        while stack:
            d = stack.pop()
            if isinstance(d, list):
                stack.extend(d)
            elif isinstance(d, dict):
                if "@graph" in d:
                    stack.extend(d["@graph"] if isinstance(d["@graph"], list) else [d["@graph"]])
                yield d
                for k in ("itemListElement", "item", "hasVariant"):
                    if k in d:
                        stack.extend(d[k] if isinstance(d[k], list) else [d[k]])


def _num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None


def products_from_jsonld(soup: BeautifulSoup, page_url: str) -> list[Product]:
    out = []
    for d in _iter_jsonld(soup):
        t = d.get("@type")
        types = t if isinstance(t, list) else [t]
        if "Product" not in types:
            continue
        offers = d.get("offers") or {}
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        price = _num(offers.get("price") or offers.get("lowPrice"))
        out.append(Product(title=str(d.get("name", "")).strip()[:200] or "product", price=price,
                           currency=offers.get("priceCurrency"), url=d.get("url") or page_url,
                           category=d.get("category") if isinstance(d.get("category"), str) else None))
    return out


def rating_from_jsonld(soup: BeautifulSoup) -> tuple[float | None, int | None]:
    for d in _iter_jsonld(soup):
        ar = d.get("aggregateRating")
        if isinstance(ar, dict):
            rv, rc = _num(ar.get("ratingValue")), _num(ar.get("reviewCount") or ar.get("ratingCount"))
            if rv:
                return rv, int(rc) if rc else None
    return None, None


def og_price(soup: BeautifulSoup) -> tuple[float | None, str | None]:
    p = soup.find("meta", property="product:price:amount") or soup.find("meta", property="og:price:amount")
    c = soup.find("meta", property="product:price:currency") or soup.find("meta", property="og:price:currency")
    return (_num(p["content"]) if p and p.get("content") else None), (c.get("content") if c else None)
