"""Presence map: every channel a brand is on, with size and activity, from the collected files + agent discovery.

Per brand: research/<slug>/presence.json. Audit level: 03b-presence-map.md (channels x brands).
Agent discoveries (marketplaces, quick commerce, apps, stores...) come from research/<slug>/presence-extra.json and
win over the tool's own row for the same channel.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from pydantic import ValidationError

from agency_growth.models.brand import BrandIdentity, PresenceItem, PresenceMap, SeoReport
from agency_growth.models.facebook import FacebookData
from agency_growth.models.instagram import InstagramData
from agency_growth.models.website import WebsiteSnapshot
from agency_growth.models.youtube import ChannelStats

GROUP_ORDER = ["website", "search", "social", "ads", "marketplace", "quick_commerce", "app", "offline", "other"]
CHANNEL_GROUP = {"website": "website", "google_search": "search", "google_business": "search",
                 "instagram": "social", "facebook": "social", "youtube": "social", "linkedin": "social",
                 "x": "social", "pinterest": "social", "threads": "social", "tiktok": "social",
                 "whatsapp": "social", "whatsapp_channel": "social", "meta_ads": "ads", "google_ads": "ads",
                 "amazon": "marketplace", "flipkart": "marketplace", "myntra": "marketplace", "nykaa": "marketplace",
                 "ajio": "marketplace", "tata_cliq": "marketplace", "meesho": "marketplace",
                 "blinkit": "quick_commerce", "zepto": "quick_commerce", "swiggy_instamart": "quick_commerce",
                 "android_app": "app", "ios_app": "app", "stores": "offline",
                 # B2B directories count as marketplaces; reviews sit with search
                 "indiamart": "marketplace", "justdial": "marketplace", "tradeindia": "marketplace",
                 "clutch": "marketplace", "goodfirms": "marketplace", "sulekha": "marketplace",
                 "google_reviews": "search"}


def _load(path: Path, model):
    if not path.is_file():
        return None
    try:
        return model(**json.loads(path.read_text(encoding="utf-8")))
    except (ValidationError, json.JSONDecodeError, TypeError):
        return None


def _json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    except json.JSONDecodeError:
        return None


def _n(x) -> str:
    if x is None:
        return "?"
    x = float(x)
    return f"{x / 1e6:.1f}M" if x >= 1e6 else f"{x / 1e3:.0f}k" if x >= 1e4 else f"{x / 1e3:.1f}k" if x >= 1e3 else f"{x:.0f}"


def item(channel: str, present: str, url=None, size=None, activity=None, evidence=None, source="tool") -> PresenceItem:
    return PresenceItem(channel=channel, group=CHANNEL_GROUP.get(channel, "other"), present=present, url=url,
                        size=size, activity=activity, evidence=evidence or url, source=source)


def build(brand_dir: Path) -> PresenceMap:
    slug = brand_dir.name
    items: dict[str, PresenceItem] = {}
    web = _load(brand_dir / "website.json", WebsiteSnapshot)
    if web:
        size = f"{web.price_stats.count} products, median ₹{web.price_stats.median:,.0f}" \
            if web.price_stats.count and web.price_stats.median else None
        items["website"] = item("website", "no" if web.blocked else "yes", web.final_url or web.url, size,
                                "; ".join(web.offers[:2]) or None)
        for ch in ("instagram", "facebook", "youtube", "linkedin", "x", "pinterest", "whatsapp", "tiktok"):
            link = getattr(web.socials, ch, None)
            if link:
                items[ch] = item(ch, "yes", link, activity="linked from website")
    seo = _load(brand_dir / "seo.json", SeoReport)
    if seo and seo.available:
        n_products = seo.sitemap_by_type.get("product")
        if n_products and "website" in items and web and web.price_stats.median:
            items["website"].size = f"{n_products:,} products in sitemap, median ₹{web.price_stats.median:,.0f}"
        size = f"{seo.sitemap_urls:,} URLs in sitemap" if seo.sitemap_urls else None
        act = f"blog {seo.blog_posts or 0} posts, newest {seo.blog_latest or 'n/a'}; on-page score {seo.onpage_score}"
        items["google_search"] = item("google_search", "yes", seo.url, size, act)
    ig = _load(brand_dir / "instagram.json", InstagramData)
    sg = _json(brand_dir / "social-growth.json") or {}
    if ig:
        f = ig.profile.followers if ig.profile else None
        er = sg.get("engagement_rate_pct")
        act = ", ".join(x for x in [f"{sg['posts_per_week']} posts/week" if sg.get("posts_per_week") else None,
                                    f"ER {er}%" if er is not None else None] if x) or None
        items["instagram"] = item("instagram", "yes", ig.url, f"{_n(f)} followers" if f else None, act)
    fb = _load(brand_dir / "facebook.json", FacebookData)
    if fb and (fb.followers or fb.likes):
        act = f"{len(fb.posts)} recent posts read" if fb.posts else None
        items["facebook"] = item("facebook", "yes", fb.url, f"{_n(fb.followers or fb.likes)} followers", act)
    yt = _load(brand_dir / "youtube.json", ChannelStats)
    if yt and yt.available and yt.videos:
        size = f"{_n(yt.subscribers)} subscribers" if yt.subscribers else f"median {_n(yt.median_views)} views"
        act = f"{len(yt.videos)} recent videos, {round((yt.shorts_share or 0) * 100)}% Shorts"
        items["youtube"] = item("youtube", "yes", yt.url, size, act)
    meta = _json(brand_dir / "ads-meta.summary.json")
    if meta is not None:
        n = meta.get("total_active") or meta.get("ads_read") or 0
        items["meta_ads"] = item("meta_ads", "yes" if n else "no", None, f"{n:,} active ads" if n else "no active ads",
                                 f"{meta.get('new_last_n_days', 0)} new in {meta.get('recent_days', 30)} days, "
                                 f"{meta.get('long_runners', 0)} running 30+ days" if n else None)
    g = _json(brand_dir / "ads-google.json")
    if g is not None and g.get("available", True):
        n = g.get("total_active")
        items["google_ads"] = item("google_ads", "yes" if n else ("no" if n == 0 else "unknown"), g.get("url"),
                                   f"~{n:,} ads" if n else None)
    bi = _load(brand_dir / "brand-identity.json", BrandIdentity)
    if bi and bi.available and "website" in items and bi.mobile_lcp_seconds:
        items["website"].activity = "; ".join(x for x in [items["website"].activity,
                                                           f"mobile LCP {bi.mobile_lcp_seconds}s (slow 4G)"] if x)
    extra = _load(brand_dir / "presence-extra.json", PresenceMap)
    for it in extra.items if extra else []:
        it.source = "agent"
        it.group = it.group if it.group != "other" else CHANNEL_GROUP.get(it.channel, "other")
        items[it.channel] = it
    ordered = sorted(items.values(), key=lambda x: (GROUP_ORDER.index(x.group) if x.group in GROUP_ORDER else 99,
                                                    x.channel))
    return PresenceMap(brand=slug, items=ordered, collected_on=date.today(), source="python",
                       notes=[] if extra else ["no presence-extra.json: marketplaces / quick commerce / apps not checked"])


def run_presence(target: Path) -> dict:
    """target = a research/<slug>/ folder or a whole audit (then also writes 03b-presence-map.md)."""
    if not (target / "audit.json").is_file():
        pm = build(target)
        (target / "presence.json").write_text(pm.model_dump_json(indent=2), encoding="utf-8")
        return {"brands": [pm.brand], "files": [str(target / "presence.json")]}
    maps = {}
    comp = _json(target / "competitors.json") or {}
    order = ["_client"] + [c["slug"] for c in comp.get("competitors", [])]
    names = {"_client": "Client"} | {c["slug"]: c.get("name", c["slug"]) for c in comp.get("competitors", [])}
    for slug in order:
        d = target / "research" / slug
        if d.is_dir():
            pm = build(d)
            (d / "presence.json").write_text(pm.model_dump_json(indent=2), encoding="utf-8")
            maps[slug] = pm
    md = presence_markdown(maps, names)
    (target / "03b-presence-map.md").write_text(md, encoding="utf-8")
    return {"brands": list(maps), "files": [str(target / "03b-presence-map.md")]}


def presence_markdown(maps: dict[str, PresenceMap], names: dict[str, str]) -> str:
    channels: dict[str, str] = {}
    for pm in maps.values():
        for it in pm.items:
            channels.setdefault(it.channel, it.group)
    chans = sorted(channels, key=lambda c: (GROUP_ORDER.index(channels[c]) if channels[c] in GROUP_ORDER else 99, c))
    slugs = list(maps)
    L = ["# Presence map: where each brand is", "",
         "✔ present · ✘ searched, not found · ? not checked. Cell = size / activity where known. Built by "
         "`agency-growth presence` from the research files and the analysts' `presence-extra.json` "
         "(each row's evidence is in `research/<slug>/presence.json`).", "",
         "| Channel | " + " | ".join(names.get(s, s) for s in slugs) + " |",
         "|---|" + "---|" * len(slugs)]
    for ch in chans:
        cells = []
        for s in slugs:
            it = next((i for i in maps[s].items if i.channel == ch), None)
            if not it or it.present == "unknown":
                cells.append("?")
            elif it.present == "no":
                cells.append("✘")
            else:
                cells.append("✔ " + (it.size or "") if it.size else "✔")
        L.append(f"| {ch.replace('_', ' ')} | " + " | ".join(cells) + " |")
    L += ["", "## Channels per brand", ""]
    for s in slugs:
        sized = [i for i in maps[s].items if i.present == "yes" and i.size]
        L.append(f"- **{names.get(s, s)}**: {len([i for i in maps[s].items if i.present == 'yes'])} channels; "
                 + "; ".join(f"{i.channel.replace('_', ' ')} {i.size}" for i in sized[:5]))
    missing = [names.get(s, s) for s, pm in maps.items() if pm.notes]
    if missing:
        L += ["", f"Not yet checked for marketplaces / quick commerce / apps: {', '.join(missing)}."]
    return "\n".join(L) + "\n"
