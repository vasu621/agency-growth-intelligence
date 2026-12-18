"""v4: SEO checker, presence map, channel scorecard, ratings / growth-engine contracts, new CLI commands."""
import json
from datetime import date, timedelta

import httpx
import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from agency_growth.analysis.presence import build as build_presence
from agency_growth.analysis.scorecard import run_scorecard
from agency_growth.cli import app
from agency_growth.integrations.http import PoliteClient
from agency_growth.models.brand import GrowthEngines, RatingFile
from agency_growth.research.seo import audit_page, audit_seo, child_type, url_type
from agency_growth.workflow.validate import validate_audit

runner = CliRunner()
RECENT = (date.today() - timedelta(days=5)).isoformat()

HOME = """<html lang="en"><head><title>Silver Jewellery for Women | Alpha Jewels India</title>
<meta name="description" content="Shop 925 silver rings, earrings and necklaces. Free shipping and easy returns.">
<link rel="canonical" href="https://alpha.example/">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Alpha"}</script>
</head><body><h1>Everyday silver</h1><img src="a.jpg" alt="ring"><img src="b.jpg" alt="earring">
<a href="/products/ring-1">Ring</a><a href="/collections/rings">Rings</a></body></html>"""
PRODUCT = """<html><head><title>Ring</title><meta name="robots" content="noindex"></head>
<body><h1>Ring</h1><h1>Again</h1><img src="x.jpg"><img src="y.jpg"></body></html>"""
INDEX = """<?xml version="1.0"?><sitemapindex>
<sitemap><loc>https://alpha.example/sitemap_products_1.xml?from=1&amp;to=9</loc></sitemap>
<sitemap><loc>https://alpha.example/sitemap_products_2.xml</loc></sitemap>
<sitemap><loc>https://alpha.example/sitemap_products_3.xml</loc></sitemap>
<sitemap><loc>https://alpha.example/sitemap_blogs_1.xml</loc></sitemap></sitemapindex>"""


def _urlset(urls, mod=None):
    body = "".join(f"<url><loc>{u}</loc>{f'<lastmod>{mod}T00:00:00Z</lastmod>' if mod else ''}</url>" for u in urls)
    return f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>'


def _site(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    html = {"/": HOME, "/products/ring-1": PRODUCT, "/collections/rings": HOME.replace("<h1>Everyday silver</h1>", "")}
    if path == "/robots.txt":
        return httpx.Response(200, text="User-agent: *\nAllow: /\nSitemap: https://alpha.example/sitemap.xml\n")
    if path == "/sitemap.xml":
        return httpx.Response(200, text=INDEX)
    if path.startswith("/sitemap_products"):
        return httpx.Response(200, text=_urlset([f"https://alpha.example/products/p{i}" for i in range(10)]))
    if path == "/sitemap_blogs_1.xml":
        return httpx.Response(200, text=_urlset([f"https://alpha.example/blogs/news/a{i}" for i in range(30)], RECENT))
    if path in html:
        return httpx.Response(200, text=html[path], headers={"content-type": "text/html"})
    return httpx.Response(404)


def test_url_and_sitemap_types():
    assert url_type("https://x.in/products/ring") == "product"
    assert url_type("https://x.in/blogs/news/how-to") == "blog"
    assert child_type("https://x.in/sitemap_articles_2.xml") == "blog"
    assert child_type("https://x.in/sitemap_collections_1.xml?from=1") == "collection"


def test_audit_page_flags_issues():
    p = audit_page("https://alpha.example/products/ring-1", 200, PRODUCT)
    joined = " | ".join(p.issues)
    for bad in ("title length 4", "no meta description", "2 H1", "no canonical", "noindex", "2/2 images", "Product schema"):
        assert bad in joined
    ok = audit_page("https://alpha.example/", 200, HOME)
    assert ok.issues == [] and ok.schema_types == ["Organization"]


def test_audit_seo_offline():
    client = PoliteClient(rate=0, client=httpx.Client(transport=httpx.MockTransport(_site)))
    client.respect_robots = False
    rep = audit_seo("https://alpha.example/", "alpha", client=client, with_pagespeed=False)
    assert rep.available and rep.robots_txt
    # 3 product sitemaps, 2 read (per_type=2) -> 20 read, extrapolated to 30; blog read fully
    assert rep.sitemap_by_type == {"product": 30, "blog": 30}
    assert rep.blog_posts == 30 and rep.blog_latest == RECENT
    assert any("estimated" in n for n in rep.notes)
    assert len(rep.pages) == 3 and 0 < rep.onpage_score < 100
    assert any(i.startswith("page hidden from Google (noindex) (1/3") for i in rep.issues)


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _brand_files(audit, slug, followers, ppw, ads, onpage, blog, lcp):
    d = audit / "research" / slug
    _write(d / "website.json", {"url": f"https://{slug}.example", "collected_on": "2026-12-18", "source": "python",
                                "socials": {"instagram": f"https://instagram.com/{slug}"}})
    _write(d / "social-growth.json", {"followers": followers, "posts_per_week": ppw, "engagement_rate_pct": 1.0,
                                      "breakouts": [1] * (ppw // 3)})
    _write(d / "ads-meta.summary.json", {"total_active": ads, "ads_read": 50, "long_runners": 25,
                                         "creator_partnership_ads": 5, "new_last_n_days": 10, "recent_days": 30})
    _write(d / "seo.json", {"brand": slug, "url": f"https://{slug}.example", "collected_on": "2026-12-18",
                            "source": "python", "onpage_score": onpage, "blog_posts": blog,
                            "blog_latest": RECENT if blog else None, "sitemap_urls": 100 + blog})
    _write(d / "brand-identity.json", {"brand": slug, "url": f"https://{slug}.example", "collected_on": "2026-12-18",
                                       "source": "python", "mobile_lcp_seconds": lcp, "popups_on_load": 0})


def test_presence_and_scorecard(audit):
    _brand_files(audit, "_client", 50000, 2, 20, 55, 0, 18.0)
    _brand_files(audit, "alpha", 900000, 9, 400, 90, 1500, 5.0)
    _brand_files(audit, "beta", 200000, 4, 80, 70, 120, 9.0)
    _write(audit / "research" / "alpha" / "presence-extra.json", {"brand": "alpha", "items": [
        {"channel": "amazon", "group": "marketplace", "present": "yes", "size": "4.2★ (3,100 ratings)",
         "evidence": "https://amazon.in/s?k=alpha"},
        {"channel": "blinkit", "present": "no", "evidence": "https://blinkit.com/s/?q=alpha"}]})
    _write(audit / "research" / "_client" / "ratings-brand.json", {"brand": "_client", "ratings": {
        "brand_identity": {"score": 2.5, "reason": "generic stock imagery, 4 fonts", "evidence": "brand-desktop.jpg"}}})

    pm = build_presence(audit / "research" / "alpha")
    chans = {i.channel: i for i in pm.items}
    assert chans["amazon"].source == "agent" and chans["blinkit"].present == "no"
    assert chans["instagram"].present == "yes" and chans["google_search"].group == "search"
    assert pm.notes == []

    r = runner.invoke(app, ["presence", str(audit)])
    assert r.exit_code == 0, r.output
    md = (audit / "03b-presence-map.md").read_text(encoding="utf-8")
    assert "| amazon |" in md and "✔ 4.2★" in md and "✘" in md

    out = run_scorecard(audit)
    sc = json.loads((audit / "08b-channel-scorecard.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in sc["rows"]}
    assert rows["brand_identity"]["cells"]["_client"]["source"] == "analyst"
    assert rows["seo"]["best"] == "alpha" and rows["seo"]["gap"] > 2
    assert rows["website_experience"]["cells"]["alpha"]["score"] > rows["website_experience"]["cells"]["_client"]["score"]
    assert rows["instagram"]["best"] == "alpha"
    assert "seo" in out["lacking"]
    md = (audit / "08b-channel-scorecard.md").read_text(encoding="utf-8")
    assert "## What's lacking" in md and "2.5r" in md


def test_rating_and_engine_contracts(audit):
    with pytest.raises(ValidationError):
        RatingFile(brand="x", ratings={"tiktok_dance": {"score": 3, "reason": "r", "evidence": "u"}})
    with pytest.raises(ValidationError):
        RatingFile(brand="x", ratings={"seo": {"score": 12, "reason": "r", "evidence": "u"}})
    ok = {"slug": "alpha", "primary": "search_seo", "secondary": ["creators"], "why_it_works": "ranks #1",
          "evidence": [{"observation": "first for 'silver rings'", "source": "https://google.com/search?q=x"}],
          "fits_client": "yes", "levers": ["L10"]}
    GrowthEngines(brands=[ok])
    with pytest.raises(ValidationError):
        GrowthEngines(brands=[{**ok, "fits_client": None}])
    with pytest.raises(ValidationError):
        GrowthEngines(brands=[{**ok, "primary": "magic"}])
    with pytest.raises(ValidationError):
        GrowthEngines(brands=[{**ok, "evidence": []}])
    _write(audit / "07b-growth-engines.json", {"brands": [{**ok, "primary": "magic"}]})
    _write(audit / "research" / "alpha" / "ratings-search.json", {"brand": "alpha", "ratings": {"seo": {"score": 4}}})
    r = validate_audit(audit)
    assert not r["ok"]
    assert "07b-growth-engines.json" in r["errors"]
    assert any("ratings-search.json" in k for k in r["errors"])


def test_seventeen_levers(audit):
    from agency_growth.config import scoring_config
    from agency_growth.models.common import LEVER_IDS
    from agency_growth.models.levers import DIMENSION_LEVERS

    assert len(LEVER_IDS) == 17
    owned = sorted(x for ids in DIMENSION_LEVERS.values() for x in ids)
    assert owned == LEVER_IDS
    levers = scoring_config().levers
    assert levers["L16"].owner == "brand-experience-analyst" and levers["L10"].dimension == "search"
    assert all(levers[x].name for x in LEVER_IDS)


def test_v4_report_sheets_and_html(audit):
    from openpyxl import load_workbook

    from agency_growth.reporting.excel import build_workbook
    from agency_growth.reporting.html import render_html

    _brand_files(audit, "_client", 50000, 2, 20, 55, 0, 18.0)
    _brand_files(audit, "alpha", 900000, 9, 400, 90, 1500, 5.0)
    bi = audit / "research" / "alpha" / "brand-identity.json"
    d = json.loads(bi.read_text(encoding="utf-8"))
    d["palette"] = [{"hex": "#1f2a44", "share": 0.6}, {"hex": "#fff4c2", "share": 0.2}]
    bi.write_text(json.dumps(d), encoding="utf-8")
    _write(audit / "07b-growth-engines.json", {"brands": [
        {"slug": "alpha", "primary": "search_seo", "why_it_works": "ranks first", "fits_client": "yes",
         "evidence": [{"observation": "1,500 articles", "source": "https://alpha.example/blogs"}]}]})
    run_presence_cli = runner.invoke(app, ["presence", str(audit)])
    assert run_presence_cli.exit_code == 0
    run_scorecard(audit)
    wb = load_workbook(build_workbook(audit, "Ready"))
    for name in ("Scorecard", "Presence", "Growth engines", "Brand identity", "SEO"):
        assert name in wb.sheetnames
    assert wb["Brand identity"]["E6"].fill.fgColor.rgb.endswith("1F2A44")
    assert wb["Growth engines"]["B5"].value == "search seo"

    shot = audit / "research" / "alpha" / "brand-mobile.jpg"
    shot.write_bytes(bytes.fromhex("ffd8ffe000104a464946"))
    html = render_html("# T\n\n## Look\n\n![](research/alpha/brand-mobile.jpg) ![](../secret.jpg) palette #1f2a44",
                       "client", "a1", audit)
    assert "data:image/jpeg;base64," in html and 'src="../secret.jpg"' in html
    assert 'class="sw" style="background:#1f2a44"' in html


def test_where_you_stand(audit):
    _brand_files(audit, "_client", 50000, 2, 20, 55, 0, 18.0)
    r = runner.invoke(app, ["where-you-stand", str(audit)])
    assert r.exit_code == 0, r.output
    out = json.loads(r.output)
    assert out["first_read_needed"] and "instagram" in out["channels_present"]
    f = audit / "01b-where-you-stand.md"
    md = f.read_text(encoding="utf-8")
    assert "| instagram | ✔ |" in md and "On-page score **55/100**" in md and "main content after 18.0 s" in md
    assert "## Quick scores and what to do" in md and "| Mobile speed | 4 |" in md and "| Content / blog | 0 |" in md
    assert "Score (0–10)" in md
    # the orchestrator's read survives a rebuild
    f.write_text(md.split("## First read")[0] + "## First read\n\nInstagram is the strongest channel (Inferred).\n",
                 encoding="utf-8")
    runner.invoke(app, ["where-you-stand", str(audit)])
    assert "Instagram is the strongest channel" in f.read_text(encoding="utf-8")


def test_missing_by_owner(audit):
    r = validate_audit(audit)
    miss = r["missing_by_owner"]
    assert "alpha" in miss["scan-competitors"] and "seo.json" in miss["scan-competitors"]["alpha"]
    assert "ratings-brand.json" in miss["brand-experience-analyst"]["_client"]
    assert "presence-extra.json" not in miss["search-analyst"].get("_client", [])
    assert "competitor-analyst" not in miss          # conftest writes every levers file


def test_scan_competitors_offline(audit, monkeypatch):
    from agency_growth.models.brand import BrandIdentity, SeoReport
    from agency_growth.models.website import WebsiteSnapshot

    seen = []

    def fake_crawl(url):
        seen.append(("crawl", url))
        return WebsiteSnapshot(url=url, collected_on=date.today(), source="python")

    def fake_seo(url, brand, with_pagespeed=False, **kw):
        seen.append(("seo", brand))
        return SeoReport(brand=brand, url=url, collected_on=date.today(), source="python", onpage_score=70)

    def fake_identity(url, brand, out_dir):
        seen.append(("identity", brand))
        if brand == "beta":
            return BrandIdentity(brand=brand, url=url, collected_on=date.today(), source="python",
                                 available=False, error="page did not render")
        return BrandIdentity(brand=brand, url=url, collected_on=date.today(), source="python")

    monkeypatch.setattr("agency_growth.research.website.crawl", fake_crawl)
    monkeypatch.setattr("agency_growth.research.seo.audit_seo", fake_seo)
    monkeypatch.setattr("agency_growth.research.brand_identity.fetch_brand_identity", fake_identity)
    r = runner.invoke(app, ["scan-competitors", str(audit)])
    assert r.exit_code == 0, r.output
    out = json.loads(r.stdout)
    assert set(out["done"]) == {"_client", "alpha", "beta", "gamma", "delta"}
    assert out["failed"] == {"beta": {"brand-identity": "page did not render"}}
    assert (audit / "research" / "alpha" / "seo.json").is_file()
    n = len(seen)
    runner.invoke(app, ["scan-competitors", str(audit)])        # second run skips finished files (beta identity redone)
    assert [s for s in seen[n:]] == [("identity", "beta")]


def test_summary_counts_all_17(audit):
    from conftest import full_scores
    from openpyxl import load_workbook

    from agency_growth.reporting.excel import build_workbook

    assert runner.invoke(app, ["matrix", str(audit)]).exit_code == 0
    (audit / "09-strategy-scores.json").write_text(json.dumps(full_scores()), encoding="utf-8")
    assert runner.invoke(app, ["score", str(audit)]).exit_code == 0
    ws = load_workbook(build_workbook(audit, "Ready"))["Summary"]
    assert "$L$22" in ws["B12"].value


def test_wordpress_sitemaps_and_dead_facebook():
    from agency_growth.research.facebook import parse_header

    assert child_type("https://x.in/wp-sitemap-posts-page-1.xml") == "page"
    assert child_type("https://x.in/wp-sitemap-posts-post-1.xml") == "blog"
    assert child_type("https://x.in/wp-sitemap-posts-elementor-hf-1.xml") == "other"
    assert child_type("https://x.in/wp-sitemap-taxonomies-category-1.xml") == "other"
    assert child_type("https://x.in/product_cat-sitemap.xml") == "collection"
    assert child_type("https://x.in/post-sitemap.xml") == "blog"
    fb = parse_header("This content isn't available at the moment", "Facebook", "https://facebook.com/x", "x")
    assert not fb.available and "not available" in fb.error and fb.page_name is None


def test_wordpress_sample_post_not_counted():
    index = ('<?xml version="1.0"?><sitemapindex><sitemap><loc>https://wp.example/wp-sitemap-posts-post-1.xml</loc>'
             '</sitemap><sitemap><loc>https://wp.example/wp-sitemap-posts-page-1.xml</loc></sitemap></sitemapindex>')

    def site(req):
        p = req.url.path
        if p == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nSitemap: https://wp.example/wp-sitemap.xml\n")
        if p == "/wp-sitemap.xml":
            return httpx.Response(200, text=index)
        if p == "/wp-sitemap-posts-post-1.xml":
            return httpx.Response(200, text=_urlset(["https://wp.example/hello-world/"], RECENT))
        if p == "/wp-sitemap-posts-page-1.xml":
            return httpx.Response(200, text=_urlset([f"https://wp.example/p{i}/" for i in range(10)]))
        if p == "/":
            return httpx.Response(200, text=HOME, headers={"content-type": "text/html"})
        return httpx.Response(404)

    client = PoliteClient(rate=0, client=httpx.Client(transport=httpx.MockTransport(site)))
    client.respect_robots = False
    rep = audit_seo("https://wp.example/", "wp", client=client, with_pagespeed=False, max_pages=1)
    assert rep.sitemap_by_type == {"blog": 0, "page": 10} and rep.blog_posts == 0
    assert any("template sample" in i for i in rep.issues)


def test_what_to_change_sheet(audit):
    from openpyxl import load_workbook

    from agency_growth.reporting.excel import build_workbook

    (audit / "09b-action-plan.md").write_text(
        "# Plan\n\n| Group | Item |\n|---|---|\n| Start | x |\n\n## Master list: everything to change\n\n"
        "| # | Area | Element | Score now | Best competitor (score) | Change to (specific) | Group |\n"
        "|---|---|---|---|---|---|---|\n"
        "| 1 | Look | Fonts | 2 | Securematic (4) | Roboto only; remove Times New Roman | Fix |\n", encoding="utf-8")
    wb = load_workbook(build_workbook(audit, "Ready"))
    assert wb.sheetnames[1] == "What to change"
    ws = wb["What to change"]
    assert ws["F5"].value == "Roboto only; remove Times New Roman" and ws["C4"].value == "Element"


def test_relative_sitemap_entries():
    def site(req):
        p = req.url.path
        if p == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nSitemap: https://rel.example/sitemap.xml\n")
        if p == "/sitemap.xml":
            return httpx.Response(200, text='<?xml version="1.0"?><sitemapindex><sitemap><loc>/sitemap-blog.xml</loc>'
                                            '</sitemap><sitemap><loc>not a url</loc></sitemap></sitemapindex>')
        if p == "/sitemap-blog.xml":
            return httpx.Response(200, text=_urlset(["/blog/a", "/blog/b"], RECENT))
        if p == "/":
            return httpx.Response(200, text=HOME, headers={"content-type": "text/html"})
        return httpx.Response(404)

    client = PoliteClient(rate=0, client=httpx.Client(transport=httpx.MockTransport(site)))
    client.respect_robots = False
    rep = audit_seo("https://rel.example/", "rel", client=client, with_pagespeed=False, max_pages=1)
    assert rep.available and rep.blog_posts == 2


def test_scorecard_ignores_unused_rows(tmp_path):
    from agency_growth.analysis.scorecard import build
    a = tmp_path
    (a / "competitors.json").write_text(json.dumps({"competitors": [{"slug": "c1", "name": "C1"}]}), encoding="utf-8")
    for s in ("_client", "c1"):
        d = a / "research" / s
        d.mkdir(parents=True)
        (d / "ratings-x.json").write_text(json.dumps({"brand": s, "ratings": {"quick_commerce": {
            "score": 0, "reason": "not relevant", "evidence": "u"}}}), encoding="utf-8")
    (a / "research" / "_client" / "facebook.json").write_text(json.dumps({
        "brand": "x", "url": "u", "available": False, "error": "page not available (deleted)"}), encoding="utf-8")
    sc = build(a)
    qc = next(r for r in sc["rows"] if r["id"] == "quick_commerce")
    assert qc["best"] is None and "quick_commerce" not in sc["client_leads_or_matches"]
    fb = next(r for r in sc["rows"] if r["id"] == "facebook")
    assert fb["cells"]["_client"]["score"] == 0


def test_scorecard_benchmark_skips_nonfitting(tmp_path):
    from agency_growth.analysis.scorecard import build
    a = tmp_path
    (a / "competitors.json").write_text(json.dumps({"competitors": [{"slug": "big"}, {"slug": "peer"}]}), encoding="utf-8")
    for s, v in (("_client", 1), ("big", 10), ("peer", 6)):
        d = a / "research" / s
        d.mkdir(parents=True)
        (d / "ratings-x.json").write_text(json.dumps({"brand": s, "ratings": {"seo": {
            "score": v, "reason": "r", "evidence": "u"}}}), encoding="utf-8")
    (a / "07b-growth-engines.json").write_text(json.dumps({"brands": [{"slug": "big", "fits_client": "no"},
                                                                        {"slug": "peer", "fits_client": "yes"}]}),
                                               encoding="utf-8")
    row = next(r for r in build(a)["rows"] if r["id"] == "seo")
    assert row["best"] == "peer" and row["gap"] == 5 and row["top_overall"] == "big"


def test_md_table_keeps_escaped_pipes():
    from agency_growth.reporting.excel import _md_table

    bs = chr(92)
    text = "| a | change to |\n|---|---|\n| 1 | Title A " + bs + "| Brand |\n"
    assert _md_table(text, "change to") == [["a", "change to"], ["1", "Title A | Brand"]]


def test_at_a_glance(tmp_path):
    from agency_growth.analysis.summary import build, inject, markdown

    a = tmp_path
    (a / "audit.json").write_text(json.dumps({"brand_slug": "acme-co", "audit_id": "x"}), encoding="utf-8")
    (a / "competitors.json").write_text(json.dumps({"competitors": [{"slug": "peer", "name": "Peer"},
                                                                     {"slug": "big", "name": "Big"}]}), encoding="utf-8")

    def cell(v):
        return {"score": v, "source": "analyst", "reason": f"reason {v}"}

    rows = [{"id": "linkedin", "cells": {"_client": cell(2), "peer": cell(8), "big": cell(10)}, "best": "peer", "gap": 6},
            {"id": "instagram", "cells": {"_client": cell(0), "peer": cell(4), "big": cell(9)}, "best": "peer", "gap": 4},
            {"id": "quick_commerce", "cells": {"_client": cell(0), "peer": cell(0)}, "best": None, "gap": None}]
    (a / "08b-channel-scorecard.json").write_text(json.dumps({
        "brands": [{"slug": "_client", "name": "Client"}, {"slug": "peer", "name": "Peer"}, {"slug": "big", "name": "Big"}],
        "rows": rows, "benchmark_excludes": ["big"]}), encoding="utf-8")
    (a / "07b-growth-engines.json").write_text(json.dumps({"brands": [
        {"slug": "_client", "primary": "directories_listings"},
        {"slug": "peer", "primary": "local_reviews", "fits_client": "yes", "evidence": [{"observation": "272 reviews"}],
         "why_it_works": "buyers search locally", "lesson_for_client": "copy it"},
        {"slug": "big", "primary": "events_tenders", "fits_client": "no"}]}), encoding="utf-8")
    plan = ["# Plan", "", "## Master list: everything to change", "",
            "| # | Area | Element | Score now | Best competitor (score) | Change to (specific) | Group | Week |",
            "|---|---|---|---|---|---|---|---|"]
    plan += [f"| {i} | Web | Item {i} [04b] | 1 | Peer (8) | Do thing {i} | Fix | {i} |" for i in range(1, 21)]
    (a / "09b-action-plan.md").write_text("\n".join(plan) + "\n", encoding="utf-8")
    s = build(a)
    assert s["business_type"] == "b2b" and s["name"] == "Acme Co" and len(s["actions"]) == 15
    social = next(t for t in s["topics"] if t["topic"] == "Social media")
    assert social["client"] == round((3 * 2 + 0.5 * 0) / 3.5, 1) and social["best"] == "Peer"   # B2B: LinkedIn x3
    assert not any(t["topic"] == "Marketplaces & directories" for t in s["topics"])             # nobody uses
    md = markdown(s)
    assert "| 1 | Web | Item 1 | Do thing 1 |" in md and "Big (events and tenders)" in md
    final = inject("# T\n\nintro\n\n## 1. Executive summary\nx\n", md)
    again = inject(final, md)
    assert final == again and final.index("## At a glance") < final.index("## 1. Executive summary")


# ---- 0.5: speed changes (quick mode, site check, Python report draft) ----

def test_init_quick_and_default_counts(tmp_path):
    from agency_growth.workflow.audit_dir import init_audit

    full = init_audit("https://example.com", root=tmp_path, new=True)["meta"]
    quick = init_audit("https://example.org", root=tmp_path, new=True, quick=True)["meta"]
    assert (full["mode"], full["competitor_count"], full["deep_dive_count"]) == ("full", 8, 3)
    assert (quick["mode"], quick["competitor_count"], quick["deep_dive_count"]) == ("quick", 5, 2)


def test_check_site_flags_parked_and_dead_domains():
    import httpx

    from agency_growth.research.site_check import check_site

    pages = {
        "good.in": (200, "<html><title>Acme Tools</title><body>" + "Acme Tools makes drills. " * 40 + "</body></html>"),
        "parked.com": (200, "<html><title>parked.com</title><body>This domain is for sale. Buy this domain.</body></html>"),
        "forbidden.com": (403, "<html><head><title>403 Forbidden</title></head><body>403 Forbidden</body></html>"),
        "cf.com": (403, "<html><title>Just a moment</title><body>challenge-platform cf-chl</body></html>"),
    }

    def handler(req):
        if req.url.host == "dead.in":
            raise httpx.ConnectError("getaddrinfo failed")
        code, body = pages[req.url.host]
        return httpx.Response(code, text=body, headers={"content-type": "text/html"})

    c = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)
    assert check_site("https://good.in", "Acme Tools", client=c)["ok"]
    assert not check_site("https://parked.com", "Acme", client=c)["ok"]
    assert not check_site("https://forbidden.com", "Acme", client=c)["ok"]
    assert not check_site("https://dead.in", "Acme", client=c)["ok"]
    cf = check_site("https://cf.com", "Acme", client=c)
    assert cf["ok"] and "bot protection" in cf["problem"]
    assert not check_site("https://good.in", "Zebra Paints", client=c)["ok"]      # brand name not on the page


def test_draft_report_fills_tables_and_marks_writing(tmp_path):
    import json

    from agency_growth.config import research_config
    from agency_growth.reporting.draft import MARK, run_draft

    a = tmp_path
    (a / "research" / "_client").mkdir(parents=True)
    (a / "audit.json").write_text(json.dumps({"audit_id": "x1", "brand_url": "https://acme.in", "brand_slug": "acme"}))
    (a / "competitors.json").write_text(json.dumps({"competitors": [
        {"slug": "beta", "name": "Beta", "url": "https://beta.in", "group": "direct", "growth_signal": "2x (Reported: u)"}]}))
    (a / "research" / "_client" / "presence.json").write_text(json.dumps({"items": [
        {"channel": "instagram", "present": "yes", "size": "1k", "activity": "weekly", "evidence": "https://ig"},
        {"channel": "youtube", "present": "no"}]}))
    (a / "08b-channel-scorecard.json").write_text(json.dumps({"brands": [{"slug": "_client", "name": "Client"},
        {"slug": "beta", "name": "Beta"}], "rows": [{"id": "seo", "name": "SEO", "client": 2, "best": "beta",
                                                     "best_score": 8, "gap": 6, "cells": {}}]}))
    (a / "09b-action-plan.md").write_text("# 09b\n## Master list: everything to change\n| # | Area |\n|---|---|\n| 1 | SEO |\n")
    (a / "12-evidence-check.md").write_text("# Evidence check\n**Verdict: Ready with caveats**\n")
    res = run_draft(a)
    text = (a / "FINAL-brand-growth-audit.md").read_text(encoding="utf-8")
    assert res["created"] and res["to_write"] == text.count(MARK) > 10
    for sec in research_config().final_report_sections:
        assert sec.lower() in text.lower(), sec
    assert "| instagram | yes | 1k |" in text and "Not present: youtube" in text
    assert "| SEO | 2 | Beta (8) | 6 |" in text and "| 1 | SEO |" in text and "Ready with caveats" in text
    assert not run_draft(a)["created"]                                   # never overwrites the orchestrator's text
