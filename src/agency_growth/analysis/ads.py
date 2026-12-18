"""Summarise an ads-meta.json / ads-google.json: probable winners, testing velocity, formats."""
from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path

from agency_growth.config import research_config
from agency_growth.models.ads import AdLibraryResult, AdSummary
from agency_growth.paths import domain_of


def summarize_ads(res: AdLibraryResult, today: date | None = None) -> AdSummary:
    cfg = research_config().ads
    long_days, recent_days = int(cfg["long_runner_days"]), int(cfg["recent_days"])
    today = today or res.collected_on or date.today()

    def run_days(ad) -> int | None:
        if not ad.start_date:
            return None
        end = ad.end_date or today
        return (end - ad.start_date).days

    runs = [(ad, run_days(ad)) for ad in res.ads]
    long = sorted([(a, d) for a, d in runs if d is not None and d >= long_days], key=lambda t: -t[1])
    new = [a for a, d in runs if a.start_date and (today - a.start_date).days <= recent_days]
    active_runs = [d for a, d in runs if d is not None and a.active]
    plat = Counter(pl for a in res.ads for pl in set(a.platforms))
    fb_ig = {"facebook", "instagram"}

    def placement(a) -> str:
        s = set(a.platforms)
        if not s:
            return "unknown"
        if fb_ig <= s:
            return "facebook+instagram"
        if "instagram" in s:
            return "instagram (no facebook)"
        if "facebook" in s:
            return "facebook (no instagram)"
        return "other"
    partners: Counter = Counter()
    shown: dict[str, str] = {}   # one name per creator: "@mostlysane" and "MostlySane" are the same partner
    for ad in res.ads:
        name = ad.branded_content_partner
        if not name:
            continue
        key = "".join(ch for ch in name.lower() if ch.isalnum())
        if name.startswith("@") or key not in shown:
            shown[key] = name if (name.startswith("@") or key not in shown) else shown[key]
        partners[key] += 1
    partners = Counter({shown[k]: v for k, v in partners.items()})
    return AdSummary(
        brand=res.brand, network=res.network, total_active=res.total_active, ads_read=len(res.ads),
        long_runners=len(long), long_runner_days=long_days, new_last_n_days=len(new), recent_days=recent_days,
        format_mix=dict(Counter(a.format for a in res.ads)),
        platform_mix=dict(plat), placement_mix=dict(Counter(placement(a) for a in res.ads)),
        creator_partnership_ads=sum(partners.values()), creator_partners=dict(partners.most_common(15)),
        ai_or_digital_media_ads=sum(1 for a in res.ads if a.ai_or_digital_media),
        page_like_count=res.page_like_count,
        cta_mix=dict(Counter(a.cta for a in res.ads if a.cta)),
        landing_domains=dict(Counter(domain_of(a.landing_url) for a in res.ads if a.landing_url)),
        launch_months=dict(sorted(Counter(a.start_date.strftime("%Y-%m") for a in res.ads if a.start_date).items())),
        oldest_active_days=max(active_runs) if active_runs else None,
        top_long_runners=[{"id": a.id, "days": d, "format": a.format, "cta": a.cta, "headline": a.headline,
                           "platforms": a.platforms, "partner": a.branded_content_partner,
                           "creative_note": a.creative_note,
                           "text": (a.primary_text or "")[:160]} for a, d in long[:8]],
    )


def analyze_file(path: Path) -> dict:
    res = AdLibraryResult(**json.loads(path.read_text(encoding="utf-8")))
    summary = summarize_ads(res)
    out = path.with_name(path.stem + ".summary.json")
    out.write_text(json.dumps(summary.model_dump(mode="json"), indent=2, ensure_ascii=False), encoding="utf-8")
    return {"file": str(out), **summary.model_dump(mode="json")}
