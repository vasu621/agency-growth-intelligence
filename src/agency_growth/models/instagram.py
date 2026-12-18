from __future__ import annotations

import datetime as dt
from typing import Literal

from pydantic import field_validator

from agency_growth.models.common import DatedModel, Model, parse_day

PostType = Literal["reel", "carousel", "image", "video", "unknown"]


class IgPost(Model):
    url: str
    date: dt.date | None = None
    type: PostType = "unknown"
    likes: int | None = None
    comments: int | None = None
    views: int | None = None                 # reels plays, if visible
    caption: str | None = None
    collab_with: list[str] = []              # co-author / tagged creator handles
    paid_partnership: bool = False           # "Paid partnership" label visible
    ai_label: bool = False                   # Instagram's "AI info" / "AI content" label visible
    author: str | None = None                # account that published it, if not the brand (collab shown on grid)
    hashtags: list[str] = []
    audio: str | None = None                 # trending audio name, original audio ...
    hook: str | None = None                  # first line / on-screen hook, as observed
    theme: str | None = None                 # agent's label: product demo, UGC, founder, trend, meme, offer ...

    @field_validator("date", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)


class FollowerPoint(Model):
    date: dt.date
    followers: int

    @field_validator("date", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)


class IgProfile(Model):
    followers: int | None = None
    following: int | None = None
    posts: int | None = None
    bio: str | None = None
    external_url: str | None = None
    verified: bool | None = None


class InstagramData(DatedModel):
    """Collected by an agent (Firecrawl / browser at human speed) from public pages."""

    brand: str
    handle: str
    url: str
    profile: IgProfile = IgProfile()
    posts: list[IgPost] = []
    follower_history: list[FollowerPoint] = []   # e.g. from Social Blade
    follower_history_source: str | None = None
    notes: list[str] = []
