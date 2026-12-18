"""One Meta read per brand: Instagram + Facebook audiences, organic content and Meta ads together.

Inputs (all optional, from research/<slug>/): instagram.json, social-growth.json, facebook.json, ads-meta.json.
Output: meta-insights.json + meta-insights.md in the same folder.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from agency_growth.analysis.ads import summarize_ads
from agency_growth.models.ads import AdLibraryResult
from agency_growth.models.facebook import FacebookData
from agency_growth.models.instagram import InstagramData


def _load(path: Path, model=None):
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return model(**data) if model else data


def _pct(a: int, b: int) -> float | None:
    return round(a / b, 3) if b else None


def build(brand_dir: Path) -> dict:
    ig = _load(brand_dir / "instagram.json", InstagramData)
    sg = _load(brand_dir / "social-growth.json")
    fb = _load(brand_dir / "facebook.json", FacebookData)
    ads = _load(brand_dir / "ads-meta.json", AdLibraryResult)
    summ = summarize_ads(ads) if ads and ads.ads else None

    ig_f = ig.profile.followers if ig else None
    fb_f = (fb.followers or fb.likes) if fb else None
    if fb_f is None and ads and ads.page_like_count:
        fb_f = ads.page_like_count
    signals: list[str] = []

    # audience split
    if ig_f and fb_f:
        ratio = ig_f / fb_f
        if ratio >= 3:
            signals.append(f"Instagram-first audience: {ig_f:,} IG followers vs {fb_f:,} on Facebook ({ratio:.1f}×).")
        elif ratio <= 1:
            signals.append(f"Facebook audience is as large or larger than Instagram ({fb_f:,} vs {ig_f:,}): "
                           "older / Tier-2-3 reach likely matters.")
        else:
            signals.append(f"Instagram leads Facebook {ratio:.1f}× ({ig_f:,} vs {fb_f:,}).")

    # paid
    paid = {}
    if summ:
        n = summ.ads_read
        pm = summ.placement_mix
        both = pm.get("facebook+instagram", 0)
        ig_only = pm.get("instagram (no facebook)", 0)
        fb_only = pm.get("facebook (no instagram)", 0)
        paid = {
            "active_ads": summ.total_active, "ads_read": n, "long_runners": summ.long_runners,
            "long_runner_share": _pct(summ.long_runners, n), "new_last_30d": summ.new_last_n_days,
            "on_facebook_and_instagram": both, "instagram_only": ig_only, "facebook_only": fb_only,
            "platform_mix": summ.platform_mix, "format_mix": summ.format_mix, "cta_mix": summ.cta_mix,
            "creator_partnership_ads": summ.creator_partnership_ads, "creator_partners": summ.creator_partners,
            "ai_or_digital_media_ads": summ.ai_or_digital_media_ads, "landing_domains": summ.landing_domains,
            "top_long_runners": summ.top_long_runners[:5],
        }
        if n:
            if both / n >= 0.7:
                signals.append(f"{both}/{n} ads run on both Facebook and Instagram: broad / Advantage+ placements "
                               "rather than platform-specific creative (Inferred).")
            if ig_only / n >= 0.3:
                signals.append(f"{ig_only}/{n} ads are Instagram-only: they buy Instagram specifically (Inferred).")
            if fb_only / n >= 0.3:
                signals.append(f"{fb_only}/{n} ads are Facebook-only: Facebook reach is bought on purpose (Inferred).")
            if summ.format_mix:
                top, cnt = max(summ.format_mix.items(), key=lambda kv: kv[1])
                signals.append(f"Main ad format: {top} ({cnt}/{n}).")
            if summ.format_mix.get("catalog"):
                signals.append(f"{summ.format_mix['catalog']} catalog (dynamic product) ads: retargeting / "
                               "Advantage+ shopping with the product feed (Inferred).")
            if summ.creator_partnership_ads:
                names = ", ".join(list(summ.creator_partners)[:5])
                signals.append(f"{summ.creator_partnership_ads} creator partnership ads (whitelisting) with "
                               f"{len(summ.creator_partners)} partner(s): {names}.")
            if summ.ai_or_digital_media_ads:
                signals.append(f"{summ.ai_or_digital_media_ads} ads carry Meta's digitally-created/AI media label.")
            signals.append(f"Testing velocity: {summ.new_last_n_days} new ads in {summ.recent_days} days; "
                           f"{summ.long_runners} ads running ≥ {summ.long_runner_days} days (probable winners).")

    # organic
    organic = {}
    if sg:
        n = sg.get("posts_analyzed") or 0
        organic = {
            "instagram_followers": sg.get("followers"), "posts_per_week": sg.get("posts_per_week"),
            "engagement_rate_pct": sg.get("engagement_rate_pct"),
            "reel_share": _pct(sg.get("format_mix", {}).get("reel", 0), n), "breakouts": len(sg.get("breakouts", [])),
            "collab_share": sg.get("collab_share"), "hike_months": [w["month"] for w in sg.get("hike_months", [])],
        }
        ig_sig = sorted(sg.get("signals", []), key=lambda s: ("Only " in s, "Meta Ad Library" in s))
        signals += [f"IG organic: {s}" for s in ig_sig if "Meta Ad Library" not in s][:7]
        if summ:
            launches = summ.launch_months
            for w in sg.get("hike_months", []):
                if launches.get(w["month"]):
                    signals.append(f"Follower hike {w['month']} coincided with {launches[w['month']]} Meta ads still "
                                   "active that started that month (Inferred; stopped ads are not listed).")
    fb_block = {}
    if fb:
        fb_block = {"page_name": fb.page_name, "followers": fb.followers, "likes": fb.likes or
                    (ads.page_like_count if ads else None), "category": fb.category or
                    (", ".join(ads.page_categories) if ads and ads.page_categories else None),
                    "posts_collected": len(fb.posts), "url": fb.url}
        if fb.posts:
            eng = [(p.reactions or 0) + (p.comments or 0) + (p.shares or 0) for p in fb.posts]
            fb_block["avg_engagement_per_post"] = round(sum(eng) / len(eng), 1)
            if fb_f:
                fb_block["engagement_rate_pct"] = round(sum(eng) / len(eng) / fb_f * 100, 2)
            dates = sorted(p.date for p in fb.posts if p.date)
            if len(dates) >= 3 and (dates[-1] - dates[0]).days > 0:
                fb_block["posts_per_week"] = round((len(dates) - 1) / ((dates[-1] - dates[0]).days / 7), 1)
            fb_block["type_mix"] = dict(Counter(p.type for p in fb.posts))
            top = max(fb.posts, key=lambda p: (p.reactions or 0) + (p.comments or 0) + (p.shares or 0))
            fb_block["top_post"] = {"url": top.url, "date": str(top.date) if top.date else None, "type": top.type,
                                    "reactions": top.reactions, "comments": top.comments, "shares": top.shares,
                                    "caption": (top.caption or "")[:120]}
            ig_er = organic.get("engagement_rate_pct") if organic else None
            fb_er = fb_block.get("engagement_rate_pct")
            if ig_er and fb_er:
                better = "Facebook" if fb_er > ig_er else "Instagram"
                signals.append(f"Engagement rate {fb_er}% on Facebook vs {ig_er}% on Instagram: {better} audience "
                               "is more engaged per follower.")
            if fb_block.get("posts_per_week") is not None and organic.get("posts_per_week"):
                signals.append(f"Facebook gets {fb_block['posts_per_week']} posts/week vs "
                               f"{organic['posts_per_week']} on Instagram"
                               + (" (Facebook is mostly cross-posted or secondary)."
                                  if fb_block["posts_per_week"] < organic["posts_per_week"] / 2 else "."))
    elif ads and ads.page_like_count:
        fb_block = {"page_name": ads.page_name, "likes": ads.page_like_count,
                    "category": ", ".join(ads.page_categories) or None, "url": ads.page_url}

    return {
        "brand": (ig.brand if ig else None) or (fb.brand if fb else None) or (ads.brand if ads else brand_dir.name),
        "instagram": {"handle": ig.handle if ig else (ads.instagram_handle if ads else None),
                      "followers": ig_f, "url": ig.url if ig else None},
        "facebook": fb_block, "organic_instagram": organic, "meta_ads": paid,
        "ad_library_url": ads.url if ads else None, "signals": signals,
        "inputs": {k: (brand_dir / f).is_file() for k, f in
                   [("instagram", "instagram.json"), ("social_growth", "social-growth.json"),
                    ("facebook", "facebook.json"), ("ads_meta", "ads-meta.json")]},
    }


def markdown(r: dict) -> str:
    ig, fb, org, paid = r["instagram"], r["facebook"], r["organic_instagram"], r["meta_ads"]

    def v(x):
        return "n/a" if x in (None, "", {}) else (f"{x:,}" if isinstance(x, int) else x)

    def fb_cadence(f):
        if f.get("posts_per_week") is not None:
            return f"{f['posts_per_week']} ({f['posts_collected']} posts read)"
        return f"{f['posts_collected']} posts read" if f.get("posts_collected") else "not collected (no login session)"

    def pct(x):
        return "n/a (too few posts with likes)" if x is None else f"{x}%"

    L = [f"# Meta insights (Instagram + Facebook): {r['brand']}", "",
         "Numbers are Verified from the collected files (Ad Library: " + (r["ad_library_url"] or "n/a") +
         "); lines marked (Inferred) are interpretation.", "",
         "| | Instagram | Facebook |", "|---|---|---|",
         f"| Account | {('@' + ig['handle']) if ig.get('handle') else 'not collected yet'} | {v(fb.get('page_name'))} |",
         f"| Followers | {v(ig.get('followers'))} | {v(fb.get('followers'))} |",
         f"| Page likes | – | {v(fb.get('likes'))} |",
         f"| Posts / week | {v(org.get('posts_per_week'))} | {fb_cadence(fb)} |",
         f"| Engagement rate | {pct(org.get('engagement_rate_pct'))} | {pct(fb.get('engagement_rate_pct'))} |", ""]
    if fb.get("top_post"):
        tp = fb["top_post"]
        mix = ", ".join(f"{k} {n}" for k, n in fb.get("type_mix", {}).items())
        L += [f"Facebook posts read: {fb['posts_collected']} ({mix}). Top Facebook post: {tp['type']} "
              f"{tp['date'] or ''}, {tp['reactions'] or 0} reactions / {tp['comments'] or 0} comments / "
              f"{tp['shares'] or 0} shares: \"{tp['caption']}\" (Verified: {tp['url']})", ""]
    if paid:
        L += ["## Meta ads", "", "| Metric | Value |", "|---|---|",
              f"| Active ads (library count) | {v(paid['active_ads'])} |",
              f"| Ads read | {paid['ads_read']} |",
              f"| Running ≥ 30 days (probable winners) | {paid['long_runners']} "
              f"({(paid['long_runner_share'] or 0):.0%} of ads read) |",
              f"| New in last 30 days | {paid['new_last_30d']} |",
              f"| On Facebook + Instagram / IG only / FB only | {paid['on_facebook_and_instagram']} / "
              f"{paid['instagram_only']} / {paid['facebook_only']} |",
              f"| Platforms (ads per platform) | {', '.join(f'{k} {n}' for k, n in paid['platform_mix'].items())} |",
              f"| Formats | {', '.join(f'{k} {n}' for k, n in paid['format_mix'].items())} |",
              f"| CTAs | {', '.join(f'{k} {n}' for k, n in paid['cta_mix'].items())} |",
              f"| Creator partnership ads | {paid['creator_partnership_ads']} "
              f"({', '.join(paid['creator_partners']) or '-'}) |",
              f"| AI / digitally created media label | {paid['ai_or_digital_media_ads']} |", ""]
        if paid["top_long_runners"]:
            L += ["### Longest-running ads", "", "| Library ID | Days | Format | Platforms | Text |", "|---|---|---|---|---|"]
            for a in paid["top_long_runners"]:
                L.append(f"| {a['id']} | {a['days']} | {a['format']} | {', '.join(a.get('platforms') or [])} | "
                         f"{' '.join((a.get('text') or '').split()).replace('|', '/')[:110]} |")
            L.append("")
    L += ["## What this tells us", ""] + ([f"- {s}" for s in r["signals"]] or ["- Not enough data collected."])
    missing = [k for k, ok in r["inputs"].items() if not ok]
    if missing:
        L += ["", f"Missing inputs: {', '.join(missing)} (see social-media-analysis.md / performance-marketing.md)."]
    return "\n".join(L) + "\n"


def run_meta_insights(brand_dir: Path) -> dict:
    r = build(brand_dir)
    (brand_dir / "meta-insights.json").write_text(json.dumps(r, indent=2, ensure_ascii=False, default=str),
                                                  encoding="utf-8")
    (brand_dir / "meta-insights.md").write_text(markdown(r), encoding="utf-8")
    return {"files": [str(brand_dir / "meta-insights.json"), str(brand_dir / "meta-insights.md")],
            "signals": r["signals"], "inputs": r["inputs"]}
