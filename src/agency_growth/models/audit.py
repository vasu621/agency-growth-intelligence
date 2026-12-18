from __future__ import annotations

from datetime import datetime

from agency_growth.models.common import Model


class AuditMeta(Model):
    brand_url: str
    brand_slug: str
    audit_id: str
    context: str = ""
    created_at: datetime
    plugin_version: str
    country: str = "IN"
    competitor_count: int = 8
    mode: str = "full"            # full | quick
    deep_dive_count: int = 3


class StageStatus(Model):
    id: str
    name: str
    owner: str
    done: bool
    missing: list[str] = []
    optional: bool = False
