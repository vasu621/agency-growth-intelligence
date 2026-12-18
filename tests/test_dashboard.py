import json
import re

from agency_growth.reporting.dashboard import _bucket, _clean, build_dashboard_data, run_dashboard

# 1x1 white JPEG
JPEG = bytes.fromhex(
    "ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b0c1912130f141d1a1f1e1d1a1c"
    "1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432ffc0000b080001000101011100ffc4001f000001050101010101"
    "0100000000000000000102030405060708090a0bffc400b5100002010303020403050504040000017d01020300041105122131410613516107"
    "227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a434445464748494a535455565758595a"
    "636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7"
    "c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9faffda0008010100003f00fbd3ffd9")


def _w(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")


def _audit(tmp_path):
    a = tmp_path / "acme" / "2026-12-18-1200"
    _w(a / "audit.json", {"brand_slug": "acme", "audit_id": "2026-12-18-1200", "created_at": "2026-12-18T12:00:00"})
    _w(a / "competitors.json", {"competitors": [{"slug": "alpha", "name": "Alpha Co"}, {"slug": "beta", "name": "Beta Ltd"}]})
    _w(a / "00-at-a-glance.json", {
        "name": "Acme", "overall": 3.4, "business_type": "b2b", "client_engine": "directory listings",
        "topics": [{"topic": "SEO & Google search", "client": 2.0, "best": "Alpha Co", "best_score": 8.0, "gap": 6.0,
                    "why": "No blog <script>alert(1)</script> (Verified: https://x.example)"},
                   {"topic": "Reviews & reputation", "client": 7.0, "best": "Beta Ltd", "best_score": 6.0, "gap": -1,
                    "why": "4.8 stars"}],
        "actions": [
            {"area": "Website", "element": "Headline [04b, 10]", "now": "1", "best": "Alpha (9)",
             "change": "New H1 <script>alert(1)</script> " + "word " * 60, "group": "Fix", "effort": "S", "impact": "H",
             "owner": "Web developer", "week": "1"},
            {"area": "Google", "element": "Reviews", "now": "4", "best": "Beta (8)", "change": "Ask every client",
             "group": "Do more", "effort": "S", "impact": "H", "owner": "Founder", "week": "2–4"},
            {"area": "SEO", "element": "Area pages", "now": "0", "best": "Alpha (7)", "change": "15 pages",
             "group": "Start", "effort": "M", "impact": "H", "owner": "Freelancer", "week": "M"}],
        "worked_fit": [{"brand": "Alpha Co", "engine": "SEO-led", "also": "directory listings", "proof": "66 area pages",
                        "why": "Buyers search first", "lesson": "Copy the area pages", "fits": "yes", "weak": ""}],
        "worked_other": [{"brand": "Gamma Group", "engine": "events and tenders", "fits": "no"}]})
    _w(a / "FINAL-brand-growth-audit.md", "# Audit\n\n> Put a **priced offer** on a faster website.\n\n## 1. Intro\n")
    _w(a / "08b-channel-scorecard.json", {
        "brands": [{"slug": "_client", "name": "Client"}, {"slug": "alpha", "name": "Alpha Co"},
                   {"slug": "beta", "name": "Beta Ltd"}],
        "rows": [{"id": "brand_identity", "cells": {"_client": {"score": 2}, "alpha": {"score": 8}, "beta": {"score": 5}}},
                 {"id": "website_experience", "cells": {"_client": {"score": 4}, "alpha": {"score": 9}, "beta": {"score": 6}}},
                 {"id": "instagram", "name": "Instagram", "best": "alpha", "best_score": 7.5,
                  "cells": {"_client": {"score": 0, "reason": "No account found"}, "alpha": {"score": 7.5, "reason": "12K"}}}]})
    for slug, items in {"_client": [("website", "yes"), ("facebook", "no"), ("justdial", "yes"), ("tiktok", "no"),
                                    ("instagram", "unknown"), ("linkedin", "yes")],
                        "alpha": [("website", "yes"), ("facebook", "yes"), ("tiktok", "no"), ("instagram", "yes")]}.items():
        _w(a / "research" / slug / "presence.json", {"items": [
            {"channel": c, "group": "x", "present": p, "size": "no Instagram link on website" if c == "instagram" and p != "yes"
             else ("550 followers" if c == "linkedin" else None)} for c, p in items]})
        (a / "research" / slug / "brand-mobile.jpg").write_bytes(JPEG)
    r = a / "research"
    _w(r / "alpha" / "meta-insights.json", {"organic_instagram": {"instagram_followers": 12000, "reel_share": 0.4},
                                             "facebook": {"followers": 5600}})
    _w(r / "alpha" / "social-growth.json", {"posts_per_week": 3.5, "engagement_rate_pct": 1.2})
    _w(r / "alpha" / "instagram.json", {"posts": [{"likes": 848, "comments": 8, "type": "reel", "hook": "Live demo at the expo",
                                                   "url": "javascript:alert(1)"}]})
    _w(r / "alpha" / "ads-meta.summary.json", {"total_active": 40, "long_runners": 12, "new_last_n_days": 9,
                                                "top_long_runners": [{"days": 311, "headline": "Official API",
                                                                      "text": "Still replying?", "format": "image",
                                                                      "cta": "Get quote", "id": "123"}]})
    _w(r / "_client" / "ads-meta.summary.json", {"total_active": 0, "long_runners": 0})
    _w(r / "beta" / "ads-google.summary.json", {"total_active": 81})
    _w(r / "_client" / "ads-google.summary.json", {"total_active": 0})
    _w(r / "_client" / "seo.json", {"onpage_score": 52, "blog_posts": 0})
    _w(r / "alpha" / "seo.json", {"onpage_score": 85, "blog_posts": 40})
    _w(r / "_client" / "brand-identity.json", {"fonts": [{"family": "Roboto", "elements": 33}], "mobile_lcp_seconds": 6.5,
                                               "page_weight_kb": 4593, "palette": [{"hex": "#071249", "share": 0.4}],
                                               "logo_url": "javascript:alert(1)"})
    _w(r / "alpha" / "brand-identity.json", {"fonts": [{"family": "Inter", "elements": 215}], "mobile_lcp_seconds": 2.3})
    _w(a / "04b-brand-and-website.md", "# 04b\n\n## What to change for the client\n\n"
       "| Element | Client today | Score | Best competitor | Change to | Why |\n|---|---|---|---|---|---|\n"
       "| Logo | JPEG clip-art | 2 | Alpha SVG | Redraw as SVG | Sharper |\n")
    _w(a / "09b-action-plan.md", "# 09b\n\n## Start\n\n- **L15 Offers: fit 97, HIGH.**\n\n## Keep\n\n"
       "- **Floating WhatsApp button.** The only working lead path.\n\n## Stop / don't\n\n"
       "- **L02 Celebrity: fit 25, LOW.** National brands only.\n- **Engines with `fits_client: no`:**\n  - big tenders\n")
    _w(a / "11-90-day-growth-roadmap.md", "# Roadmap\n\n## Days 1–30: Launch\nGoal: a site that converts.\n\n"
       "| # | Lever | Action | Owner |\n|---|---|---|---|\n"
       "| 1 | L16 Website (fit 87, HIGH) | Paste the new hero (10 §8.1); cut weight | Dev |\n\n"
       "## Days 31–60: Double down\nGoal: proof.\n\n- **Case studies.** Publish 3.\n\n## Days 61–90: Scale\nGoal: repeat.\n\n"
       "## KPI dashboard\n| KPI | Baseline | Day 30 | Day 60 | Day 90 | Source |\n|---|---|---|---|---|---|\n"
       "| Qualified leads a month (known company) | __ | 5 | 15 | ≥ 25 | CRM |\n\n"
       "## Confirm with client\n1. Prices: from ₹__ for each plan.\n2. Client names and consent.\n")
    _w(a / "09-strategy-scores.computed.json", {"monthly_budget_inr": None, "levers": [
        {"id": "L07", "fit": 40, "priority": "LOW", "reason": "No similar brand gets leads from reels.",
         "first_actions": ["Do not start Instagram"]},
        {"id": "L02", "fit": 25, "priority": "LOW", "reason": "National brands only."},
        {"id": "L08", "fit": 60, "priority": "MEDIUM", "reason": "Only big brands run Meta ads."},
        {"id": "L09", "fit": 85, "priority": "HIGH", "reason": "Rivals buy search ads."},
        {"id": "L10", "fit": 90, "priority": "HIGH", "reason": "Buyers search on Google first."},
        {"id": "L06", "fit": 70, "priority": "MEDIUM", "reason": "Buyers check founders."}], "budget_scenarios": [
        {"monthly_budget": 100000, "reserve": 5000, "lines": [{"id": "L09", "name": "Google ads", "amount": 21800}]},
        {"monthly_budget": 300000, "reserve": 15000, "lines": [{"id": "L09", "name": "Google ads", "amount": 65300}]}]})
    _w(a / "12-evidence-check.md", "# Evidence check\n\n**Verdict: Ready with caveats**\n\n### Weakest assumptions\n"
       "1. **Review counts were read once.** Week 1: screenshot both profiles.\n")
    _w(a / "FINAL-brand-growth-audit.xlsx", "x")
    return a


TABS = ["overview", "instagram", "meta", "google-ads", "search", "linkedin", "look", "plan"]


def test_dashboard_full(tmp_path):
    a = _audit(tmp_path)
    r = run_dashboard(a)
    html = (a / "DASHBOARD.html").read_text(encoding="utf-8")
    assert r["sections"] == TABS
    for t in TABS:                                                    # one tab link and one panel per tab
        assert f'href="#{t}"' in html and f'id="tab-{t}"' in html, t
    for text in ["Acme", "3.4", "Needs a lot of work", "Put a priced offer on a faster website.", "Scores by topic",
                 "Best similar: Alpha Co, 8/10", "Top 5 things to do", "Not for this brand (and why)",
                 "What worked for similar brands",
                 "Gamma Group", "Where you show up", "Justdial", "Keep doing", "Floating WhatsApp button",
                 "90-day plan", "Measure in week 1", "≥ 25", "Budget", "₹21.8k", "₹3L a month",
                 "Ready with caveats", "Prices", "Review counts were read once", "Look &amp; feel", "data:image/jpeg;base64,",
                 "Change this → to this", "Redraw as SVG", "Roboto (33)", "#071249", "4,593 KB",
                 'href="FINAL-brand-growth-audit.xlsx"', "How to read the scores", "You are not on Instagram",
                 "What to do instead", "12,000", "Official API", "https://www.facebook.com/ads/library/?id=123"]:
        assert text in html, text
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html     # text from files is escaped
    assert "javascript:" not in html                                                   # unsafe links dropped
    assert "fits_client" not in html and "[04b" not in html and "§" not in html and "Verified:" not in html
    assert "TikTok" not in html and "tiktok" not in html.lower()                       # nobody uses it: row dropped
    data = json.loads((a / "dashboard-data.json").read_text(encoding="utf-8"))
    assert data["overall"] == 3.4 and all("img" not in c for c in data["look"]["cols"])
    assert data["look"]["cols"][0]["client"] and data["look"]["cols"][1]["name"] == "Alpha Co"


def test_channel_verdicts_and_tiles(tmp_path):
    a = _audit(tmp_path)
    d = build_dashboard_data(a)
    ch = {c["id"]: c for c in d["channels"]}
    assert {k: c["verdict"]["label"] for k, c in ch.items()} == {
        "instagram": "Skip", "meta": "Test", "google-ads": "Focus", "search": "Focus", "linkedin": "Test"}
    assert ch["instagram"]["verdict"]["fit"] == "40" and "reels" in ch["instagram"]["verdict"]["short"]
    ig = ch["instagram"]
    assert ig["absent"] and ig["tiles"] == [] and ig["notes"] == ["no Instagram link on website"]
    assert ig["leader"] == {"name": "Alpha Co", "value": "12,000", "label": "followers"}
    rows = {r["name"]: r for r in ig["table"]["rows"]}
    assert rows["Alpha Co"]["cells"][:4] == ["12,000", "3.5", "40%", "1.2%"]
    assert rows["Acme (you)"]["client"] and set(rows["Acme (you)"]["cells"]) == {"–"}   # missing data shows a dash, never 0
    assert ig["scores"][0]["client"] == "0" and ig["scores"][0]["best"] == "Alpha Co"
    assert ig["works"][0]["meta"].startswith("848 likes") and ig["works"][0]["url"] == ""
    meta = ch["meta"]
    assert [(t["label"], t["value"]) for t in meta["tiles"]] == [("Active Meta ads", "0"), ("Running 30+ days", "0")]
    assert meta["table"]["rows"][0]["name"] == "Alpha Co" and meta["table"]["cols"][0]["num"]
    search = ch["search"]
    assert not search["absent"] and ("On-page score", "52") in [(t["label"], t["value"]) for t in search["tiles"]]
    assert ("Mobile load", "6.5 s") in [(t["label"], t["value"]) for t in search["tiles"]]
    assert ch["google-ads"]["leader"]["name"] == "Beta Ltd"
    linkedin = ch["linkedin"]
    assert not linkedin["absent"] and ("Followers", "550 followers") in [(t["label"], t["value"]) for t in linkedin["tiles"]]


def test_not_for_this_brand(tmp_path):
    d = build_dashboard_data(_audit(tmp_path))
    nfy = {n["title"]: n for n in d["not_for_you"]}
    assert nfy["Short videos and social trends"]["fit"] == "40"
    assert nfy["Short videos and social trends"]["why"] == "No similar brand gets leads from reels."
    assert nfy["Celebrity ambassadors"]["why"] == "National brands only."        # the 09b Stop text wins over the lever reason
    assert not any(n["title"].startswith("Engines with") for n in d["not_for_you"])
    seo = next(t for t in d["topics"] if t["topic"] == "SEO & Google search")
    assert "do" in seo and "skip" in seo


def test_dashboard_missing_files(tmp_path):
    a = tmp_path / "empty" / "2026-12-18-0900"
    a.mkdir(parents=True)
    r = run_dashboard(a)
    html = (a / "DASHBOARD.html").read_text(encoding="utf-8")
    assert r["sections"] == ["overview"] and "How to read the scores" in html
    assert 'id="tab-instagram"' not in html and 'id="tab-plan"' not in html and "Scores by topic" not in html


def test_dashboard_partial(tmp_path):
    a = _audit(tmp_path)
    for f in ["00-at-a-glance.json", "09-strategy-scores.computed.json", "12-evidence-check.md", "08b-channel-scorecard.json"]:
        (a / f).unlink()
    d = build_dashboard_data(a)
    assert d["topics"] == [] and d["budget"] == {} and d["evidence"]["confirm"] and d["not_for_you"]
    assert [i["title"] for g in d["actions"] for i in g["items"]] == []     # no master table in this 09b
    assert d["keep"] and d["presence"]["brands"][0]["client"]
    assert all(c["verdict"] == {} for c in d["channels"])                   # no levers: no badge, never a guess
    r = run_dashboard(a)
    assert "overview" in r["sections"] and "data-verdict" not in (a / "DASHBOARD.html").read_text(encoding="utf-8")


def test_week_buckets_and_clean():
    assert [_bucket(w) for w in ["1", "1–2", "2–4", "3-8", "5", "13+", "M", ""]] == [0, 0, 1, 1, 2, 2, 2, 2]
    assert _clean("Paste the 10 §8.1 hero (09b #8, #24) [04b, 10] (Verified: https://x)") == "Paste the hero"
    assert _clean("Google 4.8 (24)") == "Google 4.8 (24)"                     # review counts are not file references


LONG = ("Most of your buyers search Google for an office IT company in their area, so a clear page per area "
        "with real reviews brings calls you are missing today.")


def _plain_file(a):
    _w(a / "dashboard-plain.json", {
        "one_thing": "Put a clear price on a free office check, then get found on Google in your own area first.",
        "topics": [{"topic": "SEO & Google search", "insight": LONG, "do": "Write one page for each area you serve.",
                    "skip": None},
                   {"topic": "Reviews & reputation", "insight": "Your stars are good but few.", "do": "Ask after every job.",
                    "skip": "Do not buy reviews."}],
        "actions": [{"n": 1, "title": "Say what you do in the first line", "do": "Change the big headline on the home page.",
                     "why": "Visitors leave when they cannot tell what you sell.", "who": "Web developer", "when": "This week"},
                    {"n": 2, "title": "Ask for reviews", "do": "Send the review link after every job.",
                     "why": "More reviews win the map results.", "who": "Founder", "when": "Weeks 2–4"}],
        "not_for_you": [{"what": "Famous faces in ads", "why_not": "Only national brands can afford it.",
                         "instead": "Show your own engineers at real sites."}],
        "channels": {"instagram": {"headline": "Instagram will not bring office IT buyers to you yet.",
                                   "why": ["Rivals post there."], "why_not": ["Nobody like you gets leads from it."],
                                   "do": ["Keep the name reserved."], "dont": ["Do not pay for followers."]}},
        "look": {"headline": "Your site looks older and slower than the best rivals.",
                 "changes": [{"now": "Four different fonts", "change_to": "One font everywhere", "why": "It looks tidier."}]},
        "glossary": [{"term": "SEO", "meaning": "Getting found on Google without paying."}]})


def test_dashboard_plain_view(tmp_path):
    a = _audit(tmp_path)
    before = run_dashboard(a)
    html_v2 = (a / "DASHBOARD.html").read_text(encoding="utf-8")
    assert 'class="inshort"' not in html_v2 and 'chip skip">fit 25/100' in html_v2      # fallback: the v2 page as before
    assert "Exact details for your team" not in html_v2
    _plain_file(a)
    r = run_dashboard(a)
    html = (a / "DASHBOARD.html").read_text(encoding="utf-8")
    assert r["sections"] == before["sections"]
    for text in [LONG, "Put a clear price on a free office check, then get found on Google in your own area first.",
                 "Write one page for each area you serve.", "Do not buy reviews.", "Say what you do in the first line",
                 "Change the big headline on the home page.", "Visitors leave when they cannot tell what you sell.",
                 "Web developer · This week", "Famous faces in ads", "Only national brands can afford it.",
                 "Show your own engineers at real sites.", "Instagram will not bring office IT buyers to you yet.",
                 "Why not / watch out", "Nobody like you gets leads from it.", "Do not pay for followers.", "The numbers",
                 "Your site looks older and slower than the best rivals.", "One font everywhere", "It looks tidier.",
                 "Getting found on Google without paying."]:
        assert text in html, text
    # no fit numbers in the plain view
    assert "/100" not in html and "chip skip" not in html and not re.search(r"\bfit \d", html)
    assert "Put a priced offer" not in html                                                 # one_thing replaces the quote
    assert html.count("<summary>Exact details for your team</summary>") == 3 + 3            # top 5 (3 here) + plan
    assert "<summary>Detailed to-do list for your team</summary>" in html
    assert "<summary>Detailed change list for your team</summary>" in html
    d = build_dashboard_data(a)
    assert d["plain"] and d["all_actions"][0]["p"]["title"] == "Say what you do in the first line"
    assert next(t for t in d["topics"] if t["topic"] == "SEO & Google search")["p"]["skip"] == ""
