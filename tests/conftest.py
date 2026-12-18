import json
from pathlib import Path

import pytest

from agency_growth.models.levers import DIMENSION_LEVERS
from agency_growth.workflow.audit_dir import init_audit

FIX = Path(__file__).parent / "fixtures"
COMPS = [("Alpha Jewels", "alpha", "direct"), ("Beta Silver", "beta", "direct"),
         ("Gamma Gold", "gamma", "aspirational"), ("Delta Charms", "delta", "adjacent")]
# heavy users per lever for the sample audit
HEAVY = {"L01": ["alpha", "beta", "gamma"], "L08": ["alpha", "beta", "gamma", "delta"], "L07": ["alpha"],
         "L12": ["beta"], "L11": ["gamma", "delta"]}


def write_levers(audit: Path, slug: str, heavy: dict):
    for dim, ids in DIMENSION_LEVERS.items():
        levers = {}
        for lid in ids:
            if slug in heavy.get(lid, []):
                levers[lid] = {"use": "heavy", "evidence": [
                    {"observation": f"{slug} does {lid}", "source": f"https://{slug}.example/{lid}"}]}
            else:
                levers[lid] = {"use": "none", "evidence": []}
        d = audit / "research" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / f"levers-{dim}.json").write_text(json.dumps(
            {"brand": slug, "dimension": dim, "researched": "2026-12-18", "levers": levers}), encoding="utf-8")


@pytest.fixture
def audit(tmp_path) -> Path:
    r = init_audit("https://www.clientbrand.in", context="sales, 3L/month", root=tmp_path / "outputs")
    a = Path(r["audit_dir"])
    (a / "competitors.json").write_text(json.dumps({"competitors": [
        {"name": n, "slug": s, "url": f"https://{s}.example", "group": g, "why": "same price band",
         "instagram": f"https://instagram.com/{s}"} for n, s, g in COMPS], "deep_dive": ["alpha"]}), encoding="utf-8")
    for _, s, _ in COMPS:
        write_levers(a, s, HEAVY)
    write_levers(a, "_client", {"L08": ["_client"]})
    return a


def full_scores(brand="clientbrand", budget=300000):
    strategies = []
    for i in range(1, 18):
        lid = f"L{i:02d}"
        hi = lid in ("L01", "L08", "L05")
        strategies.append({"id": lid, "scores": {
            "audience_fit": 5 if hi else 3, "industry_evidence": 5 if hi else 2, "objective_fit": 5 if hi else 3,
            "budget_feasibility": 4 if hi else 3, "expected_impact": 5 if hi else 2},
            "reason": f"reason for {lid}", "first_actions": ["do a", "do b"], "kpis": ["k1", "k2"]})
    return {"brand": brand, "objective": "sales", "monthly_budget_inr": budget, "strategies": strategies}
