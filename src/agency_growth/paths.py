"""Where things live: plugin root, config, outputs."""
from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import urlparse

PACKAGE_DIR = Path(__file__).resolve().parent


def plugin_root() -> Path | None:
    """Repo / plugin root, if known (launcher sets AGENCY_GROWTH_ROOT; editable installs find it)."""
    env = os.environ.get("AGENCY_GROWTH_ROOT") or os.environ.get("CLAUDE_PLUGIN_ROOT")
    if env and (Path(env) / "config").is_dir():
        return Path(env)
    cand = PACKAGE_DIR.parent.parent  # src/agency_growth -> repo root (editable install / tests)
    if (cand / "config").is_dir() and (cand / ".claude-plugin").is_dir():
        return cand
    return None


def config_dir() -> Path:
    root = plugin_root()
    if root:
        return root / "config"
    packaged = PACKAGE_DIR / "_config"
    if packaged.is_dir():
        return packaged
    raise FileNotFoundError("config/ not found (set AGENCY_GROWTH_ROOT to the plugin folder)")


def outputs_root() -> Path:
    """Audits are saved in ./outputs of the folder where Claude Code was started."""
    return Path(os.environ.get("AGENCY_GROWTH_OUTPUTS", Path.cwd() / "outputs"))


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", s) or "brand"


def normalize_url(url: str) -> str:
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    return url


def brand_slug_from_url(url: str) -> str:
    host = urlparse(normalize_url(url)).hostname or url
    host = re.sub(r"^(www\d?|shop|store|m)\.", "", host.lower())
    parts = host.split(".")
    # drop public suffixes like .com / .co.in / .in
    suffixes = {"com", "in", "co", "net", "org", "io", "shop", "store", "online", "us", "uk", "ai", "app"}
    while len(parts) > 1 and parts[-1] in suffixes:
        parts.pop()
    return slugify(parts[-1] if parts else host)


def domain_of(url: str) -> str:
    host = urlparse(normalize_url(url)).hostname or ""
    return re.sub(r"^www\.", "", host.lower())
