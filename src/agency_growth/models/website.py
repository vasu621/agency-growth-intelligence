from __future__ import annotations

from agency_growth.models.common import DatedModel, Model


class Product(Model):
    title: str
    price: float | None = None
    compare_at_price: float | None = None
    currency: str | None = None
    url: str | None = None
    category: str | None = None


class PriceStats(Model):
    count: int = 0
    min: float | None = None
    median: float | None = None
    max: float | None = None
    currency: str | None = None
    discounted_share: float | None = None  # share of products with compare_at > price


class TechStack(Model):
    platform: str | None = None              # shopify | woocommerce | magento | custom ...
    analytics: list[str] = []                # ga4, gtm, meta-pixel, clarity, hotjar ...
    marketing: list[str] = []                # klaviyo, moengage, webengage, wigzo ...
    payments: list[str] = []                 # razorpay, cashfree, payu, cod ...
    reviews: list[str] = []                  # judgeme, yotpo, okendo, loox ...
    chat: list[str] = []                     # whatsapp, interakt, gallabox, tidio ...
    other: list[str] = []


class SocialLinks(Model):
    instagram: str | None = None
    facebook: str | None = None
    youtube: str | None = None
    linkedin: str | None = None
    x: str | None = None
    pinterest: str | None = None
    whatsapp: str | None = None
    tiktok: str | None = None


class PageInfo(Model):
    url: str
    title: str | None = None
    description: str | None = None
    h1: list[str] = []
    status: int | None = None


class WebsiteSnapshot(DatedModel):
    url: str
    final_url: str | None = None
    blocked: bool = False
    error: str | None = None
    title: str | None = None
    description: str | None = None
    headlines: list[str] = []
    offers: list[str] = []                   # banners like "Flat 20% off", "Free shipping above ..."
    pages: list[PageInfo] = []
    products: list[Product] = []
    price_stats: PriceStats = PriceStats()
    categories: list[str] = []
    stack: TechStack = TechStack()
    socials: SocialLinks = SocialLinks()
    rating: float | None = None
    review_count: int | None = None
    notes: list[str] = []
