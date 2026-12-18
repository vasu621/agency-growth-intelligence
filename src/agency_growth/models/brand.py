"""Brand identity (look & feel), SEO health and the cross-channel presence map."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator, model_validator

from agency_growth.models.common import DatedModel, Model


class FontUse(Model):
    family: str
    elements: int = 0                        # visible elements using it


class ColorUse(Model):
    hex: str
    share: float                             # share of visible painted area (0-1)


class BrandIdentity(DatedModel):
    brand: str
    url: str
    available: bool = True
    error: str | None = None
    heading_font: str | None = None
    body_font: str | None = None
    button_font: str | None = None
    fonts: list[FontUse] = []                # all families, most used first
    font_sources: list[str] = []             # google fonts / adobe / self-hosted names
    background: str | None = None
    text_color: str | None = None
    button_bg: str | None = None
    button_text: str | None = None
    palette: list[ColorUse] = []
    logo_url: str | None = None
    theme_color: str | None = None
    og_image: str | None = None
    headlines: list[str] = []                # hero / section headlines (tone of voice)
    ctas: list[str] = []                     # button texts
    image_count: int | None = None
    popups_on_load: int | None = None        # dialogs / modals visible after load
    mobile_lcp_seconds: float | None = None  # measured in local Chromium, slow 4G + 4x CPU (see speed_conditions)
    mobile_cls: float | None = None
    mobile_load_seconds: float | None = None
    page_weight_kb: int | None = None
    requests: int | None = None
    speed_conditions: str | None = None
    screenshots: dict[str, str] = {}         # desktop / mobile / desktop_full -> file path
    notes: list[str] = []


class SeoPage(Model):
    url: str
    status: int | None = None
    title: str | None = None
    title_length: int | None = None
    description: str | None = None
    description_length: int | None = None
    h1: list[str] = []
    canonical: str | None = None
    noindex: bool = False
    lang: str | None = None
    schema_types: list[str] = []
    images: int = 0
    images_missing_alt: int = 0
    words: int | None = None
    issues: list[str] = []


class SeoReport(DatedModel):
    brand: str
    url: str
    available: bool = True
    error: str | None = None
    robots_txt: bool | None = None
    sitemap_urls: int | None = None          # URLs listed in the sitemap(s)
    sitemap_by_type: dict[str, int] = {}     # product / collection / blog / page / other
    blog_posts: int | None = None
    blog_latest: str | None = None           # newest lastmod among blog URLs (YYYY-MM-DD)
    pages: list[SeoPage] = []
    pagespeed_mobile: int | None = None      # Google PageSpeed performance score 0-100
    lcp_seconds: float | None = None
    cls: float | None = None
    pagespeed_seo: int | None = None         # Lighthouse SEO category 0-100
    onpage_score: int | None = None          # this tool's checklist score 0-100
    issues: list[str] = []
    notes: list[str] = []


Status = Literal["yes", "no", "unknown"]


class PresenceItem(Model):
    channel: str                             # instagram, facebook, amazon, blinkit, google_reviews, app ...
    group: str = "other"                     # social | marketplace | quick_commerce | search | app | offline | other
    present: Status = "unknown"
    url: str | None = None
    size: str | None = None                  # "1.2M followers", "4.3★ from 2,140 ratings", "312 products"
    activity: str | None = None              # "12 posts/week", "462 active ads", "last post 2026-03"
    evidence: str | None = None              # URL or file the row is based on
    source: str = "tool"                     # tool | agent


class PresenceMap(DatedModel):
    brand: str
    items: list[PresenceItem] = []
    notes: list[str] = []


ROWS = ["brand_identity", "website_experience", "offer_proof", "seo", "google_presence", "reputation", "instagram",
        "facebook",
        "meta_ads", "google_ads", "creators_ugc", "youtube", "linkedin", "marketplaces", "quick_commerce",
        "retention", "pr_community", "offline"]


class Rating(Model):
    score: float = Field(ge=0, le=10)              # 0-10
    reason: str
    evidence: str                            # URL, or a local screenshot path for look-and-feel judgements


class RatingFile(Model):
    """research/<slug>/ratings-<owner>.json: analyst ratings that replace the automatic scorecard value."""

    brand: str
    ratings: dict[str, Rating]

    @field_validator("ratings")
    @classmethod
    def _rows(cls, v):
        bad = sorted(set(v) - set(ROWS))
        if bad:
            raise ValueError(f"unknown scorecard rows {bad}; use {ROWS}")
        return v


ENGINES = ["search_seo", "instagram_content", "creators", "celebrity", "performance_ads", "marketplace",
           "quick_commerce", "offline_retail", "community_pr_drops", "ai_content", "offers_discounts",
           # B2B / services engines
           "local_reviews", "linkedin_thought_leadership", "partner_ecosystem", "case_studies_proof",
           "directories_listings", "outbound_sales", "events_tenders"]


class EngineEvidence(Model):
    observation: str
    source: str
    tag: Literal["Verified", "Reported", "Inferred"] = "Verified"


class GrowthEngine(Model):
    slug: str
    primary: str
    secondary: list[str] = []
    evidence: list[EngineEvidence] = []
    why_it_works: str
    weak_channels: list[str] = []
    lesson_for_client: str | None = None
    fits_client: Literal["yes", "test", "no"] | None = None
    levers: list[str] = []

    @field_validator("primary")
    @classmethod
    def _p(cls, v):
        if v not in ENGINES:
            raise ValueError(f"primary must be one of {ENGINES}")
        return v

    @field_validator("secondary", "weak_channels")
    @classmethod
    def _s(cls, v):
        bad = [x for x in v if x not in ENGINES]
        if bad:
            raise ValueError(f"unknown engines {bad}; use {ENGINES}")
        return v

    @model_validator(mode="after")
    def _ev(self):
        if not self.evidence:
            raise ValueError("each brand needs at least one evidence entry for its engine")
        if self.slug != "_client" and self.fits_client is None:
            raise ValueError("fits_client (yes / test / no) is required for competitors")
        return self


class GrowthEngines(Model):
    """AUDIT_DIR/07b-growth-engines.json"""

    brands: list[GrowthEngine]
