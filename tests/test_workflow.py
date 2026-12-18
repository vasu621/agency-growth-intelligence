import json
from pathlib import Path

from agency_growth.paths import brand_slug_from_url, domain_of
from agency_growth.workflow.audit_dir import init_audit
from agency_growth.workflow.stages import next_stage
from agency_growth.workflow.validate import validate_audit


def test_slug():
    assert brand_slug_from_url("https://www.giva.co") == "giva"
    assert brand_slug_from_url("salty.co.in/collections") == "salty"
    assert brand_slug_from_url("https://shop.the-souled-store.com") == "the-souled-store"
    assert domain_of("https://www.Example.in/x") == "example.in"


def test_init_and_resume(tmp_path):
    root = tmp_path / "out"
    a = init_audit("giva.co", context="sales", root=root)
    assert not a["resumed"] and a["next_stage"] == "S1"
    assert Path(a["audit_dir"], "audit.json").is_file()
    b = init_audit("https://giva.co", context="budget 3L", root=root)
    assert b["resumed"] and b["audit_dir"] == a["audit_dir"]
    assert "budget 3L" in b["meta"]["context"]
    c = init_audit("https://giva.co", root=root, new=True)
    assert c["audit_dir"] != a["audit_dir"]


def test_next_stage_moves(audit):
    assert next_stage(audit) == "S1"
    (audit / "01-brand-profile.md").write_text("x")
    assert next_stage(audit) == "S1b"
    (audit / "01b-where-you-stand.md").write_text("x")
    (audit / "02-market-research.md").write_text("x")
    assert next_stage(audit) == "S3"


def test_validate_ok_and_errors(audit):
    assert validate_audit(audit)["ok"]
    bad = audit / "research" / "alpha" / "levers-paid.json"
    d = json.loads(bad.read_text())
    d["levers"]["L08"] = {"use": "heavy", "evidence": []}
    del d["levers"]["L09"]
    bad.write_text(json.dumps(d))
    r = validate_audit(audit)
    assert not r["ok"]
    msg = " ".join(sum(r["errors"].values(), []))
    assert "L09" in msg or "heavy/some" in msg


def test_competitor_rules(audit):
    p = audit / "competitors.json"
    d = json.loads(p.read_text())
    d["competitors"] = d["competitors"][:3]
    p.write_text(json.dumps(d))
    assert not validate_audit(audit)["ok"]
