"""Validate every JSON file of an audit against the data contracts."""
from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, ValidationError

from agency_growth.models.ads import AdLibraryResult
from agency_growth.models.brand import BrandIdentity, GrowthEngines, PresenceMap, RatingFile, SeoReport
from agency_growth.models.competitor import CompetitorList
from agency_growth.models.facebook import FacebookData
from agency_growth.models.instagram import InstagramData
from agency_growth.models.levers import LeverFile
from agency_growth.models.strategy import StrategyScores
from agency_growth.models.website import WebsiteSnapshot
from agency_growth.models.youtube import ChannelStats

CONTRACTS: dict[str, type[BaseModel]] = {
    "competitors.json": CompetitorList,
    "09-strategy-scores.json": StrategyScores,
    "website.json": WebsiteSnapshot,
    "instagram.json": InstagramData,
    "facebook.json": FacebookData,
    "ads-meta.json": AdLibraryResult,
    "ads-google.json": AdLibraryResult,
    "youtube.json": ChannelStats,
    "brand-identity.json": BrandIdentity,
    "seo.json": SeoReport,
    "presence-extra.json": PresenceMap,
    "presence.json": PresenceMap,
    "07b-growth-engines.json": GrowthEngines,
}


def model_for(path: Path) -> type[BaseModel] | None:
    if path.name.startswith("levers-"):
        return LeverFile
    if path.name.startswith("ratings-"):
        return RatingFile
    return CONTRACTS.get(path.name)


def _fmt(e: ValidationError) -> list[str]:
    return [f"{'.'.join(str(x) for x in err['loc']) or '(root)'}: {err['msg']}" for err in e.errors()[:10]]


def validate_file(path: Path) -> list[str]:
    model = model_for(path)
    if model is None:
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"invalid JSON: {e}"]
    try:
        model(**data)
    except ValidationError as e:
        return _fmt(e)
    except TypeError as e:
        return [str(e)]
    return []


def validate_audit(audit_dir: Path) -> dict:
    errors, checked = {}, 0
    for path in sorted(audit_dir.rglob("*.json")):
        if path.name.endswith((".summary.json", ".computed.json")) or path.name in (
                "08-competitor-matrix.json", "social-growth.json", "meta-insights.json", "audit.json",
                "08b-channel-scorecard.json"):
            continue
        if model_for(path) is None:
            continue
        checked += 1
        errs = validate_file(path)
        if errs:
            errors[str(path.relative_to(audit_dir))] = errs
    # each competitor should have a research folder once S3 has run
    comp = audit_dir / "competitors.json"
    warnings, missing = [], {}
    if comp.is_file() and "competitors.json" not in errors:
        cl = CompetitorList(**json.loads(comp.read_text(encoding="utf-8")))
        for c in cl.competitors:
            if not (audit_dir / "research" / c.slug).is_dir():
                warnings.append(f"research/{c.slug}/ not created yet")
        missing = missing_by_brand(audit_dir, ["_client"] + [c.slug for c in cl.competitors])
    return {"ok": not errors, "checked": checked, "errors": errors, "warnings": warnings,
            "missing_by_owner": missing}


# file -> agent (or orchestrator command) that writes it, per brand
EXPECTED = {
    "website.json": "scan-competitors", "seo.json": "scan-competitors", "brand-identity.json": "scan-competitors",
    "levers-business.json": "competitor-analyst", "levers-social.json": "social-media-analyst",
    "levers-paid.json": "performance-analyst", "levers-influencer.json": "influencer-analyst",
    "levers-search.json": "search-analyst", "levers-brand.json": "brand-experience-analyst",
    "ratings-search.json": "search-analyst", "presence-extra.json": "search-analyst",
    "ratings-brand.json": "brand-experience-analyst",
}


def missing_by_brand(audit_dir: Path, slugs: list[str]) -> dict[str, dict[str, list[str]]]:
    """{owner: {slug: [missing files]}} once S3 has started (any levers file exists). Tells the orchestrator which
    analyst to relaunch for which brands."""
    research = audit_dir / "research"
    if not research.is_dir() or not any(research.glob("*/levers-*.json")):
        return {}
    out: dict[str, dict[str, list[str]]] = {}
    for slug in slugs:
        for f, owner in EXPECTED.items():
            if slug == "_client" and f == "presence-extra.json":
                continue  # the client's is written by brand-researcher in S1 and is optional
            if not (research / slug / f).is_file():
                out.setdefault(owner, {}).setdefault(slug, []).append(f)
    return out
