"""Channel scorecard: 18 channels x brands, 0-10, best brand per row and the client's gap.

Automatic scores come from the collected data (rubrics in references/scorecard-rubrics.md); an analyst rating in
research/<slug>/ratings-*.json replaces the automatic value (it carries a reason and evidence). Rows nobody could
score stay blank. When 09-strategy-scores.computed.json exists, "what's lacking" is ranked by gap x lever fit.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from pydantic import ValidationError

from agency_growth.analysis.presence import _json, _load
from agency_growth.models.brand import ROWS, BrandIdentity, PresenceMap, RatingFile, SeoReport
from agency_growth.models.levers import LeverFile

ROW_NAMES = {"brand_identity": "Brand identity (look & feel)", "website_experience": "Website experience",
             "offer_proof": "Offer & proof",
             "seo": "SEO", "google_presence": "Google presence", "reputation": "Reviews & reputation",
             "instagram": "Instagram", "facebook": "Facebook", "meta_ads": "Meta ads", "google_ads": "Google ads",
             "creators_ugc": "Creators & UGC", "youtube": "YouTube", "linkedin": "LinkedIn",
             "marketplaces": "Marketplaces / directories",
             "quick_commerce": "Quick commerce", "retention": "Retention / WhatsApp", "pr_community": "PR & community",
             "offline": "Offline stores"}
ROW_LEVERS = {"brand_identity": ["L17"], "website_experience": ["L16"], "offer_proof": ["L15", "L03"], "seo": ["L10"],
              "google_presence": ["L10", "L09"],
              "reputation": ["L03"], "instagram": ["L07", "L04"], "facebook": ["L08"], "meta_ads": ["L08"],
              "google_ads": ["L09"], "creators_ugc": ["L01", "L03"], "youtube": ["L07"], "linkedin": ["L06", "L15"],
              "marketplaces": ["L11"],
              "quick_commerce": ["L11"], "retention": ["L12"], "pr_community": ["L13"], "offline": ["L14"]}
USE_SCORE = {"heavy": 4.0, "some": 2.5, "none": 0.5}


def _band(x, steps) -> float | None:
    """steps: [(threshold, score), ...] descending thresholds; first threshold x reaches wins."""
    if x is None:
        return None
    for th, sc in steps:
        if x >= th:
            return sc
    return steps[-1][1] if steps else None


def _avg(xs) -> float | None:
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def _rel_log(x, best) -> float | None:
    if not x or not best:
        return None
    return round(max(0.5, min(5.0, 5 * math.log10(max(x, 10)) / math.log10(max(best, 10)))), 1)


def lever_uses(d: Path) -> dict[str, str]:
    out = {}
    for f in d.glob("levers-*.json"):
        try:
            lf = LeverFile(**json.loads(f.read_text(encoding="utf-8")))
        except (ValidationError, json.JSONDecodeError, TypeError):
            continue
        out.update({k: v.use for k, v in lf.levers.items()})
    return out


def facts(d: Path) -> dict:
    """Raw numbers per brand used by the automatic rubric."""
    f: dict = {"uses": lever_uses(d)}
    sg = _json(d / "social-growth.json") or {}
    ig = _json(d / "instagram.json") or {}
    f["ig_followers"] = (ig.get("profile") or {}).get("followers") or sg.get("followers")
    f["ig_ppw"], f["ig_er"] = sg.get("posts_per_week"), sg.get("engagement_rate_pct")
    f["ig_breakouts"] = len(sg.get("breakouts") or [])
    fb = _json(d / "facebook.json") or {}
    f["fb_followers"] = fb.get("followers") or fb.get("likes")
    f["fb_dead"] = fb.get("available") is False and "not available" in (fb.get("error") or "")
    meta = _json(d / "ads-meta.summary.json")
    if meta is not None:
        f["meta_active"] = meta.get("total_active") or 0
        read = meta.get("ads_read") or 0
        f["meta_long_share"] = (meta.get("long_runners") or 0) / read if read else None
        f["meta_creator_share"] = (meta.get("creator_partnership_ads") or 0) / read if read else None
    g = _json(d / "ads-google.json")
    if g is not None and g.get("available", True):
        f["google_ads"] = g.get("total_active")
    yt = _json(d / "youtube.json") or {}
    if yt.get("available", True) and yt.get("videos"):
        f["yt_median"] = yt.get("median_views")
    seo = _load(d / "seo.json", SeoReport)
    if seo and seo.available:
        f["onpage"], f["blog_posts"], f["blog_latest"] = seo.onpage_score, seo.blog_posts, seo.blog_latest
        f["psi"] = seo.pagespeed_mobile
    bi = _load(d / "brand-identity.json", BrandIdentity)
    if bi and bi.available:
        f["lcp"], f["popups"] = bi.mobile_lcp_seconds, bi.popups_on_load
    web = _json(d / "website.json") or {}
    st = web.get("stack") or {}
    f["trust"] = sum(bool(x) for x in [st.get("reviews"), st.get("chat"), "cod" in (st.get("payments") or []),
                                         web.get("rating")])
    pm = _load(d / "presence-extra.json", PresenceMap)
    if pm:
        qc = [i for i in pm.items if i.group == "quick_commerce" or i.channel in ("blinkit", "zepto", "swiggy_instamart")]
        mk = [i for i in pm.items if i.group == "marketplace"]
        f["qc_present"] = sum(i.present == "yes" for i in qc) if qc else None
        f["mk_present"] = sum(i.present == "yes" for i in mk) if mk else None
    return f


def auto_scores(fx: dict[str, dict]) -> dict[str, dict[str, tuple[float, str]]]:
    best_ig = max((f.get("ig_followers") or 0 for f in fx.values()), default=0)
    best_fb = max((f.get("fb_followers") or 0 for f in fx.values()), default=0)
    best_yt = max((f.get("yt_median") or 0 for f in fx.values()), default=0)
    out: dict[str, dict[str, tuple[float, str]]] = {}
    for slug, f in fx.items():
        s: dict[str, tuple[float, str]] = {}
        u = f["uses"]

        def lever(row, lids, why, u=u, s=s):
            vals = [USE_SCORE[u[x]] for x in lids if u.get(x) in USE_SCORE]
            if vals:
                s[row] = (round(sum(vals) / len(vals), 1), why + " (" + ", ".join(f"{x} {u[x]}" for x in lids if x in u) + ")")

        # website experience: mobile LCP on slow 4G (or PageSpeed), popups, trust markers
        speed = _band(-(f.get("lcp") or 99), [(-6, 5), (-10, 4), (-15, 3), (-25, 2), (-99, 1)]) if f.get("lcp") else \
            _band(f.get("psi"), [(70, 5), (50, 4), (35, 3), (20, 2), (0, 1)])
        if speed is not None:
            sc = speed - (1 if (f.get("popups") or 0) >= 2 else 0) + (0.5 if f.get("trust", 0) >= 3 else 0)
            s["website_experience"] = (max(0.5, min(5, sc)), f"mobile LCP {f.get('lcp')}s slow-4G, popups {f.get('popups')}, "
                                                             f"trust markers {f.get('trust', 0)}/4")
        if f.get("onpage") is not None:
            bp, latest = f.get("blog_posts") or 0, f.get("blog_latest")
            blog = _band(bp, [(1000, 5), (300, 4), (50, 3), (1, 2), (0, 0)])
            if latest and bp:
                from datetime import date
                age = (date.today() - date.fromisoformat(latest)).days
                blog = max(0, blog - (1 if age > 90 else 0) - (1 if age > 365 else 0))
            s["seo"] = (round(0.6 * f["onpage"] / 20 + 0.4 * blog, 1),
                        f"on-page {f['onpage']}/100, blog {bp} posts (newest {latest or 'n/a'})")
        ig = _avg([_rel_log(f.get("ig_followers"), best_ig),
                   _band(f.get("ig_ppw"), [(7, 5), (4, 4), (2, 3), (1, 2), (0, 1)]),
                   min(5, 2 + f["ig_breakouts"]) if f.get("ig_ppw") is not None else None])
        if ig is not None:
            s["instagram"] = (ig, f"{f.get('ig_followers') or '?'} followers, {f.get('ig_ppw') or '?'} posts/week, "
                                  f"{f.get('ig_breakouts', 0)} breakouts in the sample")
        fb = _rel_log(f.get("fb_followers"), best_fb)
        if fb is not None:
            s["facebook"] = (fb, f"{f['fb_followers']:,} followers (relative to the largest in the set)")
        elif f.get("fb_dead"):
            s["facebook"] = (0, "the Facebook page linked from the website is not available (deleted or restricted)")
        if "meta_active" in f:
            m = _band(f["meta_active"], [(300, 4.5), (100, 4), (30, 3), (5, 2), (1, 1), (0, 0)])
            if m and (f.get("meta_long_share") or 0) >= 0.4:
                m = min(5, m + 0.5)
            s["meta_ads"] = (m, f"{f['meta_active']:,} active ads, {round((f.get('meta_long_share') or 0) * 100)}% "
                                f"running 30+ days")
        if f.get("google_ads") is not None:
            s["google_ads"] = (_band(f["google_ads"], [(1000, 5), (200, 4), (50, 3), (1, 2), (0, 0)]),
                               f"~{f['google_ads']:,} ads in Google Transparency")
        if f.get("yt_median"):
            s["youtube"] = (_rel_log(f["yt_median"], best_yt),
                            f"median {f['yt_median']:,.0f} views on recent videos (public counts, include YouTube ad views)")
        lever("creators_ugc", ["L01", "L03"], "creator and UGC use")
        if "creators_ugc" in s and (f.get("meta_creator_share") or 0) >= 0.25:
            sc, why = s["creators_ugc"]
            s["creators_ugc"] = (min(5, sc + 0.5), why + f"; {round(f['meta_creator_share'] * 100)}% of ads are creator ads")
        if f.get("mk_present") is not None:
            s["marketplaces"] = (_band(f["mk_present"], [(4, 5), (3, 4), (2, 3), (1, 2), (0, 0)]),
                                 f"listed on {f['mk_present']} marketplaces")
        else:
            lever("marketplaces", ["L11"], "marketplace use")
        if f.get("qc_present") is not None:
            s["quick_commerce"] = (_band(f["qc_present"], [(2, 4), (1, 3), (0, 0)]), f"on {f['qc_present']} quick-commerce apps")
        lever("retention", ["L12"], "retention / WhatsApp")
        lever("pr_community", ["L13"], "PR / community")
        lever("offline", ["L14"], "offline stores")
        out[slug] = s
    return out


def ratings(d: Path) -> dict[str, tuple[float, str, str]]:
    out = {}
    for f in sorted(d.glob("ratings-*.json")):
        try:
            rf = RatingFile(**json.loads(f.read_text(encoding="utf-8")))
        except (ValidationError, json.JSONDecodeError, TypeError):
            continue
        out.update({k: (r.score, r.reason, r.evidence) for k, r in rf.ratings.items()})
    return out


def lever_fit(audit: Path) -> dict[str, float]:
    comp = _json(audit / "09-strategy-scores.computed.json") or {}
    return {x["id"]: x.get("fit") for x in comp.get("levers", comp.get("strategies", [])) if "id" in x}


def build(audit: Path) -> dict:
    comp = _json(audit / "competitors.json") or {}
    slugs = ["_client"] + [c["slug"] for c in comp.get("competitors", [])]
    names = {"_client": "Client"} | {c["slug"]: c.get("name", c["slug"]) for c in comp.get("competitors", [])}
    dirs = {s: audit / "research" / s for s in slugs if (audit / "research" / s).is_dir()}
    auto = auto_scores({s: facts(d) for s, d in dirs.items()})
    fits = lever_fit(audit)
    # benchmark only against competitors whose growth engine fits the client (07b fits_client yes / test)
    eng = _json(audit / "07b-growth-engines.json") or {}
    nofit = {b.get("slug") for b in eng.get("brands", []) if b.get("fits_client") == "no"}
    rows = []
    for row in ROWS:
        cells = {}
        for s, d in dirs.items():
            r = ratings(d).get(row)
            if r:
                cells[s] = {"score": r[0], "source": "analyst", "reason": r[1], "evidence": r[2]}
            elif row in auto.get(s, {}) and auto[s][row][0] is not None:
                # rubric bands are written on a 0-5 base; shown and compared on 0-10
                cells[s] = {"score": round(auto[s][row][0] * 2, 1), "source": "auto", "reason": auto[s][row][1]}
        scored = {s: c["score"] for s, c in cells.items()}
        comp_scores = {s: v for s, v in scored.items() if s != "_client"}
        pool = {s: v for s, v in comp_scores.items() if s not in nofit} or comp_scores
        best = max(pool, key=pool.get) if pool else None
        top_any = max(comp_scores, key=comp_scores.get) if comp_scores else None
        if best and not comp_scores[best]:
            best = None                     # no competitor uses this channel: not a gap, not a "keep"
        client = scored.get("_client")
        gap = round(comp_scores[best] - client, 1) if (best and client is not None) else None
        fit = max((fits.get(x) or 0 for x in ROW_LEVERS[row]), default=0) or None
        rows.append({"id": row, "name": ROW_NAMES[row], "levers": ROW_LEVERS[row], "cells": cells, "best": best,
                     "best_score": comp_scores.get(best) if best else None, "client": client, "gap": gap,
                     "top_overall": top_any if top_any != best else None,
                     "lever_fit": fit, "priority": round(gap * (fit / 100 if fit else 1), 2) if gap and gap > 0 else 0})
    lacking = sorted([r for r in rows if r["gap"] and r["gap"] > 0], key=lambda r: -r["priority"])
    leads = [r for r in rows if r["gap"] is not None and r["gap"] <= 0]
    return {"brands": [{"slug": s, "name": names.get(s, s)} for s in dirs], "rows": rows,
            "benchmark_excludes": sorted(nofit & set(dirs)),
            "lacking": [r["id"] for r in lacking], "client_leads_or_matches": [r["id"] for r in leads],
            "ranked_by": "gap x lever fit" if fits else "gap (run again after `score` to weight by lever fit)"}


def markdown(sc: dict) -> str:
    brands = sc["brands"]
    names = {b["slug"]: b["name"] for b in brands}
    L = ["# Channel scorecard (0–10)", "",
         "Client first. **Bold** = best competitor in the row. `a` = automatic score from collected data, `r` = analyst "
         "rating with a reason (see `08b-channel-scorecard.json` for every reason and evidence). Rubrics: "
         "references/scorecard-rubrics.md. Scores are comparative estimates, not absolute grades."
         + (f" **Best** and **Gap** use only competitors whose growth engine fits the client (07b); not used as the "
            f"benchmark: {', '.join(names.get(s, s) for s in sc.get('benchmark_excludes', []))}."
            if sc.get("benchmark_excludes") else ""), "",
         "| Channel | " + " | ".join(names[b["slug"]] for b in brands) + " | Best | Gap |",
         "|---|" + "---|" * (len(brands) + 2)]
    for r in sc["rows"]:
        cells = []
        for b in brands:
            c = r["cells"].get(b["slug"])
            if not c:
                cells.append("–")
                continue
            v = f"{c['score']:g}{'r' if c['source'] == 'analyst' else 'a'}"
            cells.append(f"**{v}**" if b["slug"] == r["best"] else v)
        if r["cells"] and r["best"] is None:
            gap = "nobody uses"
        else:
            gap = "" if r["gap"] is None else (f"+{r['gap']:g}" if r["gap"] > 0 else "client leads" if r["gap"] < 0 else "even")
        L.append(f"| {r['name']} | " + " | ".join(cells) + f" | {names.get(r['best'], '–')} | {gap} |")
    by = {r["id"]: r for r in sc["rows"]}
    L += ["", f"## What's lacking (ranked by {sc['ranked_by']})", ""]
    for i, rid in enumerate(sc["lacking"][:8], 1):
        r = by[rid]
        best = r["cells"][r["best"]]
        mine = r["cells"].get("_client", {})
        L.append(f"{i}. **{r['name']}** ({', '.join(r['levers'])}): client {r['client']:g} vs {names[r['best']]} "
                 f"{r['best_score']:g}. Best: {best['reason']}. Client: {mine.get('reason', 'n/a')}.")
    keep = [by[x]["name"] for x in sc["client_leads_or_matches"]]
    if keep:
        L += ["", "## Where the client leads or matches the best (Keep)", "", ", ".join(keep) + "."]
    unused = [r["name"] for r in sc["rows"] if r["cells"] and r["best"] is None]
    if unused:
        L += ["", f"Not used by any competitor in the set (0 everywhere, ignored in the ranking): {', '.join(unused)}."]
    blank = [r["name"] for r in sc["rows"] if not r["cells"]]
    if blank:
        L += ["", f"Not scored (no data or rating yet): {', '.join(blank)}."]
    return "\n".join(L) + "\n"


def run_scorecard(audit: Path) -> dict:
    sc = build(audit)
    (audit / "08b-channel-scorecard.json").write_text(json.dumps(sc, indent=2, ensure_ascii=False), encoding="utf-8")
    (audit / "08b-channel-scorecard.md").write_text(markdown(sc), encoding="utf-8")
    return {"files": ["08b-channel-scorecard.md", "08b-channel-scorecard.json"], "lacking": sc["lacking"][:5],
            "keep": sc["client_leads_or_matches"], "ranked_by": sc["ranked_by"]}
