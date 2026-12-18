"""Budget split per scenario: pools by priority, then fit x spend intensity inside a pool."""
from __future__ import annotations

from agency_growth.config import scoring_config
from agency_growth.models.strategy import BudgetLine, BudgetPlan, ScoredLever


def split_budget(levers: list[ScoredLever], monthly: float) -> BudgetPlan:
    cfg = scoring_config().budget
    intensity = cfg["spend_intensity"]
    high = [x for x in levers if x.priority == "HIGH"]
    med = [x for x in levers if x.priority in ("MEDIUM", "Medium (Test)")]
    if high and med:
        rule, pools = cfg["with_high_and_medium"], [(high, "high"), (med, "medium")]
    elif high:
        rule, pools = cfg["high_only"], [(high, "high")]
    elif med:
        rule, pools = cfg["medium_only"], [(med, "medium")]
    else:
        return BudgetPlan(monthly_budget=monthly, lines=[], reserve=monthly,
                          note="No lever reached MEDIUM; keep the budget as a test reserve.")
    lines = []
    for group, key in pools:
        pool = monthly * rule[key]
        weights = {x.id: x.fit * intensity.get(x.id, 1.0) for x in group}
        total = sum(weights.values()) or 1.0
        for x in group:
            amt = round(pool * weights[x.id] / total, -2)
            lines.append(BudgetLine(id=x.id, name=x.name, amount=amt, share=round(amt / monthly, 4)))
    reserve = round(monthly - sum(line.amount for line in lines), 2)
    note = "Reserve = testing / opportunistic budget (new creators, trends, winning-ad scale-up)."
    return BudgetPlan(monthly_budget=monthly, lines=lines, reserve=reserve, note=note)
