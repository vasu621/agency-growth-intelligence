"""Shopify public catalogue: /products.json (count, prices, categories, discounts)."""
from __future__ import annotations

from collections import Counter
from statistics import median
from urllib.parse import urljoin

from agency_growth.integrations.http import Blocked, PoliteClient
from agency_growth.models.website import PriceStats, Product


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def parse_products_json(data: dict, base_url: str) -> list[Product]:
    out = []
    for p in data.get("products", []):
        variants = p.get("variants") or [{}]
        prices = [x for x in (_f(v.get("price")) for v in variants) if x is not None]
        compare = [x for x in (_f(v.get("compare_at_price")) for v in variants) if x]
        out.append(Product(
            title=(p.get("title") or "").strip()[:200] or "product",
            price=min(prices) if prices else None,
            compare_at_price=max(compare) if compare else None,
            url=urljoin(base_url, f"/products/{p.get('handle', '')}"),
            category=(p.get("product_type") or None)))
    return out


def fetch_shopify_products(client: PoliteClient, base_url: str, max_pages: int = 2) -> list[Product]:
    products: list[Product] = []
    for page in range(1, max_pages + 1):
        url = urljoin(base_url, f"/products.json?limit=250&page={page}")
        try:
            r = client.get(url)
        except Blocked:
            break
        if r.status_code != 200 or "json" not in r.headers.get("content-type", ""):
            break
        batch = parse_products_json(r.json(), base_url)
        products += batch
        if len(batch) < 250:
            break
    return products


def price_stats(products: list[Product], currency: str | None = None) -> PriceStats:
    prices = sorted(p.price for p in products if p.price)
    if not prices:
        return PriceStats(count=len(products), currency=currency)
    disc = [p for p in products if p.price and p.compare_at_price and p.compare_at_price > p.price]
    return PriceStats(count=len(products), min=prices[0], median=round(median(prices), 2), max=prices[-1],
                      currency=currency or next((p.currency for p in products if p.currency), None),
                      discounted_share=round(len(disc) / len(products), 3) if products else None)


def top_categories(products: list[Product], k: int = 12) -> list[str]:
    c = Counter(p.category for p in products if p.category)
    return [f"{name} ({n})" for name, n in c.most_common(k)]
