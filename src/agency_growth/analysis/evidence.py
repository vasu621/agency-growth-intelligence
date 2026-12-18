"""Evidence check: tag counts, unsourced tags, untagged files, missing stages and report sections."""
from __future__ import annotations

import re
from pathlib import Path

from agency_growth.config import research_config
from agency_growth.workflow.stages import stage_status
from agency_growth.workflow.validate import validate_audit

TAGS = {
    "verified": re.compile(r"\(Verified(?::\s*([^)]*))?\)", re.I),
    "reported": re.compile(r"\(Reported(?::\s*([^)]*))?\)", re.I),
    "inferred": re.compile(r"\(Inferred[^)]*\)", re.I),
    "not_found": re.compile(r"\(Not found[^)]*\)", re.I),
}
URL = re.compile(r"https?://")
# generated from other files: excluded from totals so nothing is counted twice
DERIVED = {"08-competitor-matrix.md", "09-strategy-prioritization.md", "12-evidence-check.md",
           "03b-presence-map.md", "08b-channel-scorecard.md"}
MANUAL = "## Manual verification"


def scan_text(text: str) -> dict:
    c = {k: len(r.findall(text)) for k, r in TAGS.items()}
    unsourced = sum(1 for k in ("verified", "reported") for m in TAGS[k].finditer(text)
                    if not (m.group(1) and URL.search(m.group(1))))
    c["unsourced"] = unsourced
    return c


def collect(audit_dir: Path) -> tuple[dict, list[dict]]:
    total = {k: 0 for k in (*TAGS, "unsourced")}
    files = []
    for p in sorted(audit_dir.rglob("*.md")):
        rel = str(p.relative_to(audit_dir)).replace("\\", "/")
        if p.name in DERIVED or p.name.startswith("FINAL") or p.name in ("social-growth.md", "meta-insights.md"):
            continue
        c = scan_text(p.read_text(encoding="utf-8"))
        files.append({"file": rel, **c})
        for k in total:
            total[k] += c[k]
    return total, files


def final_sections_missing(audit_dir: Path) -> list[str] | None:
    final = audit_dir / "FINAL-brand-growth-audit.md"
    if not final.is_file():
        return None
    heads = [h.strip().lower() for h in re.findall(r"^#{1,3}\s+(?:\d+[.)]\s*)?(.+)$",
                                                     final.read_text(encoding="utf-8"), re.M)]
    return [s for s in research_config().final_report_sections
            if not any(s.lower() in h for h in heads)]


def verdict(total: dict, missing_stages: list[str], json_errors: dict, untagged: list[str],
            sections_missing: list[str] | None) -> tuple[str, list[str]]:
    reasons = []
    tagged = total["verified"] + total["reported"] + total["inferred"]
    if missing_stages:
        reasons.append("missing stage files: " + ", ".join(missing_stages))
    if json_errors:
        reasons.append(f"{len(json_errors)} JSON file(s) fail validation")
    if sections_missing:
        reasons.append("final report sections missing: " + ", ".join(sections_missing))
    if reasons:
        return "Not ready", reasons
    if tagged == 0:
        return "Not ready", ["no evidence tags found"]
    if total["unsourced"]:
        reasons.append(f"{total['unsourced']} Verified/Reported tag(s) without a URL")
    share = (total["verified"] + total["reported"]) / tagged
    if share < 0.5:
        reasons.append(f"only {share:.0%} of tagged statements are Verified/Reported")
    if untagged:
        reasons.append(f"{len(untagged)} analysis file(s) without any evidence tag")
    return ("Ready with caveats" if reasons else "Ready"), reasons


def run_check(audit_dir: Path) -> dict:
    total, files = collect(audit_dir)
    untagged = [f["file"] for f in files
                if sum(f[k] for k in ("verified", "reported", "inferred", "not_found")) == 0]
    stages = stage_status(audit_dir)
    missing = [f for s in stages if s.id not in ("S8", "S9") and not s.optional for f in s.missing]
    val = validate_audit(audit_dir)
    sections = final_sections_missing(audit_dir)
    v, reasons = verdict(total, missing, val["errors"], untagged, sections)

    out = audit_dir / "12-evidence-check.md"
    manual = ""
    if out.is_file():
        old = out.read_text(encoding="utf-8")
        if MANUAL in old:
            manual = old[old.index(MANUAL):]
    tagged = total["verified"] + total["reported"] + total["inferred"]
    L = ["# Evidence check", "", f"**Verdict: {v}**", ""]
    L += [f"- {r}" for r in reasons] or ["- No problems found."]
    L += ["", "## Totals (analysis files; derived files excluded)", "",
          "| Verified | Reported | Inferred | Not found | Unsourced | Verified+Reported share |",
          "|---|---|---|---|---|---|",
          f"| {total['verified']} | {total['reported']} | {total['inferred']} | {total['not_found']} | "
          f"{total['unsourced']} | {((total['verified'] + total['reported']) / tagged if tagged else 0):.0%} |",
          "", "## By file", "", "| File | Verified | Reported | Inferred | Not found | Unsourced |",
          "|---|---|---|---|---|---|"]
    L += [f"| {f['file']} | {f['verified']} | {f['reported']} | {f['inferred']} | {f['not_found']} | "
          f"{f['unsourced']} |" for f in files]
    L += ["", "## Stages", "", "| Stage | Done | Missing |", "|---|---|---|"]
    L += [f"| {s.id} {s.name} | {'yes' if s.done else 'no'} | {', '.join(s.missing)} |" for s in stages]
    if val["errors"]:
        L += ["", "## JSON validation errors", ""]
        for f, errs in val["errors"].items():
            L += [f"- **{f}**"] + [f"  - {e}" for e in errs]
    if sections is not None:
        L += ["", "## Final report sections", "",
              "All required sections present." if not sections else "Missing: " + ", ".join(sections)]
    text = "\n".join(L) + "\n"
    if manual:
        text += "\n" + manual
    out.write_text(text, encoding="utf-8")
    return {"verdict": v, "reasons": reasons, "totals": total, "json_errors": len(val["errors"]),
            "file": "12-evidence-check.md"}
