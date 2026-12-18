"""Stage list and status of an audit folder."""
from __future__ import annotations

from pathlib import Path

from agency_growth.config import research_config
from agency_growth.models.audit import StageStatus


def stage_status(audit_dir: Path) -> list[StageStatus]:
    out = []
    for st in research_config().stages:
        missing = [f for f in st.files if not (audit_dir / f).is_file() or (audit_dir / f).stat().st_size == 0]
        if st.id == "S2b":
            comp = audit_dir / "competitors.json"
            done = comp.is_file() and any((audit_dir / "research").glob("*/website.json"))
        else:
            done = not missing
        out.append(StageStatus(id=st.id, name=st.name, owner=st.owner, done=done, missing=missing,
                               optional=st.optional))
    return out


def next_stage(audit_dir: Path) -> str | None:
    for s in stage_status(audit_dir):
        if not s.done and not s.optional:
            return s.id
    return None
