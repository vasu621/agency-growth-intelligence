"""Reverse-engineer a brand's Instagram growth: breakouts, formats, cadence, collabs, follower hikes.

Input is research/<slug>/instagram.json (collected by agents from public pages) and optionally
the brand's ads-meta.json. Output: social-growth.json + social-growth.md next to the input.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import median

from agency_growth.config import research_config
from agency_growth.models.ads import AdLibraryResult
from agency_growth.models.instagram import IgPost, InstagramData

STOP = set("""a an the and or of to in on for with is are be this that it its at by from your you our we us
your their they them as so if not no all just now get got more most new our out up very can will
shop link bio buy order use here what when how why which who now today day off also into than then
""".split())


def engagement(p: IgPost) -> int | None:
    if p.likes is None and p.comments is None:
        return None
    return (p.likes or 0) + (p.comments or 0)


def _rate(n: int, d: int) -> float | None:
    return round(n / d, 3) if d else None


def _words(posts: list[IgPost], k: int = 12) -> list[tuple[str, int]]:
    c: Counter = Counter()
    for p in posts:
        for tag in p.hashtags:
            c["#" + tag.lstrip("#").lower()] += 1
        for w in re.findall(r"[a-zA-Z][a-zA-Z']{2,}", p.caption or ""):
            w = w.lower()
            if w not in STOP:
                c[w] += 1
    return c.most_common(k)


def _month(d: date) -> str:
    return d.strftime("%Y-%m")


def follower_hikes(ig: InstagramData) -> tuple[list[dict], list[dict]]:
    """Monthly growth from follower history and the months that count as hikes."""
    cfg = research_config().instagram
    pts = sorted(ig.follower_history, key=lambda p: p.date)
    by_month: dict[str, int] = {}
    for p in pts:  # last point of each month
        by_month[_month(p.date)] = p.followers
    months = sorted(by_month)
    growth = []
    for prev, cur in zip(months, months[1:], strict=False):
        a, b = by_month[prev], by_month[cur]
        span = (int(cur[:4]) - int(prev[:4])) * 12 + int(cur[5:7]) - int(prev[5:7])
        pct = round((b - a) / a * 100, 2) if a else None
        # gaps longer than one month (e.g. year-end values) are averaged per month and never count as a hike month
        growth.append({"month": cur, "followers": b, "gained": b - a, "months_covered": span,
                       "growth_pct": pct if span == 1 else None,
                       "avg_monthly_growth_pct": round(((b / a) ** (1 / span) - 1) * 100, 2) if (a and span > 1) else pct})
    pcts = [g["growth_pct"] for g in growth if g["growth_pct"] is not None]
    if not pcts:
        return growth, []
    med = median(pcts)
    hikes = [g for g in growth if g["growth_pct"] is not None
             and g["growth_pct"] >= max(cfg["hike_multiplier"] * med, cfg["hike_min_growth_pct"])]
    return growth, hikes


def analyze(ig: InstagramData, ads: AdLibraryResult | None = None) -> dict:
    cfg = research_config().instagram
    mult = float(cfg["breakout_multiplier"])
    posts = sorted([p for p in ig.posts if p.date], key=lambda p: p.date)
    undated = [p for p in ig.posts if not p.date]
    eng = [e for e in (engagement(p) for p in ig.posts) if e is not None]
    med_eng = median(eng) if eng else None
    views = [p.views for p in ig.posts if p.views is not None]
    med_views = median(views) if views else None

    def is_breakout(p: IgPost) -> bool:
        e = engagement(p)
        if med_eng and e is not None and e >= mult * med_eng:
            return True
        return bool(med_views and p.views is not None and p.views >= mult * med_views)

    allp = posts + undated
    breakouts = [p for p in allp if is_breakout(p)]
    bset = {id(p) for p in breakouts}
    fmt_all = Counter(p.type for p in allp)
    fmt_break = Counter(p.type for p in breakouts)
    collab = [p for p in allp if p.collab_with or p.paid_partnership]
    theme_all = Counter(p.theme for p in allp if p.theme)
    theme_break = Counter(p.theme for p in breakouts if p.theme)

    cadence = Counter(_month(p.date) for p in posts)
    span_days = (posts[-1].date - posts[0].date).days if len(posts) > 1 else None
    per_week = round(len(posts) / (span_days / 7), 2) if span_days else None

    growth, hikes = follower_hikes(ig)
    ad_starts = Counter()
    if ads:
        ad_starts = Counter(_month(a.start_date) for a in ads.ads if a.start_date)
    windows = []
    for h in hikes:
        m = h["month"]
        in_m = [p for p in posts if _month(p.date) == m]
        windows.append({
            **h,
            "posts": len(in_m),
            "breakouts": [p.url for p in in_m if id(p) in bset],
            "collab_posts": sum(1 for p in in_m if p.collab_with or p.paid_partnership),
            "formats": dict(Counter(p.type for p in in_m)),
            "themes": dict(Counter(p.theme for p in in_m if p.theme)),
            "meta_ads_started": ad_starts.get(m, 0),
            "posts_collected_for_month": bool(in_m),
        })
    followers = ig.profile.followers
    avg_eng = (sum(eng) / len(eng)) if eng else None
    signals = _signals(allp, breakouts, bset, collab, fmt_all, fmt_break, per_week, ads, windows)
    return {
        "brand": ig.brand, "handle": ig.handle, "url": ig.url, "source": ig.source,
        "collected_on": ig.collected_on.isoformat() if ig.collected_on else None,
        "followers": followers, "posts_analyzed": len(allp),
        "period": [posts[0].date.isoformat(), posts[-1].date.isoformat()] if posts else None,
        "posts_per_week": per_week, "posts_by_month": dict(sorted(cadence.items())),
        "median_engagement": med_eng, "median_views": med_views,
        "engagement_rate_pct": round(avg_eng / followers * 100, 2) if (avg_eng and followers and len(eng) >= 6) else None,
        "breakout_multiplier": mult,
        "breakouts": [{"url": p.url, "date": p.date.isoformat() if p.date else None, "type": p.type,
                       "engagement": engagement(p), "views": p.views, "theme": p.theme, "hook": p.hook,
                       "collab_with": p.collab_with, "audio": p.audio} for p in breakouts],
        "format_mix": dict(fmt_all), "format_mix_breakouts": dict(fmt_break),
        "breakout_rate_by_format": {f: _rate(fmt_break.get(f, 0), n) for f, n in fmt_all.items()},
        "theme_mix": dict(theme_all), "theme_mix_breakouts": dict(theme_break),
        "ai_labelled_posts": sum(1 for p in allp if p.ai_label),
        "posts_with_likes": sum(1 for p in allp if p.likes is not None),
        "collab_share": _rate(len(collab), len(allp)),
        "collab_breakout_rate": _rate(sum(1 for p in collab if id(p) in bset), len(collab)),
        "non_collab_breakout_rate": _rate(sum(1 for p in allp if p not in collab and id(p) in bset),
                                          len(allp) - len(collab)),
        "top_words_breakouts": _words(breakouts), "top_words_all": _words(allp),
        "follower_growth_by_month": growth, "hike_months": windows,
        "follower_history_source": ig.follower_history_source,
        "signals": signals,
    }


def _signals(allp, breakouts, bset, collab, fmt_all, fmt_break, per_week, ads, windows) -> list[str]:
    """Plain-language pattern signals for the growth-pattern-analyst (all Inferred from data)."""
    s = []
    n = len(allp)
    if not n:
        return ["No posts collected."]
    reel_share = fmt_all.get("reel", 0) / n
    if reel_share >= 0.6:
        s.append(f"Reel-first: {reel_share:.0%} of recent posts are reels.")
    if breakouts:
        top_fmt, cnt = Counter(p.type for p in breakouts).most_common(1)[0]
        s.append(f"Breakouts are mostly {top_fmt}s ({cnt}/{len(breakouts)}).")
    if per_week is not None:
        s.append(f"Posting cadence ≈ {per_week} posts/week" + (" (high-frequency engine)." if per_week >= 5 else "."))
    sparse = sum(1 for p in allp if p.likes is not None) < max(6, n // 2)
    if collab and not sparse:
        cb = sum(1 for p in collab if id(p) in bset) / len(collab)
        ncb_n = n - len(collab)
        ncb = (sum(1 for p in allp if p not in collab and id(p) in bset) / ncb_n) if ncb_n else 0
        s.append(f"Creator collabs/paid partnerships in {len(collab)}/{n} posts; breakout rate "
                 f"{cb:.0%} vs {ncb:.0%} for own posts.")
    with_likes = [p for p in allp if p.likes is not None]
    if len(with_likes) < max(6, n // 2):
        s.append(f"Only {len(with_likes)}/{n} posts have like counts: breakout and engagement figures are weak.")
    if collab and with_likes:
        c_l = [p.likes for p in collab if p.likes is not None]
        o_l = [p.likes for p in with_likes if not (p.collab_with or p.paid_partnership)]
        if c_l and o_l:
            s.append(f"Median likes on creator-collab posts {median(c_l):,.0f} vs {median(o_l):,.0f} on own posts.")
    ai = sum(1 for p in allp if p.ai_label)
    if ai:
        s.append(f"{ai}/{n} posts carry Instagram's AI label (AI-generated content in use).")
    themes = Counter(p.theme for p in breakouts if p.theme)
    if themes:
        t, c = themes.most_common(1)[0]
        s.append(f"Most common breakout theme: {t} ({c}).")
    audios = [p.audio for p in breakouts if p.audio and "original" not in p.audio.lower()]
    if audios:
        s.append(f"{len(audios)} breakout(s) use non-original (likely trending) audio.")
    if ads and ads.ads:
        s.append(f"Meta Ad Library shows {len(ads.ads)} ads read"
                 + (f", {ads.total_active} active" if ads.total_active else "") + ".")
    for w in windows:
        bits = [f"{w['month']}: +{w['growth_pct']}% followers"]
        if w["collab_posts"]:
            bits.append(f"{w['collab_posts']} collab posts")
        if w["breakouts"]:
            bits.append(f"{len(w['breakouts'])} breakout posts")
        if w["meta_ads_started"]:
            bits.append(f"{w['meta_ads_started']} Meta ads started")
        if not w["posts_collected_for_month"]:
            bits.append("no posts collected for this month: check the profile/press for that period")
        s.append("Hike " + ", ".join(bits) + ".")
    return s


def growth_markdown(r: dict) -> str:
    L = [f"# Social growth data: {r['brand']} (@{r['handle']})", "",
         f"Source: {r['url']} · collected {r['collected_on']} via {r['source'] or 'n/a'} · "
         "computed by `agency-growth social-growth` (numbers are Verified from the collected posts; "
         "patterns are Inferred).", "",
         "| Metric | Value |", "|---|---|",
         f"| Followers | {r['followers'] if r['followers'] is not None else 'n/a'} |",
         f"| Posts analysed | {r['posts_analyzed']} ({' to '.join(r['period']) if r['period'] else 'undated'}) |",
         f"| Posts per week | {r['posts_per_week'] if r['posts_per_week'] is not None else 'n/a'} |",
         f"| Median engagement (likes+comments) | {r['median_engagement'] if r['median_engagement'] is not None else 'n/a'} |",
         f"| Median reel views | {r['median_views'] if r['median_views'] is not None else 'n/a'} |",
         f"| Engagement rate | {str(r['engagement_rate_pct']) + '%' if r['engagement_rate_pct'] is not None else 'n/a'} |",
         f"| Collab / paid-partnership share | {r['collab_share'] if r['collab_share'] is not None else 'n/a'} |",
         "", "## Signals", ""] + [f"- {x}" for x in r["signals"]]
    L += ["", "## Format mix", "", "| Format | Posts | Breakouts | Breakout rate |", "|---|---|---|---|"]
    for f, n in r["format_mix"].items():
        rate = r["breakout_rate_by_format"].get(f)
        L.append(f"| {f} | {n} | {r['format_mix_breakouts'].get(f, 0)} | {'' if rate is None else f'{rate:.0%}'} |")
    if r["breakouts"]:
        L += ["", f"## Breakout posts (≥ {r['breakout_multiplier']}× median)", "",
              "| Date | Type | Engagement | Views | Theme | Hook | Collab | URL |", "|---|---|---|---|---|---|---|---|"]
        for b in r["breakouts"]:
            L.append(f"| {b['date'] or ''} | {b['type']} | {b['engagement'] or ''} | {b['views'] or ''} | "
                     f"{b['theme'] or ''} | {(b['hook'] or '')[:60]} | {', '.join(b['collab_with'])} | {b['url']} |")
    if r["follower_growth_by_month"]:
        L += ["", "## Follower growth by month", f"Source: {r['follower_history_source'] or 'n/a'}", "",
              "| Month | Followers | Gained | Growth % | Hike |", "|---|---|---|---|---|"]
        hike = {w["month"] for w in r["hike_months"]}
        for g in r["follower_growth_by_month"]:
            span = g.get("months_covered", 1)
            pct = g["growth_pct"] if span == 1 else f"{g['avg_monthly_growth_pct']} avg/month over {span} months"
            L.append(f"| {g['month']} | {g['followers']:,} | {g['gained']:,} | {pct} | "
                     f"{'▲ hike' if g['month'] in hike else ''} |")
    if any(w["meta_ads_started"] for w in r["hike_months"]) or r["hike_months"]:
        L += ["", "Note: for non-political ads in India the Meta Ad Library lists only ads that are still active, so "
              "'Meta ads started' in a hike month undercounts ads that have since stopped."]
    if r["top_words_breakouts"]:
        L += ["", "## Words and hashtags in breakout captions", "",
              ", ".join(f"{w} ({c})" for w, c in r["top_words_breakouts"])]
    return "\n".join(L) + "\n"


def run_social_growth(ig_path: Path, ads_path: Path | None = None) -> dict:
    ig = InstagramData(**json.loads(ig_path.read_text(encoding="utf-8")))
    ads = None
    if ads_path and ads_path.is_file():
        ads = AdLibraryResult(**json.loads(ads_path.read_text(encoding="utf-8")))
    r = analyze(ig, ads)
    out_json = ig_path.with_name("social-growth.json")
    out_md = ig_path.with_name("social-growth.md")
    out_json.write_text(json.dumps(r, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    out_md.write_text(growth_markdown(r), encoding="utf-8")
    return {"files": [str(out_json), str(out_md)], "breakouts": len(r["breakouts"]),
            "hike_months": [w["month"] for w in r["hike_months"]], "signals": r["signals"]}
