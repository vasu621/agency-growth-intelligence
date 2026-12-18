import json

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
             "change": "New H1 " + "word " * 60, "group": "Fix", "effort": "S", "impact": "H",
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
                 {"id": "website_experience", "cells": {"_client": {"score": 4}, "alpha": {"score": 9}, "beta": {"score": 6}}}]})
    for slug, items in {"_client": [("website", "yes"), ("facebook", "no"), ("justdial", "yes"), ("tiktok", "no")],
                        "alpha": [("website", "yes"), ("facebook", "yes"), ("tiktok", "no")]}.items():
        _w(a / "research" / slug / "presence.json", {"items": [{"channel": c, "group": "x", "present": p} for c, p in items]})
        (a / "research" / slug / "brand-mobile.jpg").write_bytes(JPEG)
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
    _w(a / "09-strategy-scores.computed.json", {"monthly_budget_inr": None, "budget_scenarios": [
        {"monthly_budget": 100000, "reserve": 5000, "lines": [{"id": "L09", "name": "Google ads", "amount": 21800}]},
        {"monthly_budget": 300000, "reserve": 15000, "lines": [{"id": "L09", "name": "Google ads", "amount": 65300}]}]})
    _w(a / "12-evidence-check.md", "# Evidence check\n\n**Verdict: Ready with caveats**\n\n### Weakest assumptions\n"
       "1. **Review counts were read once.** Week 1: screenshot both profiles.\n")
    _w(a / "FINAL-brand-growth-audit.xlsx", "x")
    return a


def test_dashboard_full(tmp_path):
    a = _audit(tmp_path)
    r = run_dashboard(a)
    html = (a / "DASHBOARD.html").read_text(encoding="utf-8")
    assert r["sections"] == ["compare", "actions", "worked", "presence", "keep-stop", "plan", "budget", "confirm", "look"]
    for text in ["Acme", "3.4", "Needs a lot of work", "Put a priced offer on a faster website.", "How you compare",
                 "Best similar brand: <strong>Alpha Co</strong>", "What to do first", "This week", "Weeks 2–4", "Week 5 onwards",
                 "Show more", "Who: <b>Web developer</b>", "What worked for similar brands", "Fits you: Yes",
                 "Gamma Group", "Where you show up", "Justdial", "Keep doing", "Floating WhatsApp button", "Celebrity",
                 "Your 90-day plan", "First 30 days", "Days 31–60", "Measure in week 1", "≥ 25", "Budget", "₹21.8k",
                 "₹3L a month",
                 "Ready with caveats", "Prices", "Review counts were read once", "Look and feel", "data:image/jpeg;base64,",
                 'href="FINAL-brand-growth-audit.xlsx"', "How to read the scores"]:
        assert text in html, text
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html     # text from files is escaped
    assert "fits_client" not in html and "[04b" not in html and "§" not in html and "Verified:" not in html
    assert "TikTok" not in html and "tiktok" not in html.lower()                       # nobody uses it: row dropped
    data = json.loads((a / "dashboard-data.json").read_text(encoding="utf-8"))
    assert data["overall"] == 3.4 and all("img" not in x for x in data["looks"])
    assert data["looks"][0]["client"] and data["looks"][1]["name"] == "Alpha Co"


def test_dashboard_missing_files(tmp_path):
    a = tmp_path / "empty" / "2026-12-18-0900"
    a.mkdir(parents=True)
    r = run_dashboard(a)
    html = (a / "DASHBOARD.html").read_text(encoding="utf-8")
    assert r["sections"] == [] and "How to read the scores" in html and "How you compare" not in html


def test_dashboard_partial(tmp_path):
    a = _audit(tmp_path)
    for f in ["00-at-a-glance.json", "09-strategy-scores.computed.json", "12-evidence-check.md", "08b-channel-scorecard.json"]:
        (a / f).unlink()
    d = build_dashboard_data(a)
    assert d["topics"] == [] and d["budget"] == {} and d["evidence"]["confirm"]
    assert [i["title"] for g in d["actions"] for i in g["items"]] == []     # no master table in this 09b
    assert d["keep"] and d["presence"]["brands"][0]["client"]
    run_dashboard(a)


def test_week_buckets_and_clean():
    assert [_bucket(w) for w in ["1", "1–2", "2–4", "3-8", "5", "13+", "M", ""]] == [0, 0, 1, 1, 2, 2, 2, 2]
    assert _clean("Paste the 10 §8.1 hero (09b #8, #24) [04b, 10] (Verified: https://x)") == "Paste the hero"
