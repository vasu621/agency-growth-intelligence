"""Fit score, priority, evidence cap and confidence for the 17 levers."""
from __future__ import annotations

import json
from pathlib import Path

from agency_growth.analysis.budget import split_budget
from agency_growth.config import research_config, scoring_config
from agency_growth.models.levers import LeverEvidence
from agency_growth.models.strategy import ScoredLever, StrategyScores


def score_levers(scores: StrategyScores, matrix: dict) -> list[ScoredLever]:
    cfg = scoring_config()
    w, th = cfg.weights, cfg.thresholds
    cap = cfg.evidence_rule["cap_without_evidence"]
    out = []
    for s in scores.strategies:
        lv = matrix["levers"].get(s.id, {})
        heavy, some = lv.get("heavy", []), lv.get("some", [])
        f = s.scores.model_copy()
        has_evidence = bool(heavy or some or s.extra_evidence)
        capped = False
        if not has_evidence and f.industry_evidence > cap:
            f.industry_evidence = cap
            capped = True
        fit = round(sum(getattr(f, k) * wt for k, wt in w.items()) / 5 * 100, 1)
        if fit >= th["high"]:
            prio = "HIGH"
        elif fit >= th["medium"]:
            prio = "MEDIUM"
        else:
            prio = "LOW"
        if not has_evidence and prio in ("HIGH", "MEDIUM"):
            prio = "Medium (Test)"
        n_brands = len(set(heavy + some)) + (1 if s.extra_evidence else 0)
        conf = ("high" if n_brands >= cfg.confidence["high_min_brands"]
                else "medium" if n_brands >= cfg.confidence["medium_min_brands"] else "low")
        ev = [LeverEvidence(observation=f"{e['brand']}: {e['observation']}", source=e["source"], tag=e.get("tag", "Verified"))
              for e in lv.get("evidence", [])][:6] + list(s.extra_evidence)
        out.append(ScoredLever(
            id=s.id, name=cfg.levers[s.id].name, fit=fit, priority=prio, confidence=conf, capped=capped,
            brands_heavy=heavy, brands_some=some, factors=f, reason=s.reason,
            first_actions=s.first_actions, kpis=s.kpis, evidence=ev))
    order = {"HIGH": 0, "MEDIUM": 1, "Medium (Test)": 2, "LOW": 3}
    return sorted(out, key=lambda x: (order[x.priority], -x.fit))


def scenarios(scores: StrategyScores) -> list[float]:
    base = [float(x) for x in research_config().market["budget_scenarios_monthly"]]
    if scores.monthly_budget_inr and scores.monthly_budget_inr not in base:
        base.append(float(scores.monthly_budget_inr))
    return sorted(base)


def inr(x: float) -> str:
    if x >= 1e7:
        return f"₹{x / 1e7:.2f} Cr"
    if x >= 1e5:
        return f"₹{x / 1e5:.2f} L"
    return f"₹{x:,.0f}"


def prioritization_markdown(scores: StrategyScores, levers: list[ScoredLever], plans: list) -> str:
    cfg = scoring_config()
    w = cfg.weights
    L = ["# Strategy prioritization", "",
         f"Brand: **{scores.brand}** · objective: **{scores.objective}** · monthly budget: "
         f"{inr(scores.monthly_budget_inr) if scores.monthly_budget_inr else 'not given (scenarios below)'}", "",
         "Fit = Σ(weight × factor) / 5 × 100. Weights: " +
         ", ".join(f"{k.replace('_', ' ')} {v:.0%}" for k, v in w.items()) +
         f". HIGH ≥ {cfg.thresholds['high']:.0f}, MEDIUM ≥ {cfg.thresholds['medium']:.0f}. "
         "A lever no comparable brand uses is capped to **Medium (Test)**.", "",
         "| # | Lever | Fit | Priority | Confidence | Comparables heavy / some | Aud | Evd | Obj | Bud | Imp |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, x in enumerate(levers, 1):
        f = x.factors
        cap = " (capped)" if x.capped else ""
        L.append(f"| {n} | {x.id} {x.name} | {x.fit:.0f} | **{x.priority}** | {x.confidence} | "
                 f"{len(x.brands_heavy)} / {len(x.brands_some)} | {f.audience_fit} | {f.industry_evidence}{cap} | "
                 f"{f.objective_fit} | {f.budget_feasibility} | {f.expected_impact} |")
    for prio in ("HIGH", "MEDIUM", "Medium (Test)", "LOW"):
        group = [x for x in levers if x.priority == prio]
        if not group:
            continue
        L += ["", f"## {prio}", ""]
        for x in group:
            L += [f"### {x.id} {x.name} · fit {x.fit:.0f} · confidence {x.confidence}", "",
                  f"**Why:** {x.reason}", ""]
            if x.brands_heavy or x.brands_some:
                L.append(f"**Comparables using it:** heavy: {', '.join(x.brands_heavy) or '-'}; "
                         f"some: {', '.join(x.brands_some) or '-'}")
                L.append("")
            if prio != "LOW":
                L += ["**First actions:**"] + [f"{i}. {a}" for i, a in enumerate(x.first_actions, 1)] + [""]
                L += ["**KPIs:** " + "; ".join(x.kpis), ""]
            if x.evidence:
                L += ["**Evidence:**"] + [f"- {e.observation} ({e.tag}: {e.source})" for e in x.evidence[:4]] + [""]
    L += ["", "## Budget allocation scenarios (estimate)", "",
          "75% to HIGH levers, 20% to MEDIUM / Medium (Test), 5% reserve (95/5 when there is no MEDIUM; "
          "90/10 to MEDIUM when there is no HIGH). Inside a group, money follows fit × spend intensity "
          "(how much a lever needs to run at a meaningful level).", ""]
    ids = [line.id for line in plans[0].lines] if plans else []
    if plans and ids:
        L.append("| Lever | " + " | ".join(inr(p.monthly_budget) + "/mo" for p in plans) + " |")
        L.append("|---|" + "---|" * len(plans))
        for lid in ids:
            name = next(line.name for line in plans[0].lines if line.id == lid)
            vals = [next((inr(line.amount) for line in p.lines if line.id == lid), "-") for p in plans]
            L.append(f"| {lid} {name} | " + " | ".join(vals) + " |")
        L.append("| Reserve | " + " | ".join(inr(p.reserve) for p in plans) + " |")
    else:
        L.append(plans[0].note if plans else "No scenarios.")
    return "\n".join(L) + "\n"


def run_score(audit_dir: Path) -> dict:
    scores = StrategyScores(**json.loads((audit_dir / "09-strategy-scores.json").read_text(encoding="utf-8")))
    mpath = audit_dir / "08-competitor-matrix.json"
    if not mpath.is_file():
        raise FileNotFoundError("08-competitor-matrix.json missing: run `matrix` first")
    matrix = json.loads(mpath.read_text(encoding="utf-8"))
    levers = score_levers(scores, matrix)
    plans = [split_budget(levers, b) for b in scenarios(scores)]
    computed = {"brand": scores.brand, "objective": scores.objective,
                "monthly_budget_inr": scores.monthly_budget_inr,
                "levers": [x.model_dump(mode="json") for x in levers],
                "budget_scenarios": [p.model_dump(mode="json") for p in plans]}
    (audit_dir / "09-strategy-scores.computed.json").write_text(
        json.dumps(computed, indent=2, ensure_ascii=False), encoding="utf-8")
    (audit_dir / "09-strategy-prioritization.md").write_text(
        prioritization_markdown(scores, levers, plans), encoding="utf-8")
    return {"high": [x.id for x in levers if x.priority == "HIGH"],
            "medium": [x.id for x in levers if x.priority == "MEDIUM"],
            "medium_test": [x.id for x in levers if x.priority == "Medium (Test)"],
            "low": [x.id for x in levers if x.priority == "LOW"],
            "files": ["09-strategy-prioritization.md", "09-strategy-scores.computed.json"]}
