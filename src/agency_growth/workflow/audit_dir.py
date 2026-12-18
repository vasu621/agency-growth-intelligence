"""Create or resume outputs/<brand-slug>/<audit-id>/."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from agency_growth import __version__
from agency_growth.config import research_config
from agency_growth.models.audit import AuditMeta
from agency_growth.paths import brand_slug_from_url, normalize_url, outputs_root
from agency_growth.workflow.stages import next_stage, stage_status


def find_open_audit(brand_dir: Path) -> Path | None:
    """Most recent audit of this brand that has no final report yet."""
    if not brand_dir.is_dir():
        return None
    for d in sorted((p for p in brand_dir.iterdir() if p.is_dir()), reverse=True):
        if (d / "audit.json").is_file() and next_stage(d) is not None:
            return d
    return None


def init_audit(url: str, context: str = "", new: bool = False, competitors: int | None = None,
               country: str | None = None, root: Path | None = None, quick: bool = False) -> dict:
    url = normalize_url(url)
    cfg = research_config()
    slug = brand_slug_from_url(url)
    brand_dir = (root or outputs_root()) / slug
    resumed = False
    audit_dir = None if new else find_open_audit(brand_dir)
    if audit_dir:
        resumed = True
        meta = json.loads((audit_dir / "audit.json").read_text(encoding="utf-8"))
        if context and context not in meta.get("context", ""):
            meta["context"] = (meta.get("context", "") + " | " + context).strip(" |")
            (audit_dir / "audit.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    else:
        now = datetime.now()
        audit_id = now.strftime("%Y-%m-%d-%H%M")
        audit_dir = brand_dir / audit_id
        n = 2
        while audit_dir.exists():
            audit_dir = brand_dir / f"{audit_id}-{n}"
            n += 1
        (audit_dir / "research" / "_client").mkdir(parents=True)
        mode = "quick" if quick else "full"
        count = competitors or cfg.competitors["quick_count" if quick else "default_count"]
        count = max(cfg.competitors["min_count"], min(cfg.competitors["max_count"], count))
        meta = AuditMeta(
            brand_url=url, brand_slug=slug, audit_id=audit_dir.name, context=context,
            created_at=now.replace(microsecond=0), plugin_version=__version__,
            country=(country or cfg.market["default_country"]).upper(), competitor_count=count,
            mode=mode, deep_dive_count=cfg.competitors["quick_deep_dive_count" if quick else "deep_dive_count"],
        ).model_dump(mode="json")
        (audit_dir / "audit.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return {
        "audit_dir": str(audit_dir.resolve()),
        "resumed": resumed,
        "meta": meta,
        "next_stage": next_stage(audit_dir),
        "stages": [s.model_dump() for s in stage_status(audit_dir)],
    }


def load_meta(audit_dir: Path) -> dict:
    return json.loads((audit_dir / "audit.json").read_text(encoding="utf-8"))
