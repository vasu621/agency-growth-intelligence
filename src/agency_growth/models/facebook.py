from __future__ import annotations

import datetime as dt

from pydantic import field_validator

from agency_growth.models.common import DatedModel, Model, parse_day


class FbPost(Model):
    url: str
    date: dt.date | None = None
    type: str = "unknown"                    # reel | video | photo | album | link | text | unknown
    reactions: int | None = None
    comments: int | None = None
    shares: int | None = None
    views: int | None = None
    caption: str | None = None
    theme: str | None = None

    @field_validator("date", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)


class FacebookData(DatedModel):
    """Public Facebook page facts (Python reads the header; agents may add posts)."""

    brand: str
    url: str
    available: bool = True
    error: str | None = None
    page_name: str | None = None
    followers: int | None = None
    following: int | None = None
    likes: int | None = None                 # page likes (also in the Ad Library)
    category: str | None = None
    posts: list[FbPost] = []                 # optional; Facebook hides posts from logged-out visitors
    notes: list[str] = []
