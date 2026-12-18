"""Merge research/<slug>/levers-*.json into a competitor x lever matrix."""
from __future__ import annotations

import json
from pathlib import Path

from agency_growth.config import scoring_config
from agency_growth.models.competitor import CompetitorList
from agency_growth.models.levers import DIMENSION_LEVERS, LeverFile

SYMBOL = {"heavy": "●", "some": "◐", "none": "○", "unknown": "?"}


def load_competitors(audit_dir: Path) -> CompetitorList:
    return CompetitorList(**json.loads((audit_dir / "competitors.json").read_text(encoding="utf-8")))


def load_lever_files(brand_dir: Path) -> tuple[dict[str, LeverFile], list[str]]:
    files, errors = {}, []
    for dim in DIMENSION_LEVERS:
        p = brand_dir / f"levers-{dim}.json"
        if not p.is_file():
            continue
        try:
            files[dim] = LeverFile(**json.loads(p.read_text(encoding="utf-8")))
        except Exception as e:  # noqa: BLE001 - reported to the user
            errors.append(f"{p}: {e}")
    return files, errors


def build_matrix(audit_dir: Path) -> dict:
    cfg = scoring_config()
    comps = load_competitors(audit_dir)
    brands = [(c.slug, c.name) for c in comps.competitors]
    levers = {
        lid: {"name": d.name, "owner": d.owner, "heavy": [], "some": [], "none": [], "unknown": [],
              "client_use": "unknown", "evidence": [], "client_evidence": []}
        for lid, d in cfg.levers.items()
    }
    cells: dict[str, dict[str, str]] = {}
    missing, errors = [], []
    for slug, _name in brands + [("_client", "Client")]:
        files, errs = load_lever_files(audit_dir / "research" / slug)
        errors += errs
        row = {}
        for dim, ids in DIMENSION_LEVERS.items():
            lf = files.get(dim)
            if lf is None:
                if slug != "_client":
                    missing.append({"brand": slug, "dimension": dim})
                for lid in ids:
                    row[lid] = "unknown"
                continue
            for lid in ids:
                use = lf.levers[lid]
                row[lid] = use.use
                if slug == "_client":
                    levers[lid]["client_use"] = use.use
                    levers[lid]["client_evidence"] += [e.model_dump() for e in use.evidence]
                    continue
                levers[lid][use.use].append(slug)
                for e in use.evidence:
                    levers[lid]["evidence"].append({"brand": slug, **e.model_dump()})
        cells[slug] = row
    n = len(brands)
    for lv in levers.values():
        researched = n - len(lv["unknown"])
        lv["heavy_share"] = round(len(lv["heavy"]) / researched, 3) if researched else 0.0
        lv["using_share"] = round((len(lv["heavy"]) + len(lv["some"])) / researched, 3) if researched else 0.0
    return {"brands": [{"slug": s, "name": nm} for s, nm in brands], "cells": cells, "levers": levers,
            "missing": missing, "errors": errors}


def matrix_markdown(m: dict) -> str:
    ids = list(m["levers"])
    lines = ["# Competitor comparison matrix", "",
             "● heavy · ◐ some · ○ none · ? unknown. Built by `agency-growth matrix` from the analysts' "
             "levers-*.json files; every ● and ◐ has a sourced observation in the evidence index below.", "",
             "## Lever legend", "", "| ID | Lever | Owner |", "|---|---|---|"]
    lines += [f"| {i} | {m['levers'][i]['name']} | {m['levers'][i]['owner']} |" for i in ids]
    lines += ["", "## Matrix", "", "| Brand | " + " | ".join(ids) + " |", "|---|" + "---|" * len(ids)]
    for b in m["brands"]:
        row = m["cells"].get(b["slug"], {})
        lines.append(f"| {b['name']} | " + " | ".join(SYMBOL[row.get(i, 'unknown')] for i in ids) + " |")
    client = m["cells"].get("_client", {})
    lines.append("| **Client today** | " + " | ".join(SYMBOL[client.get(i, 'unknown')] for i in ids) + " |")
    lines += ["", "## Adoption by lever", "",
              "| Lever | Heavy | Some | None | Unknown | Using share | Client today |",
              "|---|---|---|---|---|---|---|"]
    for i in ids:
        lv = m["levers"][i]
        lines.append(f"| {i} {lv['name']} | {len(lv['heavy'])} | {len(lv['some'])} | {len(lv['none'])} | "
                     f"{len(lv['unknown'])} | {lv['using_share']:.0%} | {SYMBOL[lv['client_use']]} |")
    lines += ["", "## Evidence index", ""]
    for i in ids:
        ev = m["levers"][i]["evidence"]
        if not ev:
            continue
        lines.append(f"### {i} {m['levers'][i]['name']}")
        lines += [f"- **{e['brand']}**: {e['observation']} ({e.get('tag', 'Verified')}: {e['source']})" for e in ev]
        lines.append("")
    if m["missing"]:
        lines += ["## Gaps", "", "Lever files not found (treated as unknown):", ""]
        lines += [f"- {x['brand']}: levers-{x['dimension']}.json" for x in m["missing"]]
    if m["errors"]:
        lines += ["", "## Invalid lever files", ""] + [f"- {e}" for e in m["errors"]]
    return "\n".join(lines) + "\n"


def write_matrix(audit_dir: Path) -> dict:
    m = build_matrix(audit_dir)
    (audit_dir / "08-competitor-matrix.json").write_text(json.dumps(m, indent=2, ensure_ascii=False),
                                                         encoding="utf-8")
    (audit_dir / "08-competitor-matrix.md").write_text(matrix_markdown(m), encoding="utf-8")
    return {"brands": len(m["brands"]), "missing": len(m["missing"]), "errors": m["errors"],
            "files": ["08-competitor-matrix.md", "08-competitor-matrix.json"]}
