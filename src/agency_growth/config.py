"""Typed access to config/research_config.yaml and config/scoring_config.yaml."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

from agency_growth.paths import config_dir


class _M(BaseModel):
    model_config = ConfigDict(extra="allow")


class Stage(_M):
    id: str
    name: str
    owner: str
    files: list[str] = []
    optional: bool = False


class ResearchConfig(_M):
    competitors: dict
    market: dict
    crawl: dict
    instagram: dict
    ads: dict
    youtube: dict
    stages: list[Stage]
    final_report_sections: list[str]


class LeverDef(_M):
    name: str
    owner: str
    dimension: str


class ScoringConfig(_M):
    weights: dict[str, float]
    thresholds: dict[str, float]
    evidence_rule: dict
    confidence: dict
    budget: dict
    levers: dict[str, LeverDef]


def _load(name: str, folder: Path | None = None) -> dict:
    path = (folder or config_dir()) / name
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


@lru_cache
def research_config() -> ResearchConfig:
    return ResearchConfig(**_load("research_config.yaml"))


@lru_cache
def scoring_config() -> ScoringConfig:
    cfg = ScoringConfig(**_load("scoring_config.yaml"))
    total = round(sum(cfg.weights.values()), 6)
    if total != 1.0:
        raise ValueError(f"scoring weights must sum to 1.0, got {total}")
    return cfg
