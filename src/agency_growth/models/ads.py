from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import field_validator

from agency_growth.models.common import DatedModel, Model, parse_day

AdFormat = Literal["video", "image", "carousel", "dco", "catalog", "text", "unknown"]


class Ad(Model):
    id: str | None = None                    # Library ID
    page_name: str | None = None             # advertiser page shown on the card
    start_date: date | None = None
    end_date: date | None = None             # None = still active
    active: bool = True
    format: AdFormat = "unknown"
    platforms: list[str] = []                # facebook, instagram, messenger, audience_network
    cta: str | None = None                   # Shop now, Learn more, Send WhatsApp message ...
    landing_url: str | None = None
    primary_text: str | None = None
    headline: str | None = None
    creative_note: str | None = None         # what the creative shows: UGC, creator, model, product, offer ...
    variants: int | None = None              # "N ads use this creative"
    branded_content_partner: str | None = None  # creator/partner page when run as a paid partnership ad
    ai_or_digital_media: bool | None = None  # Meta's "contains digitally created media" flag

    @field_validator("start_date", "end_date", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)


class AdLibraryResult(DatedModel):
    """Meta Ad Library (network=meta) or Google Ads Transparency (network=google) for one advertiser."""

    brand: str
    network: Literal["meta", "google"] = "meta"
    query: str | None = None
    page_name: str | None = None
    country: str = "IN"
    url: str                                  # the library/transparency URL that was read
    available: bool = True                    # False = tool unavailable or blocked; see error
    error: str | None = None
    total_active: int | None = None           # count shown by the library ("~120 results")
    ads: list[Ad] = []
    formats_seen: list[str] = []              # Google: text, image, video
    page_id: str | None = None                # Meta advertiser page ID (brand-only view)
    page_url: str | None = None               # facebook.com/<page>
    page_like_count: int | None = None        # Facebook page likes, as shown in the Ad Library
    page_categories: list[str] = []
    instagram_handle: str | None = None       # linked Instagram account, if shown


class AdSummary(Model):
    brand: str
    network: str
    total_active: int | None
    ads_read: int
    long_runners: int
    long_runner_days: int
    new_last_n_days: int
    recent_days: int
    format_mix: dict[str, int]
    platform_mix: dict[str, int] = {}         # facebook / instagram / threads / messenger / audience_network
    placement_mix: dict[str, int] = {}        # "facebook+instagram", "instagram only", "facebook only", ...
    creator_partnership_ads: int = 0
    creator_partners: dict[str, int] = {}
    ai_or_digital_media_ads: int = 0
    page_like_count: int | None = None
    cta_mix: dict[str, int]
    landing_domains: dict[str, int]
    launch_months: dict[str, int]             # YYYY-MM -> ads started that month
    oldest_active_days: int | None
    top_long_runners: list[dict]
