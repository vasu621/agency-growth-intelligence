import json
import shutil
from datetime import date
from pathlib import Path

from agency_growth.analysis.ads import summarize_ads
from agency_growth.analysis.meta_insights import run_meta_insights
from agency_growth.research import ad_library
from agency_growth.research.facebook import parse_header, to_int

FIX = Path(__file__).parent / "fixtures"


def _page_result():
    html = (FIX / "adlib_page.html").read_text(encoding="utf-8")
    raws, count = ad_library.raw_ads([html])
    return raws, count


def test_raw_ads_and_pick_page():
    search = (FIX / "adlib_search.json").read_text(encoding="utf-8")
    raws, count = ad_library.raw_ads([search, search])     # duplicates are removed
    assert count == 680 and len(raws) == 3
    pages = ad_library._pages(raws)
    assert ad_library.pick_page(pages, "Lumen Jewels")["page_id"] == "123"           # exact name beats "Fans"
    assert ad_library.pick_page(pages, "lumen", "https://www.facebook.com/LumenJewelsFans/")["page_id"] == "555"
    assert ad_library.pick_page(pages, "nothing-like-it") is None


def test_ad_from_raw():
    raws, count = _page_result()
    assert count == 312 and len(raws) == 4
    ads = {a.id: a for a in (ad_library.ad_from_raw(r) for r in raws)}
    assert ads["2"].format == "video" and ads["2"].platforms == ["facebook", "instagram"]
    assert ads["4"].format == "dco" and ads["4"].variants == 3 and ads["4"].platforms == ["instagram"]
    assert ads["5"].format == "catalog" and ads["5"].ai_or_digital_media and ads["5"].headline is None
    assert ads["6"].branded_content_partner == "Riya Styles"
    assert ads["2"].start_date == date.fromtimestamp(1788220800) and ads["2"].cta == "Shop now"


def test_summary_platforms():
    raws, count = _page_result()
    res = ad_library.AdLibraryResult(brand="lumen", url="https://x", total_active=count, page_like_count=102000,
                                     ads=[ad_library.ad_from_raw(r) for r in raws])
    s = summarize_ads(res, today=date(2026, 12, 18))
    assert s.platform_mix == {"facebook": 2, "instagram": 4, "threads": 1}
    assert s.placement_mix == {"facebook+instagram": 2, "instagram (no facebook)": 2}
    assert s.creator_partnership_ads == 1 and s.creator_partners == {"Riya Styles": 1}
    assert s.ai_or_digital_media_ads == 1 and s.page_like_count == 102000


def test_facebook_header():
    fb = parse_header("GIVA\n102K followers • 3 following\nLog in", "GIVA | Facebook",
                      "https://facebook.com/GIVA.official", "giva")
    assert fb.page_name == "GIVA" and fb.followers == 102000 and fb.following == 3 and fb.available
    assert to_int("1.2M") == 1200000 and to_int("3,450") == 3450
    assert not parse_header("This content isn't available", "Facebook", "u", "b").available


def test_meta_insights(tmp_path):
    d = tmp_path / "research" / "lumen"
    d.mkdir(parents=True)
    shutil.copy(FIX / "instagram.json", d / "instagram.json")
    raws, count = _page_result()
    res = ad_library.AdLibraryResult(brand="lumen", url="https://www.facebook.com/ads/library/?view_all_page_id=123",
                                     total_active=count, page_like_count=102000, page_name="Lumen Jewels",
                                     collected_on="2026-12-18", ads=[ad_library.ad_from_raw(r) for r in raws])
    (d / "ads-meta.json").write_text(json.dumps(res.model_dump(mode="json")))
    fb = parse_header("Lumen\n20K followers", "Lumen Jewels | Facebook", "https://facebook.com/lumen", "lumen")
    (d / "facebook.json").write_text(json.dumps(fb.model_dump(mode="json")))
    from agency_growth.analysis.social_growth import run_social_growth
    run_social_growth(d / "instagram.json", d / "ads-meta.json")
    out = run_meta_insights(d)
    r = json.loads((d / "meta-insights.json").read_text(encoding="utf-8"))
    assert r["instagram"]["followers"] == 65000 and r["facebook"]["followers"] == 20000
    assert r["meta_ads"]["instagram_only"] == 2 and r["meta_ads"]["creator_partnership_ads"] == 1
    assert any("Instagram-first" in s for s in out["signals"])
    md = (d / "meta-insights.md").read_text(encoding="utf-8")
    assert "| Followers | 65,000 | 20,000 |" in md and "Longest-running ads" in md


def test_partner_is_creator_not_brand():
    from agency_growth.research.ad_library import ad_from_raw
    base = {"ad_archive_id": "1", "page_name": "GIVA", "page_id": "9", "start_date": 1700000000,
            "publisher_platform": ["FACEBOOK", "INSTAGRAM"]}
    own = {**base, "snapshot": {"display_format": "VIDEO", "page_name": "GIVA",
                                "branded_content": {"page_name": "GIVA"},
                                "body": {"text": "Styled by @giva.co and @priya.styles"}}}
    assert ad_from_raw(own).branded_content_partner == "@priya.styles"
    other = {**base, "snapshot": {"display_format": "VIDEO", "branded_content": {"page_name": "Anicka"}}}
    assert ad_from_raw(other).branded_content_partner == "Anicka"
    hidden = {**base, "snapshot": {"display_format": "IMAGE", "branded_content": {"page_name": "GIVA"},
                                   "body": {"text": "Shop @giva.co"}}}
    assert ad_from_raw(hidden).branded_content_partner == "creator (name not shown)"


def test_facebook_posts_parse():
    from datetime import date

    from agency_growth.research.facebook import _post_date, parse_posts
    units = [
        {"text": "GIVA\n3d\nCelebrate the season with silver that lasts a lifetime, shop the edit\n"
                 "All reactions:\n1.2K\n45 comments\n12 shares",
         "links": [{"href": "https://www.facebook.com/GIVA.official/posts/pfbid0abc", "label": "", "text": "3d"}],
         "labels": [], "video": False},
        {"text": "GIVA\nDecember 2\nOur exchange fest is live in 300 stores across India today\n8.4K views\n230 reactions",
         "links": [{"href": "https://www.facebook.com/reel/123456789", "label": "", "text": "December 2"}],
         "labels": ["230 reactions"], "video": True},
        {"text": "duplicate", "links": [{"href": "https://www.facebook.com/reel/123456789", "text": ""}], "labels": []},
        {"text": "no link unit", "links": [], "labels": []},
    ]
    posts = parse_posts(units, "https://www.facebook.com/GIVA.official", today=date(2026, 12, 18))
    assert len(posts) == 2
    a, b = posts
    assert a.type == "post" and a.date == date(2026, 12, 15) and a.reactions == 1200 and a.comments == 45 and a.shares == 12
    assert a.caption.startswith("Celebrate")
    assert b.type == "reel" and b.date == date(2026, 12, 2) and b.views == 8400 and b.reactions == 230
    assert _post_date(["December 25"], date(2026, 12, 18)) == date(2025, 12, 25)


def test_facebook_without_session_reads_header_only(tmp_path, monkeypatch):
    from agency_growth.integrations import browser
    from agency_growth.research import facebook as fbmod
    monkeypatch.setenv("AGENCY_GROWTH_SESSIONS", str(tmp_path))
    seen = {}

    def fake(url, **kw):
        seen.update(kw)
        return {"html": "<title>GIVA | Facebook</title>", "text": "GIVA\n102K followers • 3 following\nLog in", "responses": []}
    monkeypatch.setattr(browser, "capture_page", fake)
    fb = fbmod.fetch_facebook_page("https://www.facebook.com/GIVA.official/", "giva")
    assert fb.followers == 102000 and fb.posts == [] and seen["storage_state"] is None
    assert any("setup --facebook-login" in n for n in fb.notes)


def test_meta_insights_with_facebook_posts(tmp_path):
    import json

    from agency_growth.analysis.meta_insights import run_meta_insights
    fb = {"brand": "x", "url": "https://www.facebook.com/x", "collected_on": "2026-12-18", "source": "python",
          "page_name": "X", "followers": 10000,
          "posts": [{"url": f"https://www.facebook.com/x/posts/{i}", "date": f"2026-12-{1 + 3 * i:02d}",
                     "type": "reel" if i % 2 else "photo", "reactions": 100 * (i + 1), "comments": 5, "shares": 1}
                    for i in range(5)]}
    (tmp_path / "facebook.json").write_text(json.dumps(fb), encoding="utf-8")
    run_meta_insights(tmp_path)
    r = json.loads((tmp_path / "meta-insights.json").read_text(encoding="utf-8"))
    f = r["facebook"]
    assert f["posts_collected"] == 5 and f["posts_per_week"] == 2.3 and f["top_post"]["reactions"] == 500
    md = (tmp_path / "meta-insights.md").read_text(encoding="utf-8")
    assert "Top Facebook post" in md and "2.3 (5 posts read)" in md
