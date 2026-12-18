from __future__ import annotations

import re
from datetime import date

from pydantic import BaseModel, ConfigDict, field_validator

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LEVER_IDS = [f"L{i:02d}" for i in range(1, 18)]


class Model(BaseModel):
    """Base: ignore unknown keys from agents but keep them out of the data."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)


def check_slug(v: str) -> str:
    if not SLUG_RE.match(v):
        raise ValueError(f"slug must be lowercase a-z0-9 with hyphens, got {v!r}")
    return v


def parse_day(v):
    """Accept YYYY-MM-DD or a full ISO timestamp; return a date or None."""
    if v in (None, ""):
        return None
    if isinstance(v, date):
        return v
    s = str(v).strip()[:10]
    return date.fromisoformat(s)


class DatedModel(Model):
    collected_on: date | None = None
    source: str | None = None  # "python" | "firecrawl" | "chrome" | "manual" | url

    @field_validator("collected_on", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)
