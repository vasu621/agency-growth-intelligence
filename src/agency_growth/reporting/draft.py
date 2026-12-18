"""S9 draft: FINAL-brand-growth-audit.md with every heading, header line and data table filled in by Python.

The orchestrator then only writes the parts marked <!-- WRITE: ... --> (summary, diagnosis, readings of the tables).
Copying tables by hand was most of the S9 time; this keeps them exact and leaves the judgement to the agent.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

WRITE = "<!-- WRITE: {} -->"
MARK = "<!-- WRITE:"


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return ""


def _json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def section(md: str, title: str) -> str:
    """Text under the first heading whose text matches `title` (regex), up to the next heading of the same or higher level."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^(#+)\s+(.*)", line)
        if m and re.search(title, m.group(2), re.I):
            level, out = len(m.group(1)), []
            for nxt in lines[i + 1:]:
                h = re.match(r"^(#+)\s", nxt)
                if h and len(h.group(1)) <= level:
                    break
                out.append(nxt)
            return "\n".join(out).strip()
    return ""


def first_table(text: str) -> str:
    """The first markdown table in `text` (header, separator and rows)."""
    block, started = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            block.append(line.rstrip())
            started = True
        elif started:
            break
    return "\n".join(block) if len(block) >= 2 else ""


def _cell(v) -> str:
    return str(v if v not in (None, "") else "–").replace("|", "\\|").replace("\n", " ")


def _table(head: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _names(audit: Path) -> dict[str, str]:
    comp = _json(audit / "competitors.json") or {}
    return {c.get("slug"): c.get("name") or c.get("slug") for c in comp.get("competitors", [])}


def _client_name(audit: Path, meta: dict) -> str:
    m = re.search(r"^#\s+(?:Brand profile[:\s·-]*)?(.+)$", _read(audit / "01-brand-profile.md"), re.M)
    if m and len(m.group(1)) < 60:
        return m.group(1).strip()
    return (meta.get("brand_slug") or "the brand").replace("-", " ").title()


def _verdict(audit: Path) -> str:
    m = re.search(r"Verdict:\s*\**\s*([A-Za-z ]+?)\s*\**\s*$", _read(audit / "12-evidence-check.md"), re.M)
    return m.group(1).strip() if m else "{Ready / Ready with caveats / Not ready}"


def _presence(audit: Path) -> str:
    pres = _json(audit / "research" / "_client" / "presence.json") or {}
    rows = [[i.get("channel"), i.get("present"), i.get("size"), i.get("activity"), i.get("evidence") or i.get("url")]
            for i in pres.get("items", []) if i.get("present") != "no"]
    missing = [i.get("channel") for i in pres.get("items", []) if i.get("present") == "no"]
    out = _table(["Channel", "Present", "Size", "Activity", "Evidence"], rows) if rows else ""
    if missing:
        out += "\n\nNot present: " + ", ".join(missing) + "."
    return out


def _scorecard_client(audit: Path) -> str:
    sc = _json(audit / "08b-channel-scorecard.json") or {}
    names = {b["slug"]: b["name"] for b in sc.get("brands", [])}
    rows = []
    for r in sc.get("rows", []):
        best = r.get("best")
        top = f"{names.get(best, best)} ({r.get('best_score')})" if best else "nobody uses"
        rows.append([r.get("name"), r.get("client"), top, r.get("gap")])
    return _table(["Channel", "You (0–10)", "Best competitor (0–10)", "Gap"], rows) if rows else ""


def _screens(audit: Path) -> str:
    sc = _json(audit / "08b-channel-scorecard.json") or {}
    names = {b["slug"]: b["name"] for b in sc.get("brands", [])} | _names(audit)
    row = next((r for r in sc.get("rows", []) if r.get("id") == "brand_identity"), {})
    ranked = sorted(((c.get("score") or 0, s) for s, c in (row.get("cells") or {}).items() if s != "_client"), reverse=True)
    out = []
    for slug in ["_client"] + [s for _, s in ranked[:2]]:
        img = audit / "research" / slug / "brand-mobile.jpg"
        if img.is_file():
            label = "Your website" if slug == "_client" else names.get(slug, slug)
            out.append(f"![{label} (mobile)](research/{slug}/brand-mobile.jpg)")
    return "\n".join(out)


def _what_to_change(audit: Path, fname: str) -> str:
    return first_table(section(_read(audit / fname), r"What to change for the client"))


def _competitors(audit: Path) -> str:
    comp = _json(audit / "competitors.json") or {}
    rows = [[c.get("name"), c.get("group"), c.get("url"), c.get("growth_signal"), c.get("why")]
            for c in comp.get("competitors", [])]
    return _table(["Brand", "Group", "Website", "Growth signal", "Why chosen"], rows) if rows else ""


def _files(audit: Path) -> str:
    files = sorted(p.name for p in audit.iterdir() if p.is_file() and p.suffix in (".md", ".json", ".xlsx", ".html")
                   and not p.name.startswith("FINAL"))
    return "\n".join(f"- [{f}]({f})" for f in files)


def build_draft(audit: Path) -> str:
    meta = _json(audit / "audit.json") or {}
    scores = _json(audit / "09-strategy-scores.json") or {}
    budget = scores.get("monthly_budget_inr")
    name = _client_name(audit, meta)
    m08, m09 = _read(audit / "08-competitor-matrix.md"), _read(audit / "09-strategy-prioritization.md")
    m09b, m11 = _read(audit / "09b-action-plan.md"), _read(audit / "11-90-day-growth-roadmap.md")
    m12 = _read(audit / "12-evidence-check.md")
    n = len(_names(audit))
    w = WRITE.format

    parts = [
        f"# Brand Growth Audit: {name}",
        "> " + w("one sentence: the single most important thing to do in the next 90 days, and why"),
        f"Audit ID {meta.get('audit_id', '')} · {date.today().isoformat()} · {meta.get('brand_url', '')} · "
        f"objective: {scores.get('objective') or 'to confirm'} · budget: "
        f"{'₹' + format(budget, ',') + '/month' if budget else 'scenarios (none given)'}\n"
        f"Evidence verdict: **{_verdict(audit)}** (see section 21)",
        f"**How to read the scores.** Every channel and element score is on a 0–10 scale. 10 = as good as the best brand in "
        f"this set of {n + 1} ({name} + {n} comparables). Scores compare brands inside this set; they are not absolute grades.",
        "## 1. Executive summary\n" + w("where the brand is today (3 bullets with 08b scores), what worked for comparable "
                                      "brands (3 bullets from 07b/07), what we recommend (Start / Do more / Fix / Keep / "
                                      "Stop, one line each, then HIGH levers with fit), expected day-90 outcome (estimate)"),
        "## 2. Where your brand stands today\n" + _presence(audit) + "\n\n" + _scorecard_client(audit) + "\n\n"
        + w("3 lines: strongest channel, weakest, biggest gap vs the best fitting competitor"),
        "## 3. Brand diagnosis\n" + w("products, price band, audience, business model, value proposition, marketing stack, "
                                     "social presence, strengths / weaknesses table (from 01)"),
        "## 4. Look & feel and website\n" + _screens(audit) + "\n\n"
        + w("fonts, colours, headlines, first screen, popups, mobile speed, trust markers vs the best competitors (from 04b)")
        + "\n\n### What to change\n" + _what_to_change(audit, "04b-brand-and-website.md"),
        "## 5. Search and SEO\n" + w("who ranks first, on-page score, blog, reviews, Google Business; brands strong on "
                                    "search but weak on social and the reverse (from 05b)")
        + "\n\n### What to change\n" + _what_to_change(audit, "05b-search-and-seo.md"),
        "## 6. Market analysis\n" + w("category size and growth signals, demand drivers, seasonality, channel landscape, "
                                      "white space (from 02)"),
        "## 7. Competitor intelligence\n" + _competitors(audit) + "\n\n"
        + w("4–6 notes on what the best brands do differently; presence-map summary (03b)"),
        "## 8. Competitor comparison matrix\n" + first_table(section(m08, r"^Matrix$")) + "\n\n"
        + first_table(_read(audit / "08b-channel-scorecard.md")) + "\n\n"
        + w("3 bullets: table stakes, what the fastest growers do that others don't, white space"),
        "## 9. What worked for each competitor and why\n" + first_table(_read(audit / "07b-growth-engines.md")) + "\n\n"
        + w("2–3 lines: which engines fit the client and which do not, and why"),
        "## 10. Social media analysis\n" + w("Meta table client vs comparables (research/*/meta-insights.md), formats, "
                                             "cadence, what to copy (from 04)"),
        "## 11. How comparable brands got their social growth\n" + w("growth stories and the 2–3 replicable playbooks "
                                                                    "with 30-day tests (from 07)"),
        "## 12. Influencer strategy\n" + w("tier mix, competitor creator patterns, top 10 shortlist, brief, budget "
                                           "(estimate), usage rights, disclosure (from 06)"),
        "## 13. AI content and production strategy\n" + w("shoot vs AI vs creators, monthly volume, 3–5 concepts "
                                                          "with hooks (from 10)"),
        "## 14. Performance marketing strategy\n" + w("competitor ad activity, Meta and Google structure, testing "
                                                      "cadence, landing fixes, benchmarks (estimate) (from 05)"),
        "## 15. What's lacking and what to do\n" + first_table(section(m09b, r"^What's lacking")) + "\n\n"
        + w("Start / Do more / Fix / Keep / Stop: 2–4 lines each from 09b")
        + "\n\n### Master list: everything to change\n" + first_table(section(m09b, r"^Master list")),
        "## 16. Recommended growth opportunities\n" + w("every HIGH and MEDIUM lever: reason, execution steps, "
                                                       "resources, success criteria (from 09)"),
        "## 17. Priority scoring and justification\n" + first_table(m09) + "\n\n"
        + w("2–3 lines on why the top levers won and why capped levers are tests"),
        "## 18. Budget allocation scenarios\n" + first_table(section(m09, r"Budget allocation")) + "\n\n"
        "Estimate. " + w("one line on the split rule"),
        "## 19. 30/60/90-day execution roadmap\n" + w("per phase: goals, key actions with owners, deliverables, "
                                                      "go/no-go checkpoint (from 11)"),
        "## 20. KPIs and measurement framework\n" + first_table(section(m11, r"^KPI")) + "\n\n"
        + w("tracking setup (pixel/CAPI, UTMs, GA4 events, creator codes) and the weekly review"),
        "## 21. Evidence and confidence\n" + f"Verdict: **{_verdict(audit)}**\n\n" + first_table(section(m12, r"^Totals"))
        + "\n\n### Weakest assumptions\n" + (section(m12, r"^Weakest assumptions") or w("3 weakest assumptions and how to "
                                                                                          "validate each in week 1")),
        "## 22. Appendix\n### Audit files\n" + _files(audit) + "\n\n### Comparable brands\n" + _competitors(audit) + "\n\n"
        + w("method notes and what could not be researched and why"),
    ]
    return "\n\n".join(p.strip() for p in parts) + "\n"


def run_draft(audit: Path, force: bool = False) -> dict:
    out = audit / "FINAL-brand-growth-audit.md"
    if out.is_file() and not force:
        text = out.read_text(encoding="utf-8")
        return {"file": str(out), "created": False, "to_write": text.count(MARK)}
    text = build_draft(audit)
    out.write_text(text, encoding="utf-8")
    return {"file": str(out), "created": True, "to_write": text.count(MARK)}
