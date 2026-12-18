from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import field_validator, model_validator

from agency_growth.models.common import Model, parse_day

Use = Literal["heavy", "some", "none", "unknown"]
Dimension = Literal["business", "social", "paid", "influencer", "search", "brand"]

DIMENSION_LEVERS: dict[str, list[str]] = {
    "influencer": ["L01", "L02", "L03"],
    "social": ["L04", "L05", "L06", "L07"],
    "paid": ["L08", "L09"],
    "business": ["L11", "L12", "L13", "L14", "L15"],
    "search": ["L10"],
    "brand": ["L16", "L17"],
}


class LeverEvidence(Model):
    observation: str
    source: str
    tag: Literal["Verified", "Reported"] = "Verified"   # Reported = a claim made by the brand / press, not observed

    @field_validator("source")
    @classmethod
    def _url(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("source must be a URL")
        return v


class LeverUse(Model):
    use: Use
    evidence: list[LeverEvidence] = []

    @model_validator(mode="after")
    def _ev(self):
        if self.use in ("heavy", "some") and not self.evidence:
            raise ValueError("heavy/some needs at least one evidence entry with a URL")
        return self


class LeverFile(Model):
    brand: str
    dimension: Dimension
    researched: date
    levers: dict[str, LeverUse]

    @field_validator("researched", mode="before")
    @classmethod
    def _d(cls, v):
        return parse_day(v)

    @model_validator(mode="after")
    def _owned(self):
        want = set(DIMENSION_LEVERS[self.dimension])
        got = set(self.levers)
        if got != want:
            raise ValueError(
                f"dimension {self.dimension} must list exactly {sorted(want)}; "
                f"missing {sorted(want - got)}, extra {sorted(got - want)}"
            )
        return self
