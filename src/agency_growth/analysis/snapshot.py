"""01b-where-you-stand.md: the client's facts on one page, built from research/_client/ before competitors are read.

Python writes the facts (channels, look & feel, website speed, SEO, Instagram, Facebook, ads, YouTube). The
orchestrator then fills the "First read" section (strong / weak / missing) in its own words.
"""
from __future__ import annotations

import json
from pathlib import Path

from agency_growth.analysis.presence import _json, _load, _n
from agency_growth.analysis.presence import build as build_presence
from agency_growth.models.brand import BrandIdentity, SeoReport

FIRST_READ = "## First read"
PLACEHOLDER = "<!-- orchestrator: replace with 3–5 lines: strongest channel, weakest, missing, first impression -->"


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _fmt(v, unit=""):
    return "not measured" if v is None else f"{v}{unit}"


SYSTEM_FONTS = {"-apple-system", "system-ui", "blinkmacsystemfont", "segoe ui", "arial", "helvetica", "sans-serif",
                "serif", "times new roman", "times", "georgia"}


def quick_scores(d: Path, bi: BrandIdentity | None, seo: SeoReport | None, items: list) -> list[tuple]:
    """(area, score on a 0-5 base (shown x2 as 0-10) or None, what we found, what to do). Absolute rubric on the
    client alone; the competitor comparison comes later in 08b-channel-scorecard.md."""
    rows: list[tuple] = []
    if bi and bi.available:
        fams = [f.family for f in bi.fonts]
        custom = [f for f in fams if f.lower() not in SYSTEM_FONTS]
        n = len(fams)
        score = 5 if n <= 2 else 3.5 if n == 3 else 2 if n == 4 else 1
        keep = bi.body_font if bi.body_font and bi.body_font.lower() not in SYSTEM_FONTS else (custom[0] if custom else
                                                                                          "one web font")
        head = bi.heading_font if bi.heading_font and bi.heading_font != keep else None
        drop = [f for f in fams if f not in (keep, head)]
        rows.append(("Typography (fonts)", score, f"{n} font families: {', '.join(fams[:6])}",
                     "Keep it as it is." if n <= 2 else
                     f"Use {keep} for all body text" + (f" and {head} for headings only" if head else "")
                     + (f"; remove {', '.join(drop[:4])}" if drop else "") + ". Fewer fonts look more professional"
                     " and load faster."))
        lcp, kb = bi.mobile_lcp_seconds, bi.page_weight_kb
        if lcp is not None:
            s = 5 if lcp <= 6 else 4 if lcp <= 10 else 3 if lcp <= 15 else 2 if lcp <= 25 else 1
            todo = []
            if kb and kb > 3000:
                todo.append(f"cut page weight from {kb:,} KB to under 3,000 KB (compress images to WebP, lazy-load below "
                            "the fold)")
            if bi.requests and bi.requests > 100:
                todo.append(f"reduce {bi.requests} requests (remove unused plugins, scripts and fonts)")
            rows.append(("Mobile speed", s, f"main content after {lcp} s, full load {_fmt(bi.mobile_load_seconds, ' s')}"
                         f" on slow 4G; {_fmt(kb, ' KB')}", _cap("; ".join(todo) or "keep it under 3 MB") + "."))
        pop = bi.popups_on_load or 0
        rows.append(("Popups on load", 5 if pop == 0 else 3 if pop == 1 else 1, f"{pop} visible after load",
                     "Fine." if pop == 0 else "Show at most one popup, after 10 s or on exit, never over the product."))
        ctas = [c for c in bi.ctas if len(c) > 2]
        rows.append(("Buttons / calls to action", None, f"button texts found: {', '.join(ctas[:5]) or 'none'}",
                     "Judged by the brand-experience-analyst (one clear action on the first mobile screen)."))
    if seo and seo.available:
        s = round(seo.onpage_score / 20, 1) if seo.onpage_score is not None else None
        fixes = [i.split(" (")[0] for i in seo.issues[:4]]
        rows.append(("On-page SEO", s, f"score {seo.onpage_score}/100 on {len(seo.pages)} pages",
                     ("Fix: " + "; ".join(fixes) + ".") if fixes else "Keep it as it is."))
        bp = seo.blog_posts or 0
        s = 5 if bp >= 300 else 4 if bp >= 50 else 3 if bp >= 10 else 1 if bp else 0
        rows.append(("Content / blog", s, f"{bp} posts, newest {seo.blog_latest or 'n/a'}",
                     "Publish 4–8 useful articles a month on what buyers search for (one topic per service and city)."
                     if bp < 50 else "Keep publishing; refresh old posts."))
    soc = [i for i in items if i.group == "social" and i.present == "yes" and i.size]
    dead = [i.channel for i in items if i.group == "social" and i.present == "no"]
    rows.append(("Social presence", min(5, len(soc) * 1.5) if soc else 0.5,
                 f"active with numbers: {', '.join(i.channel + ' ' + i.size for i in soc) or 'none'}"
                 + (f"; broken or missing: {', '.join(dead)}" if dead else ""),
                 "Fix or remove broken social links; pick 1–2 channels where buyers are and post weekly."))
    ads = next((i for i in items if i.channel == "meta_ads"), None)
    gads = next((i for i in items if i.channel == "google_ads"), None)
    if ads or gads:
        on = [i for i in (ads, gads) if i and i.present == "yes"]
        rows.append(("Paid ads", 4 if len(on) == 2 else 2.5 if on else 0, "; ".join(
            f"{i.channel.replace('_', ' ')}: {i.size or i.present}" for i in (ads, gads) if i),
            "Compare with competitors in 05-performance-marketing.md before spending; start small on the channel "
            "where competitors run long-lived ads." if not on else "See 05 for what to change."))
    rev = [i for i in items if i.channel in ("google_business", "google_reviews") or "review" in (i.size or "").lower()]
    found_yes = any(i.present == "yes" for i in rev)
    checked_no = bool(rev) and all(i.present == "no" for i in rev)
    rows.append(("Reviews & ratings", 4 if found_yes else 0 if checked_no else None,
                 "; ".join(f"{i.channel}: {i.size or i.present}" for i in rev) or "not found yet",
                 "Claim / verify the Google Business Profile and ask every finished customer for a review."))
    return rows


def where_you_stand(audit: Path) -> str:
    d = audit / "research" / "_client"
    meta = _json(audit / "audit.json") or {}
    pm = build_presence(d)
    (d / "presence.json").write_text(pm.model_dump_json(indent=2), encoding="utf-8")
    L = [f"# Where {meta.get('brand_slug', 'the brand')} stands today", "",
         f"Collected: {pm.collected_on} · Built by `agency-growth where-you-stand` from `research/_client/` "
         f"· Brand URL: {meta.get('brand_url', '?')}", "",
         "This page is the first stage: your brand alone, scored on fixed rules. The comparison with competitors, "
         "what worked for them, and the full action plan follow in 08b-channel-scorecard.md, 07b-growth-engines.md "
         "and 09b-action-plan.md.", "",
         "## Quick scores and what to do", "", "| Area | Score (0–10) | What we found | What to do |", "|---|---|---|---|"]
    for area, score, found, todo in quick_scores(d, _load(d / "brand-identity.json", BrandIdentity),
                                                 _load(d / "seo.json", SeoReport), pm.items):
        L.append(f"| {area} | {'–' if score is None else f'{round(score * 2, 1):g}'} | {found} | {todo} |")
    L += ["",
         "## Channels", "", "| Channel | Present | Size | Activity | Evidence |", "|---|---|---|---|---|"]
    for it in pm.items:
        mark = {"yes": "✔", "no": "✘"}.get(it.present, "?")
        L.append(f"| {it.channel.replace('_', ' ')} | {mark} | {it.size or ''} | {it.activity or ''} | "
                 f"{it.evidence or ''} |")
    if pm.notes:
        L += ["", "Note: " + "; ".join(pm.notes) + "."]

    bi = _load(d / "brand-identity.json", BrandIdentity)
    L += ["", "## Look & feel and website", ""]
    if bi and bi.available:
        pal = ", ".join(f"{c.hex} ({round(c.share * 100)}%)" for c in bi.palette[:5])
        L += [f"- Fonts: headings **{bi.heading_font or '?'}**, body **{bi.body_font or '?'}**, "
              f"{len(bi.fonts)} font {'family' if len(bi.fonts) == 1 else 'families'} on the home page.",
              f"- Colours (share of the page): {pal or 'not read'}. Buttons: {bi.button_bg or 'not read'}.",
              f"- Mobile speed ({bi.speed_conditions or 'local browser'}): main content after "
              f"{_fmt(bi.mobile_lcp_seconds, ' s')}, fully loaded {_fmt(bi.mobile_load_seconds, ' s')}, "
              f"{_fmt(bi.page_weight_kb, ' KB')}, {_fmt(bi.requests)} requests.",
              f"- Popups on load: {_fmt(bi.popups_on_load)}. Headlines: "
              + "; ".join(f'"{h}"' for h in bi.headlines[:4]) + ".",
              "- Screenshots: " + ", ".join(f"[{k}](research/_client/{Path(v).name})"
                                          for k, v in bi.screenshots.items())]
        L += [f"- {n}" for n in bi.notes]
    else:
        L.append(f"- Not measured ({bi.error if bi else 'brand-identity.json missing'}).")

    seo = _load(d / "seo.json", SeoReport)
    L += ["", "## Search and SEO (on the website)", ""]
    if seo and seo.available:
        types = ", ".join(f"{k} {v:,}" for k, v in seo.sitemap_by_type.items())
        L += [f"- On-page score **{seo.onpage_score}/100**; sitemap {types or 'not found'}.",
              f"- Blog: {seo.blog_posts or 0} posts, newest {seo.blog_latest or 'n/a'}.",
              f"- Google PageSpeed (mobile): {_fmt(seo.pagespeed_mobile)}."]
        L += [f"- Issue: {i}" for i in seo.issues[:8]]
    else:
        L.append(f"- Not measured ({seo.error if seo else 'seo.json missing'}).")

    L += ["", "## Social and ads", ""]
    sg = _json(d / "social-growth.json") or {}
    if sg:
        L.append(f"- Instagram: {_n(sg.get('followers'))} followers, {sg.get('posts_per_week', '?')} posts/week, "
                 f"engagement rate {sg.get('engagement_rate_pct', 'n/a')}%, {len(sg.get('breakouts') or [])} breakout "
                 f"posts in {sg.get('posts_analyzed', '?')} read.")
    fb = _json(d / "facebook.json") or {}
    if fb and fb.get("available", True) is False:
        L.append(f"- Facebook: {fb.get('error') or 'not readable'} ({fb.get('url')}).")
    elif fb:
        L.append(f"- Facebook: {_n(fb.get('followers') or fb.get('likes'))} followers, "
                 f"{len(fb.get('posts') or [])} recent posts read.")
    am = _json(d / "ads-meta.summary.json") or {}
    if am and not am.get("total_active"):
        L.append("- Meta ads: no active ads in the Meta Ad Library (India shows active ads only).")
    elif am:
        L.append(f"- Meta ads: {am.get('total_active', 0):,} active, {am.get('long_runners', 0)} running 30+ days, "
                 f"{am.get('new_last_n_days', 0)} new in {am.get('recent_days', 30)} days, "
                 f"{am.get('creator_partnership_ads', 0)} creator partnership ads (of {am.get('ads_read', 0)} read).")
    ag = _json(d / "ads-google.json") or {}
    if ag:
        n = ag.get("total_active")
        L.append(f"- Google ads: {'unknown' if n is None else f'~{n:,}'} ads in Google Ads Transparency.")
    yt = _json(d / "youtube.json") or {}
    if yt.get("videos"):
        L.append(f"- YouTube: median {_n(yt.get('median_views'))} views on {len(yt['videos'])} recent videos, "
                 f"{round((yt.get('shorts_share') or 0) * 100)}% Shorts (public view counts, which include views bought "
                 "as YouTube ads).")
    if not any([sg, fb, am, ag, yt.get("videos")]):
        L.append("- No social or ads data collected yet.")

    old = audit / "01b-where-you-stand.md"
    keep = None
    if old.is_file():
        text = old.read_text(encoding="utf-8")
        if FIRST_READ in text and PLACEHOLDER not in text:
            keep = text[text.index(FIRST_READ):]
    L += ["", keep.rstrip() if keep else f"{FIRST_READ}\n\n{PLACEHOLDER}"]
    return "\n".join(L) + "\n"


def run_where_you_stand(audit: Path) -> dict:
    md = where_you_stand(audit)
    (audit / "01b-where-you-stand.md").write_text(md, encoding="utf-8")
    pm = json.loads((audit / "research" / "_client" / "presence.json").read_text(encoding="utf-8"))
    return {"file": str(audit / "01b-where-you-stand.md"), "first_read_needed": PLACEHOLDER in md,
            "channels_present": [i["channel"] for i in pm["items"] if i["present"] == "yes"]}
