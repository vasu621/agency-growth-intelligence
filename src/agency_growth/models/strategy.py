from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator, model_validator

from agency_growth.models.common import LEVER_IDS, Model
from agency_growth.models.levers import LeverEvidence

Score = int


class Factors(Model):
    audience_fit: int = Field(ge=1, le=5)
    industry_evidence: int = Field(ge=1, le=5)
    objective_fit: int = Field(ge=1, le=5)
    budget_feasibility: int = Field(ge=1, le=5)
    expected_impact: int = Field(ge=1, le=5)


class StrategyInput(Model):
    id: str
    scores: Factors
    reason: str
    first_actions: list[str] = Field(min_length=2, max_length=4)
    kpis: list[str] = Field(min_length=2, max_length=3)
    extra_evidence: list[LeverEvidence] = []

    @field_validator("id")
    @classmethod
    def _id(cls, v):
        if v not in LEVER_IDS:
            raise ValueError(f"unknown lever id {v}")
        return v


class StrategyScores(Model):
    """09-strategy-scores.json, written by the growth-director."""

    brand: str
    objective: Literal["sales", "leads", "awareness", "launch"]
    monthly_budget_inr: float | None = None
    strategies: list[StrategyInput]

    @model_validator(mode="after")
    def _all(self):
        ids = [s.id for s in self.strategies]
        missing = sorted(set(LEVER_IDS) - set(ids))
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        if missing or dupes:
            raise ValueError(f"need each of L01-L17 once; missing {missing}, duplicated {dupes}")
        return self


class ScoredLever(Model):
    id: str
    name: str
    fit: float
    priority: Literal["HIGH", "MEDIUM", "Medium (Test)", "LOW"]
    confidence: Literal["high", "medium", "low"]
    capped: bool
    brands_heavy: list[str]
    brands_some: list[str]
    factors: Factors
    reason: str
    first_actions: list[str]
    kpis: list[str]
    evidence: list[LeverEvidence]


class BudgetLine(Model):
    id: str
    name: str
    amount: float
    share: float


class BudgetPlan(Model):
    monthly_budget: float
    lines: list[BudgetLine]
    reserve: float
    note: str = ""
