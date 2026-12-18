"""On-page SEO health of a website: robots/sitemaps, key pages, blog freshness, Google PageSpeed (mobile).

Public pages only, polite client (robots.txt, 1 request/second). Google rankings are not fetched here: the
search-analyst checks them with WebSearch (see references/search-and-seo.md).
"""
from __future__ import annotations

import html
import re
from datetime import date
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from agency_growth.integrations.http import Blocked, PoliteClient
from agency_growth.models.brand import SeoPage, SeoReport
from agency_growth.research.structured_data import _iter_jsonld
from agency_growth.research.website import _internal_links

PSI = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
TYPE_RULES = [("product", ("/products/", "/product/", "/p/", "-p-")), ("collection", ("/collections/", "/category/", "/c/")),
              ("blog", ("/blogs/", "/blog/", "/journal/", "/articles/", "/stories/")), ("page", ("/pages/", "/page/"))]


def url_type(u: str) -> str:
    path = urlparse(u).path.lower()
    for name, keys in TYPE_RULES:
        if any(k in path for k in keys):
            return name
    return "other"


def _locs(xml: str) -> list[tuple[str, str | None]]:
    """(loc, lastmod) pairs from a sitemap or sitemap index."""
    out = []
    for block in re.findall(r"<(?:url|sitemap)>(.*?)</(?:url|sitemap)>", xml, re.S | re.I):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block, re.S | re.I)
        mod = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", block, re.S | re.I)
        if loc:
            out.append((html.unescape(loc.group(1).strip()), mod.group(1).strip()[:10] if mod else None))
    return out


WP_POST_TYPES = {"post": "blog", "page": "page", "product": "product"}
SAMPLE_POST = re.compile(r"/(hello-world|sample-page|news/welcome)/?$")


def child_type(sitemap_url: str) -> str:
    name = urlparse(sitemap_url).path.lower().rsplit("/", 1)[-1]
    wp = re.match(r"wp-sitemap-posts-(.+?)(?:-\d+)?\.xml$", name)        # WordPress core: wp-sitemap-posts-<type>-1
    if wp:
        return WP_POST_TYPES.get(wp.group(1), "other")
    if name.startswith(("wp-sitemap-taxonomies", "wp-sitemap-users")):
        return "collection" if "product_cat" in name else "other"
    # Shopify (sitemap_products_1, sitemap_articles_1), Yoast (post-sitemap, page-sitemap, product_cat-sitemap), ...
    for key, typ in (("product_cat", "collection"), ("collection", "collection"), ("product", "product"),
                     ("article", "blog"), ("blog", "blog"), ("page", "page"), ("post", "blog")):
        if key in name:
            return typ
    return "other"


def _read_urlset(client: PoliteClient, sm: str) -> list[tuple[str, str | None]] | None:
    try:
        r = client.get(sm)
    except (Blocked, ValueError, httpx.HTTPError):    # bad URL or network error: skip this sitemap only
        return None
    if r.status_code >= 400:
        return None
    locs = [(urljoin(str(r.url), loc), mod) for loc, mod in _locs(r.text)]   # some sites list relative paths
    return locs if "<urlset" in r.text[:3000].lower() else [("__index__", None)] + locs


def read_sitemaps(client: PoliteClient, base: str, robots_text: str | None, rep: SeoReport,
                  per_type: int = 2, page_samples: list[str] | None = None) -> None:
    """Count sitemap URLs by type. Sitemap indexes are sampled per child type (products / collections / blog /
    pages / other, `per_type` files each) and extrapolated when a type has more files than were read."""
    starts = list(dict.fromkeys(re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_text or "")))
    starts = starts or [urljoin(base, "/sitemap.xml")]
    counts: dict[str, float] = {}
    blog_dates: list[str] = []
    estimated = False
    for sm in starts[:3]:
        entries = _read_urlset(client, sm)
        if not entries:
            continue
        if entries[0][0] != "__index__":                 # a plain urlset
            for loc, mod in entries:
                t = url_type(loc)
                counts[t] = counts.get(t, 0) + 1
                if page_samples is not None and t in ("page", "other") and len(page_samples) < 20:
                    page_samples.append(loc)
                if t == "blog" and mod:
                    blog_dates.append(mod)
            continue
        groups: dict[str, list[str]] = {}       # one series per file-name pattern: sitemap_articles_1..4, ...
        for loc, _ in entries[1:]:
            stem = re.sub(r"[_-]?\d+$", "", urlparse(loc).path.rsplit("/", 1)[-1].split(".")[0].lower())
            groups.setdefault(stem, []).append(loc)
        for stem, files in groups.items():
            typ = child_type(stem + ".xml")
            # Read the first file (a full page, e.g. 1,000 URLs) and the last one (partly full, newest articles).
            # Middle files are assumed full like the first: total ~ first x (n - 1) + last.
            pick = files if len(files) <= per_type else [files[0], files[-1]]
            sizes = []
            for child in pick:
                sub = _read_urlset(client, child)
                if not sub or sub[0][0] == "__index__":
                    sizes.append(None)
                    continue
                if page_samples is not None and typ == "page":
                    page_samples.extend(loc for loc, _ in sub[:20])
                if typ == "blog":
                    samples = [loc for loc, _ in sub if SAMPLE_POST.search(urlparse(loc).path)]
                    if samples:
                        rep.issues.append("only blog post is a template sample (" + samples[0] + ")" if
                                          len(samples) == len(sub) else f"template sample post still live: {samples[0]}")
                        sub = [x for x in sub if x[0] not in samples]
                    blog_dates += [m for _, m in sub if m]
                sizes.append(len(sub))
            got = [x for x in sizes if x is not None]
            if not got:
                continue
            if len(pick) == len(files):
                est = sum(got) / len(got) * len(files)
                estimated |= len(got) < len(files)
            else:
                first, last = sizes
                est = (first or last) * (len(files) - 1) + (last if last is not None else first)
                estimated = True
            counts[typ] = counts.get(typ, 0) + est
    total = round(sum(counts.values()))
    if total:
        rep.sitemap_urls = total
        rep.sitemap_by_type = {k: round(v) for k, v in counts.items()}
        rep.blog_posts = round(counts.get("blog", 0))
        rep.blog_latest = max(blog_dates) if blog_dates else None
    if estimated:
        rep.notes.append("large sitemap: counts per type are estimated from a sample of its files")



def audit_page(url: str, status: int, html: str) -> SeoPage:
    soup = BeautifulSoup(html, "lxml")
    title = soup.title.get_text(" ", strip=True) if soup.title else None
    desc_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    desc = (desc_tag.get("content") or "").strip() if desc_tag else None
    canon = soup.find("link", rel=lambda v: v and "canonical" in v)
    robots = soup.find("meta", attrs={"name": re.compile("^robots$", re.I)})
    types = sorted({str(t) for d in _iter_jsonld(soup) for t in
                    (d.get("@type") if isinstance(d.get("@type"), list) else [d.get("@type")]) if t})
    imgs = soup.find_all("img")
    p = SeoPage(url=url, status=status, title=title, title_length=len(title) if title else None,
                description=desc or None, description_length=len(desc) if desc else None,
                h1=[h.get_text(" ", strip=True)[:120] for h in soup.find_all("h1")][:5],
                canonical=canon.get("href") if canon else None,
                noindex=bool(robots and "noindex" in (robots.get("content") or "").lower()),
                lang=(soup.html.get("lang") if soup.html else None), schema_types=types, images=len(imgs),
                images_missing_alt=sum(1 for i in imgs if not (i.get("alt") or "").strip()),
                words=len(soup.get_text(" ", strip=True).split()))
    if not title:
        p.issues.append("no title")
    elif not 30 <= len(title) <= 65:
        p.issues.append(f"title length {len(title)} (aim 30–60)")
    if not desc:
        p.issues.append("no meta description")
    elif not 70 <= len(desc) <= 165:
        p.issues.append(f"description length {len(desc)} (aim 70–160)")
    if len(p.h1) != 1:
        p.issues.append(f"{len(p.h1)} H1 headings (aim 1)")
    if not p.canonical:
        p.issues.append("no canonical link")
    if p.noindex:
        p.issues.append("noindex: page is hidden from Google")
    if p.images and p.images_missing_alt / p.images > 0.3:
        p.issues.append(f"{p.images_missing_alt}/{p.images} images without alt text")
    if url_type(url) == "product" and "Product" not in types:
        p.issues.append("product page without Product schema")
    return p


def onpage_score(pages: list[SeoPage], rep: SeoReport) -> int:
    """Share of checks passed across audited pages + site checks (sitemap, blog freshness, Organization schema)."""
    passed = total = 0
    for p in pages:
        issues = " ".join(p.issues)
        for bad in ("title", "description", "H1", "canonical", "noindex", "alt text", "schema"):
            total += 1
            passed += bad not in issues
    site = [bool(rep.sitemap_urls), bool(rep.robots_txt),
            any("Organization" in p.schema_types or "Corporation" in p.schema_types for p in pages),
            bool(rep.blog_posts and rep.blog_posts >= 20),
            bool(rep.blog_latest and (date.today() - date.fromisoformat(rep.blog_latest)).days <= 60)]
    total += len(site)
    passed += sum(site)
    return round(passed / total * 100) if total else 0


def pagespeed(url: str, timeout: float = 90.0) -> dict:
    """Google PageSpeed Insights (mobile, public endpoint, no key). Returns {} if unavailable or rate-limited."""
    params = [("url", url), ("strategy", "mobile"), ("category", "performance"), ("category", "seo")]
    try:
        r = httpx.get(PSI, params=params, timeout=timeout)
    except httpx.HTTPError:
        return {}
    if r.status_code != 200:
        return {"error": f"PageSpeed HTTP {r.status_code}"}
    lh = r.json().get("lighthouseResult", {})
    cats, audits = lh.get("categories", {}), lh.get("audits", {})

    def score(k):
        s = (cats.get(k) or {}).get("score")
        return round(s * 100) if isinstance(s, (int, float)) else None

    lcp = (audits.get("largest-contentful-paint") or {}).get("numericValue")
    cls = (audits.get("cumulative-layout-shift") or {}).get("numericValue")
    return {"performance": score("performance"), "seo": score("seo"),
            "lcp": round(lcp / 1000, 1) if isinstance(lcp, (int, float)) else None,
            "cls": round(cls, 3) if isinstance(cls, (int, float)) else None}


def audit_seo(url: str, brand: str, client: PoliteClient | None = None, max_pages: int = 5,
              with_pagespeed: bool = True) -> SeoReport:
    own = client is None
    client = client or PoliteClient()
    rep = SeoReport(brand=brand, url=url, collected_on=date.today(), source="python")
    try:
        base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        try:
            rb = client.client.get(base + "/robots.txt")
            rep.robots_txt = rb.status_code < 400 and "user-agent" in rb.text.lower()
            robots_text = rb.text if rep.robots_txt else None
        except httpx.HTTPError:
            robots_text = None
        try:
            home = client.get(url)
        except Blocked as e:
            rep.available, rep.error = False, str(e)
            return rep
        soup = BeautifulSoup(home.text, "lxml")
        rep.pages.append(audit_page(str(home.url), home.status_code, home.text))
        for link in _internal_links(soup, str(home.url))[: max_pages - 1]:
            try:
                r = client.get(link)
            except Blocked:
                continue
            if r.status_code < 400 and "html" in r.headers.get("content-type", ""):
                rep.pages.append(audit_page(str(r.url), r.status_code, r.text))
        samples: list[str] = []
        read_sitemaps(client, base, robots_text, rep, page_samples=samples)
        # services / B2B sites have few shop links on the home page: fill up from the sitemap's pages
        done = {p.url.rstrip("/") for p in rep.pages}
        for link in samples:
            if len(rep.pages) >= max_pages:
                break
            if link.rstrip("/") in done or SAMPLE_POST.search(urlparse(link).path):
                continue
            try:
                r = client.get(link)
            except Blocked:
                continue
            done.add(link.rstrip("/"))
            if r.status_code < 400 and "html" in r.headers.get("content-type", ""):
                rep.pages.append(audit_page(str(r.url), r.status_code, r.text))
        shop = any(url_type(p.url) in ("product", "collection") for p in rep.pages)
        if shop and rep.sitemap_urls and not rep.sitemap_by_type.get("product"):
            rep.issues.append("sitemap lists no product pages (Google finds products only through links)")
        if with_pagespeed:
            ps = pagespeed(url)
            if ps.get("performance") is not None:
                rep.pagespeed_mobile, rep.pagespeed_seo = ps["performance"], ps.get("seo")
                rep.lcp_seconds, rep.cls = ps.get("lcp"), ps.get("cls")
            else:
                rep.notes.append("Google PageSpeed unavailable now (" + (ps.get("error") or "no response") + "); "
                                 "agents can open pagespeed.web.dev for this URL")
        rep.onpage_score = onpage_score(rep.pages, rep)
        labels = [("no title", "missing title"), ("title length", "title length outside 30–60"),
                  ("no meta description", "missing meta description"),
                  ("description length", "meta description outside 70–160"), ("H1", "missing or multiple H1"),
                  ("canonical", "no canonical link"), ("noindex", "page hidden from Google (noindex)"),
                  ("alt text", "many images without alt text"), ("Product schema", "product page without Product schema")]
        counts: dict[str, int] = {}
        for p in rep.pages:
            for i in p.issues:
                lab = next((v for k, v in labels if k in i), i)
                counts[lab] = counts.get(lab, 0) + 1
        ranked = sorted(counts.items(), key=lambda kv: -kv[1])
        rep.issues = [f"{k} ({n}/{len(rep.pages)} pages)" for k, n in ranked] + rep.issues
        if rep.blog_latest:
            age = (date.today() - date.fromisoformat(rep.blog_latest)).days
            if age > 90:
                rep.issues.append(f"blog not updated for {age} days (newest {rep.blog_latest})")
        elif rep.sitemap_urls and not rep.blog_posts:
            rep.issues.append("no blog / articles in the sitemap")
        return rep
    finally:
        if own:
            client.close()
