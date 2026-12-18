from __future__ import annotations

from typing import Literal

from pydantic import field_validator, model_validator

from agency_growth.models.common import Model, check_slug


class Competitor(Model):
    name: str
    slug: str
    url: str
    instagram: str | None = None
    youtube: str | None = None
    facebook_page: str | None = None
    group: Literal["direct", "aspirational", "adjacent"]
    why: str
    growth_signal: str | None = None   # one line: why we think this brand grew (with source), if any

    @field_validator("slug")
    @classmethod
    def _s(cls, v):
        return check_slug(v)


class CompetitorList(Model):
    competitors: list[Competitor]
    deep_dive: list[str] = []          # slugs chosen for the social-growth deep dive (S3b)

    @model_validator(mode="after")
    def _check(self):
        n = len(self.competitors)
        if not 4 <= n <= 20:
            raise ValueError(f"need 4-20 competitors, got {n}")
        slugs = [c.slug for c in self.competitors]
        dupes = {s for s in slugs if slugs.count(s) > 1}
        if dupes:
            raise ValueError(f"duplicate slugs: {sorted(dupes)}")
        unknown = [s for s in self.deep_dive if s not in slugs and s != "_client"]
        if unknown:
            raise ValueError(f"deep_dive slugs not in competitors: {unknown}")
        return self
