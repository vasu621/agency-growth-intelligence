from __future__ import annotations

from datetime import date

from pydantic import field_validator

from agency_growth.models.common import DatedModel, Model, parse_day


class VideoStat(Model):
    id: str
    title: str
    url: str
    views: int | None = None
    duration_s: float | None = None
    is_short: bool | None = None
    published: date | None = None

    @field_validator("published", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)


class ChannelStats(DatedModel):
    url: str
    available: bool = True
    error: str | None = None
    channel: str | None = None
    subscribers: int | None = None
    videos: list[VideoStat] = []
    shorts_share: float | None = None
    median_views: float | None = None
    median_views_shorts: float | None = None
    median_views_long: float | None = None
