import json
import re
from pathlib import Path

from agency_growth.integrations.http import PoliteClient
from agency_growth.research import ad_library, google_ads
from agency_growth.research.socials import instagram_handle
from agency_growth.research.website import crawl
from agency_growth.research.youtube import from_info

FIX = Path(__file__).parent / "fixtures"


def test_crawl_shopify(httpx_mock):
    home = (FIX / "shopify_home.html").read_text(encoding="utf-8")
    httpx_mock.add_response(url="https://lumen.in/robots.txt", status_code=404, is_reusable=True)
    httpx_mock.add_response(url="https://lumen.in", text=home, headers={"content-type": "text/html"})
    httpx_mock.add_response(url=re.compile(r"https://lumen\.in/products\.json.*"),
                            json=json.loads((FIX / "products.json").read_text()), is_reusable=True)
    httpx_mock.add_response(url=re.compile(r"https://lumen\.in/(collections|pages).*"), text=home,
                            headers={"content-type": "text/html"}, is_reusable=True)
    snap = crawl("lumen.in", client=PoliteClient(rate=0))
    assert not snap.blocked
    assert snap.stack.platform == "shopify"
    assert {"meta-pixel", "ga4"} <= set(snap.stack.analytics)
    assert "klaviyo" in snap.stack.marketing and "razorpay" in snap.stack.payments
    assert "judgeme" in snap.stack.reviews and "whatsapp" in snap.stack.chat
    assert snap.price_stats.count == 10 and snap.price_stats.min == 600 and snap.price_stats.max == 1500
    assert snap.price_stats.discounted_share == 0.5
    assert snap.categories[0] == "Rings (6)"
    assert instagram_handle(snap.socials.instagram) == "lumenjewels"
    assert snap.socials.youtube.endswith("@lumenjewels")
    assert any("20% OFF" in o for o in snap.offers)
    assert snap.rating == 4.7 and snap.review_count == 2310


def test_crawl_blocked(httpx_mock):
    httpx_mock.add_response(url="https://blocked.in/robots.txt", status_code=404)
    httpx_mock.add_response(url="https://blocked.in", status_code=403, is_reusable=True)
    snap = crawl("https://blocked.in", client=PoliteClient(rate=0))
    assert snap.blocked and "403" in snap.error


def test_robots_disallow(httpx_mock):
    httpx_mock.add_response(url="https://norobots.in/robots.txt", text="User-agent: *\nDisallow: /\n")
    snap = crawl("https://norobots.in", client=PoliteClient(rate=0))
    assert snap.blocked and "robots" in snap.error


def test_meta_ad_cards():
    raw = json.loads((FIX / "meta_ad_cards.json").read_text())
    res = ad_library.from_cards(raw, "Lumen", "lumen jewels", "IN")
    assert res.total_active == 1240 and len(res.ads) == 4
    a = {x.id: x for x in res.ads}
    assert a["111"].format == "video" and a["111"].cta == "Shop now"
    assert a["111"].landing_url == "https://lumen.in/products/ring-1"
    assert str(a["111"].start_date) == "2026-09-03"
    assert a["222"].format == "carousel" and a["222"].cta == "Learn more"
    assert not a["333"].active and str(a["333"].end_date) == "2026-03-20"
    assert a["444"].variants == 3 and str(a["444"].start_date) == "2026-10-05"
    assert "facebook.com/ads/library" in ad_library.library_url("lumen jewels")


def test_google_parse():
    r = google_ads.parse({"text": "Lumen\n~45 ads\nFormat: Video Image"}, "lumen.in", "IN")
    assert r.total_active == 45 and r.formats_seen == ["image", "video"]
    r2 = google_ads.parse({"text": "We didn't find any ads"}, "x.in", "IN")
    assert r2.total_active == 0


def test_youtube_from_info():
    info = json.loads((FIX / "youtube_info.json").read_text())
    s = from_info(info, "https://www.youtube.com/@lumenjewels")
    assert s.subscribers == 12000 and len(s.videos) == 3
    assert s.shorts_share == round(1 / 3, 3)
    assert s.median_views_long == 3250 and s.median_views_shorts == 40000
