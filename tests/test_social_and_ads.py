import json
import shutil
from datetime import date
from pathlib import Path

from agency_growth.analysis.ads import summarize_ads
from agency_growth.analysis.social_growth import run_social_growth
from agency_growth.models.ads import AdLibraryResult
from agency_growth.research import ad_library

FIX = Path(__file__).parent / "fixtures"


def test_ad_summary():
    raw = json.loads((FIX / "meta_ad_cards.json").read_text())
    res = ad_library.from_cards(raw, "Lumen", "lumen", "IN")
    s = summarize_ads(res, today=date(2026, 12, 18))
    assert s.long_runners == 3            # 111 (106 days), 333 (77 days, ended), 444 (74 days)
    assert s.new_last_n_days == 1         # 222 started 1 Dec
    assert s.format_mix["video"] == 2
    assert s.landing_domains == {"lumen.in": 2}
    assert s.launch_months["2026-10"] == 1
    assert s.oldest_active_days == 106


def test_social_growth(tmp_path):
    d = tmp_path / "research" / "lumen"
    d.mkdir(parents=True)
    shutil.copy(FIX / "instagram.json", d / "instagram.json")
    res = ad_library.from_cards(json.loads((FIX / "meta_ad_cards.json").read_text()), "Lumen", "lumen", "IN")
    (d / "ads-meta.json").write_text(json.dumps(res.model_dump(mode="json")))
    out = run_social_growth(d / "instagram.json", d / "ads-meta.json")
    assert out["breakouts"] == 3
    assert out["hike_months"] == ["2026-10"]
    r = json.loads((d / "social-growth.json").read_text(encoding="utf-8"))
    hike = r["hike_months"][0]
    assert hike["collab_posts"] == 2 and len(hike["breakouts"]) == 2 and hike["meta_ads_started"] == 1
    assert r["collab_share"] == round(2 / 24, 3) and r["collab_breakout_rate"] == 1.0
    assert r["engagement_rate_pct"] is not None
    assert any("Reel-first" in s for s in r["signals"])
    md = (d / "social-growth.md").read_text(encoding="utf-8")
    assert "▲ hike" in md and "Breakout posts" in md


def test_ads_model_accepts_agent_json():
    """Agents (Chrome/Firecrawl fallback) write the same shape by hand."""
    r = AdLibraryResult(**{"brand": "X", "url": "https://www.facebook.com/ads/library/?q=x", "source": "chrome",
                           "collected_on": "2026-12-18", "ads": [
                               {"start_date": "2026-11-01", "format": "video", "cta": "Shop now"}]})
    assert r.ads[0].start_date == date(2026, 11, 1)


def test_yearly_points_are_not_monthly_hikes():
    from agency_growth.analysis.social_growth import follower_hikes
    from agency_growth.models.instagram import InstagramData
    hist = [("2023-12-31", 100000), ("2024-12-31", 400000), ("2025-12-31", 700000),
            ("2026-09-30", 900000), ("2026-10-31", 910000), ("2026-11-30", 1000000), ("2026-12-15", 1010000)]
    ig = InstagramData(brand="x", handle="x", url="https://www.instagram.com/x/", collected_on="2026-12-18",
                       source="manual", posts=[], follower_history=[{"date": d, "followers": f} for d, f in hist])
    growth, hikes = follower_hikes(ig)
    assert [h["month"] for h in hikes] == ["2026-11"]
    yearly = next(g for g in growth if g["month"] == "2024-12")
    assert yearly["growth_pct"] is None and yearly["months_covered"] == 12 and yearly["avg_monthly_growth_pct"] > 10
