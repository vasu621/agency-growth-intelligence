"""00-at-a-glance.md: one page for the client: broad-topic scores (0-10), the top 15 actions and what worked for
brands like theirs. Built by Python from 08b-channel-scorecard.json, 07b-growth-engines.json and the master list in
09b-action-plan.md, so every number traces back to a scored, evidenced row.

Broad topic score = weighted average of the 0-10 channel rows in that topic. Weights depend on the business type
(B2B / services vs consumer), read from the client's growth engine in 07b: e.g. LinkedIn counts more than Instagram
for B2B. Rows nobody in the set uses (0 everywhere) are left out.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from agency_growth.analysis.presence import _json

B2B_ENGINES = {"local_reviews", "linkedin_thought_leadership", "partner_ecosystem", "case_studies_proof",
               "directories_listings", "outbound_sales", "events_tenders"}

# (topic, consumer weights, b2b weights)
TOPICS = [
    ("Brand & look", {"brand_identity": 1}, {"brand_identity": 1}),
    ("Website", {"website_experience": 1}, {"website_experience": 1}),
    ("Offer & proof", {"offer_proof": 1}, {"offer_proof": 1}),
    ("SEO & Google search", {"seo": 1, "google_presence": 1}, {"seo": 1, "google_presence": 1}),
    ("Reviews & reputation", {"reputation": 1}, {"reputation": 1}),
    ("Social media", {"instagram": 3, "facebook": 1, "youtube": 1, "linkedin": 0.5},
     {"linkedin": 3, "youtube": 1, "instagram": 0.5, "facebook": 0.5}),
    ("Paid ads", {"meta_ads": 2, "google_ads": 1}, {"google_ads": 2, "meta_ads": 1}),
    ("Creators & UGC", {"creators_ugc": 1}, {"creators_ugc": 1}),
    ("Marketplaces & directories", {"marketplaces": 1, "quick_commerce": 1}, {"marketplaces": 1}),
    ("Retention & partnerships", {"retention": 1, "pr_community": 1, "offline": 1},
     {"retention": 1, "pr_community": 1, "offline": 0.5}),
]
# topics that count less in the overall score for B2B (consumer levers)
B2B_OVERALL_WEIGHT = {"Creators & UGC": 0.5}
ENGINE_NAMES = {
    "search_seo": "SEO-led", "instagram_content": "Instagram-led", "creators": "creator-led", "celebrity": "celebrity-led",
    "performance_ads": "ads-led", "marketplace": "marketplace-led", "quick_commerce": "quick-commerce-led",
    "offline_retail": "store-led", "community_pr_drops": "community / PR-led", "ai_content": "AI-content-led",
    "offers_discounts": "offer-led", "local_reviews": "Google reviews + local pages", "linkedin_thought_leadership":
    "LinkedIn thought leadership", "partner_ecosystem": "partner programmes (OEM)", "case_studies_proof":
    "case studies and proof", "directories_listings": "directory listings", "outbound_sales": "sales team / outbound",
    "events_tenders": "events and tenders"}


def _short(text: str | None, n: int = 120) -> str:
    t = re.sub(r"\s*\((Verified|Reported|Inferred|Not found)[^)]*\)", "", text or "").strip()
    t = t.replace("|", "/").replace("\n", " ")
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def business_type(engines: dict) -> str:
    client = next((b for b in engines.get("brands", []) if b.get("slug") == "_client"), {})
    eng = [client.get("primary")] + list(client.get("secondary") or [])
    return "b2b" if any(e in B2B_ENGINES for e in eng if e) else "consumer"


def _topic_score(cells: dict, weights: dict, used: set) -> float | None:
    num = den = 0.0
    for row, w in weights.items():
        c = cells.get(row)
        if row in used and c is not None:
            num, den = num + w * c, den + w
    return round(num / den, 1) if den else None


def topic_scores(sc: dict, kind: str) -> list[dict]:
    rows = {r["id"]: r for r in sc.get("rows", [])}
    used = {rid for rid, r in rows.items() if r.get("cells") and r.get("best") is not None}  # drop "nobody uses"
    exclude = set(sc.get("benchmark_excludes") or [])
    brands = [b["slug"] for b in sc.get("brands", [])]
    names = {b["slug"]: b["name"] for b in sc.get("brands", [])}
    per_brand = {s: {rid: (r["cells"].get(s) or {}).get("score") for rid, r in rows.items()} for s in brands}
    out = []
    for topic, cw, bw in TOPICS:
        w = bw if kind == "b2b" else cw
        if not any(r in used for r in w):
            continue
        scores = {s: _topic_score(per_brand[s], w, used) for s in brands}
        pool = {s: v for s, v in scores.items() if s != "_client" and s not in exclude and v is not None}
        best = max(pool, key=pool.get) if pool else None
        client = scores.get("_client")
        # reason: the client's row in this topic with the biggest weighted gap
        cand = [(w[r] * ((rows[r].get("gap") or 0)), r) for r in w if r in used and rows[r]["cells"].get("_client")]
        why_row = max(cand)[1] if cand else None
        why = _short(rows[why_row]["cells"]["_client"].get("reason"), 110) if why_row else "not scored"
        out.append({"topic": topic, "client": client, "best": names.get(best, best) if best else None,
                    "best_score": pool.get(best) if best else None,
                    "gap": round(pool[best] - client, 1) if (best and client is not None) else None,
                    "why": why, "rows": [r for r in w if r in used]})
    return out


def overall(topics: list[dict], kind: str) -> float | None:
    num = den = 0.0
    for t in topics:
        if t["client"] is None:
            continue
        w = B2B_OVERALL_WEIGHT.get(t["topic"], 1) if kind == "b2b" else 1
        num, den = num + w * t["client"], den + w
    return round(num / den, 1) if den else None


def _master(audit: Path) -> list[dict]:
    from agency_growth.reporting.excel import _md_table

    p = audit / "09b-action-plan.md"
    if not p.is_file():
        return []
    text = p.read_text(encoding="utf-8")
    part = text.split("## Master list", 1)[1] if "## Master list" in text else text
    rows = _md_table(part, "change to")
    if len(rows) < 2:
        return []
    head = [h.lower() for h in rows[0]]

    def col(*keys):
        return next((i for i, h in enumerate(head) if any(k in h for k in keys)), None)

    ix = {"area": col("area"), "element": col("element"), "now": col("score now", "score"),
          "best": col("best competitor"), "change": col("change to"), "group": col("group"),
          "effort": col("effort"), "impact": col("impact"), "owner": col("owner"), "week": col("week")}
    return [{k: (r[i].strip() if i is not None and i < len(r) else "") for k, i in ix.items()} for r in rows[1:]]


def worked(engines: dict, names: dict) -> tuple[list[dict], list[dict]]:
    fit, other = [], []
    order = {"yes": 0, "test": 1}
    for b in engines.get("brands", []):
        if b.get("slug") == "_client":
            continue
        ev = (b.get("evidence") or [{}])[0]
        item = {"brand": names.get(b["slug"], b["slug"]), "engine": ENGINE_NAMES.get(b.get("primary"), b.get("primary")),
                "also": ", ".join(ENGINE_NAMES.get(x, x) for x in (b.get("secondary") or [])[:2]),
                "proof": _short(ev.get("observation"), 130), "why": _short(b.get("why_it_works"), 150),
                "lesson": _short(b.get("lesson_for_client"), 150), "fits": b.get("fits_client"),
                "weak": ", ".join(ENGINE_NAMES.get(x, x) for x in (b.get("weak_channels") or [])[:3])}
        (fit if b.get("fits_client") in order else other).append(item)
    fit.sort(key=lambda x: order.get(x["fits"], 9))
    return fit, other


def build(audit: Path, top: int = 15) -> dict:
    sc = _json(audit / "08b-channel-scorecard.json") or {}
    eng = _json(audit / "07b-growth-engines.json") or {}
    meta = _json(audit / "audit.json") or {}
    comp = _json(audit / "competitors.json") or {}
    names = {c["slug"]: c.get("name", c["slug"]) for c in comp.get("competitors", [])}
    kind = business_type(eng)
    topics = topic_scores(sc, kind)
    actions = _master(audit)[:top]
    fit, other = worked(eng, names)
    client = next((b for b in eng.get("brands", []) if b.get("slug") == "_client"), {})
    name = meta.get("brand_name") or (meta.get("brand_slug") or "brand").replace("-", " ").title()
    return {"brand": meta.get("brand_slug"), "name": name, "url": meta.get("brand_url"), "audit_id": meta.get("audit_id"),
            "business_type": kind, "overall": overall(topics, kind), "topics": topics, "actions": actions,
            "worked_fit": fit, "worked_other": other,
            "client_engine": ENGINE_NAMES.get(client.get("primary"), client.get("primary")) if client else None}


def markdown(s: dict) -> str:
    kind = "B2B / services" if s["business_type"] == "b2b" else "consumer"
    L = ["## At a glance", "",
         f"**{s['name']}: overall {s['overall'] if s['overall'] is not None else '–'} / 10** · scored as a {kind} "
         f"brand against the competitors whose growth model fits it. Every score is 0–10 "
         "(10 = as good as the best brand in the set); details in 08b-channel-scorecard.md.", "",
         "### Scores by topic", "", "| Topic | Score /10 | Best competitor | Their score | Gap | Main reason |",
         "|---|---|---|---|---|---|"]
    for t in s["topics"]:
        c = "–" if t["client"] is None else f"{t['client']:g}"
        g = "–" if t["gap"] is None else (f"+{t['gap']:g}" if t["gap"] > 0 else "you lead" if t["gap"] < 0 else "even")
        bs = "–" if t["best_score"] is None else f"{t['best_score']:g}"
        L.append(f"| {t['topic']} | **{c}** | {t['best'] or '–'} | {bs} | {g} | {t['why']} |")
    if s["actions"]:
        L += ["", f"### Top {len(s['actions'])} actions (sorted by impact ÷ effort; all rows and full wording in the "
              "master list, section 15 and the Excel tab \"What to change\")", "",
              "| # | Area | Do this | Exactly | Now → best | Group | Week |", "|---|---|---|---|---|---|---|"]
        for i, a in enumerate(s["actions"], 1):
            elem = re.sub(r"\s*\[[^\]]*\]", "", a["element"])          # drop source refs like [04b, 10]
            L.append(f"| {i} | {a['area']} | {_short(elem, 60)} | {_short(a['change'], 300)} | "
                     f"{a['now']} → {a['best']} | {a['group']} | {a['week']} |")
    if s["worked_fit"]:
        L += ["", "### What worked for brands like yours", "",
              "| Brand | How it grows | Proof | Why it works | Lesson for you | Fits you |", "|---|---|---|---|---|---|"]
        for w in s["worked_fit"]:
            how = w["engine"] + (f" (+ {w['also']})" if w["also"] else "")
            L.append(f"| {w['brand']} | {how} | {w['proof']} | {w['why']} | {w['lesson']} | {w['fits']} |")
    if s["worked_other"]:
        L += ["", "Strong brands whose model does not fit you today: " + "; ".join(
            f"{w['brand']} ({w['engine']})" for w in s["worked_other"]) + "."]
    if s.get("client_engine"):
        L += ["", f"Your main growth engine today: {s['client_engine']}."]
    return "\n".join(L) + "\n"


START, END = "<!-- at-a-glance:start -->", "<!-- at-a-glance:end -->"


def inject(final_md: str, block: str) -> str:
    """Put the At a glance block right before section 1 (or replace the previous one)."""
    block = f"{START}\n{block}{END}\n"
    if START in final_md and END in final_md:
        a, rest = final_md.split(START, 1)
        return a + block + "\n" + rest.split(END, 1)[1].lstrip("\n")
    m = re.search(r"^## 1\.", final_md, re.M) or re.search(r"^## ", final_md, re.M)
    return final_md[: m.start()] + block + "\n" + final_md[m.start():] if m else final_md + "\n" + block


def run_summary(audit: Path) -> dict:
    s = build(audit)
    md = markdown(s)
    (audit / "00-at-a-glance.md").write_text(f"# {s['name']}: at a glance\n\n" + md.split("\n", 1)[1].lstrip(),
                                             encoding="utf-8")
    (audit / "00-at-a-glance.json").write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    final = audit / "FINAL-brand-growth-audit.md"
    if final.is_file():
        final.write_text(inject(final.read_text(encoding="utf-8"), md), encoding="utf-8")
    return {"file": str(audit / "00-at-a-glance.md"), "overall": s["overall"], "business_type": s["business_type"],
            "topics": len(s["topics"]), "actions": len(s["actions"]), "worked_fit": len(s["worked_fit"])}
