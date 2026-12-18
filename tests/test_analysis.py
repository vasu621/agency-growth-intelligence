import json

from conftest import full_scores

from agency_growth.analysis.evidence import run_check, scan_text
from agency_growth.analysis.matrix import write_matrix
from agency_growth.analysis.scoring import run_score


def test_matrix(audit):
    r = write_matrix(audit)
    assert r["brands"] == 4 and not r["errors"]
    m = json.loads((audit / "08-competitor-matrix.json").read_text(encoding="utf-8"))
    assert m["levers"]["L08"]["heavy"] == ["alpha", "beta", "gamma", "delta"]
    assert m["levers"]["L08"]["client_use"] == "heavy"
    assert m["levers"]["L05"]["heavy"] == []
    md = (audit / "08-competitor-matrix.md").read_text(encoding="utf-8")
    assert "Client today" in md and "Evidence index" in md


def test_scoring_and_budget(audit):
    write_matrix(audit)
    (audit / "09-strategy-scores.json").write_text(json.dumps(full_scores()))
    r = run_score(audit)
    assert r["high"] == ["L01", "L08"] or sorted(r["high"]) == ["L01", "L08"]
    assert r["medium_test"] == ["L05"]          # no comparable uses AI content -> capped
    comp = json.loads((audit / "09-strategy-scores.computed.json").read_text(encoding="utf-8"))
    lv = {x["id"]: x for x in comp["levers"]}
    assert lv["L01"]["fit"] == 97.0 and lv["L05"]["capped"] and lv["L05"]["factors"]["industry_evidence"] == 2
    assert lv["L08"]["confidence"] == "high"
    plan = next(p for p in comp["budget_scenarios"] if p["monthly_budget"] == 300000)
    amounts = {x["id"]: x["amount"] for x in plan["lines"]}
    assert amounts == {"L01": 75000, "L08": 150000, "L05": 60000}
    assert plan["reserve"] == 15000
    assert [p["monthly_budget"] for p in comp["budget_scenarios"]] == [100000, 300000, 1000000]


def test_budget_no_medium(audit):
    write_matrix(audit)
    s = full_scores(budget=None)
    for x in s["strategies"]:
        if x["id"] == "L05":
            x["scores"] = {k: 1 for k in x["scores"]}
    (audit / "09-strategy-scores.json").write_text(json.dumps(s))
    run_score(audit)
    comp = json.loads((audit / "09-strategy-scores.computed.json").read_text(encoding="utf-8"))
    plan = comp["budget_scenarios"][0]
    assert round(sum(x["amount"] for x in plan["lines"]) / plan["monthly_budget"], 2) == 0.95


def test_scan_text():
    t = ("A (Verified: https://a.com) B (Reported: https://b.com) C (Inferred) D (Not found: Ad Library) "
         "E (Verified) F (Reported: press)")
    c = scan_text(t)
    assert c == {"verified": 2, "reported": 2, "inferred": 1, "not_found": 1, "unsourced": 2}


def test_check_keeps_manual(audit):
    (audit / "01-brand-profile.md").write_text("Sells rings (Verified: https://x.com) (Inferred)", encoding="utf-8")
    r = run_check(audit)
    assert r["verdict"] == "Not ready"   # most stages missing
    p = audit / "12-evidence-check.md"
    p.write_text(p.read_text(encoding="utf-8") + "\n## Manual verification\n\n- claim 1 re-checked\n", encoding="utf-8")
    run_check(audit)
    assert "claim 1 re-checked" in p.read_text(encoding="utf-8")
