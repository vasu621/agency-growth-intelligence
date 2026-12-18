"""Detect marketing / analytics / commerce tools from page HTML."""
from __future__ import annotations

from agency_growth.models.website import TechStack

SIGNATURES: dict[str, dict[str, list[str]]] = {
    "platform": {
        "shopify": ["cdn.shopify.com", "Shopify.theme", "shopify-section"],
        "woocommerce": ["woocommerce", "wc-ajax", "/wp-content/plugins/woocommerce"],
        "wordpress": ["/wp-content/", "wp-json"],
        "magento": ["Magento_", "mage/cookies"],
        "wix": ["wix.com", "_wixCIDX"],
        "squarespace": ["squarespace.com"],
        "bigcommerce": ["bigcommerce.com"],
        "nextjs": ["__NEXT_DATA__", "/_next/static"],
        "dukaan": ["mydukaan.io"],
    },
    "analytics": {
        "meta-pixel": ["connect.facebook.net", "fbq("],
        "ga4": ["gtag/js?id=G-", "googletagmanager.com/gtag"],
        "gtm": ["googletagmanager.com/gtm.js", "GTM-"],
        "google-ads": ["gtag/js?id=AW-", "googleadservices.com"],
        "clarity": ["clarity.ms"],
        "hotjar": ["static.hotjar.com"],
        "snap-pixel": ["sc-static.net/scevent"],
        "pinterest-tag": ["pintrk("],
        "tiktok-pixel": ["analytics.tiktok.com"],
    },
    "marketing": {
        "klaviyo": ["klaviyo.com"],
        "moengage": ["moengage"],
        "webengage": ["webengage"],
        "clevertap": ["clevertap"],
        "wigzo": ["wigzo"],
        "omnisend": ["omnisend"],
        "privy": ["privy.com"],
        "gokwik": ["gokwik"],
        "shiprocket-checkout": ["shiprocket", "fastrr"],
        "simpl": ["getsimpl"],
        "zecpe": ["zecpe"],
        "bitespeed": ["bitespeed"],
        "smile-loyalty": ["smile.io"],
        "yotpo-loyalty": ["yotpo.com/loyalty", "swell"],
        "nector": ["nector.io"],
    },
    "payments": {
        "razorpay": ["razorpay"],
        "cashfree": ["cashfree"],
        "payu": ["payu"],
        "phonepe": ["phonepe"],
        "paytm": ["paytm"],
        "stripe": ["js.stripe.com"],
        "cod": ["cash on delivery", "cod available"],
    },
    "reviews": {
        "judgeme": ["judge.me"],
        "yotpo": ["yotpo"],
        "okendo": ["okendo"],
        "loox": ["loox.io"],
        "stamped": ["stamped.io"],
        "trustpilot": ["trustpilot"],
    },
    "chat": {
        "whatsapp": ["wa.me/", "api.whatsapp.com", "whatsapp-widget"],
        "interakt": ["interakt"],
        "gallabox": ["gallabox"],
        "wati": ["wati.io"],
        "tidio": ["tidio"],
        "intercom": ["intercom"],
        "freshchat": ["freshchat"],
        "zoko": ["zoko"],
    },
    "other": {
        "quiz": ["octaneai", "revenuehunt"],
        "ugc-video": ["whatmore", "tolstoy", "videowise", "firework"],
        "subscriptions": ["recharge", "appstle"],
        "influencer-tracking": ["refersion", "goaffpro", "upfluence"],
    },
}


def detect_stack(html: str) -> TechStack:
    low = html.lower()
    found: dict[str, list[str]] = {}
    for group, tools in SIGNATURES.items():
        hits = [name for name, sigs in tools.items() if any(s.lower() in low for s in sigs)]
        found[group] = hits
    platform = next((p for p in found["platform"] if p != "wordpress"), None) or (
        "wordpress" if "wordpress" in found["platform"] else None)
    return TechStack(platform=platform, analytics=found["analytics"], marketing=found["marketing"],
                     payments=found["payments"], reviews=found["reviews"], chat=found["chat"], other=found["other"])


def merge(a: TechStack, b: TechStack) -> TechStack:
    return TechStack(
        platform=a.platform or b.platform,
        **{k: sorted(set(getattr(a, k)) | set(getattr(b, k)))
           for k in ("analytics", "marketing", "payments", "reviews", "chat", "other")})
