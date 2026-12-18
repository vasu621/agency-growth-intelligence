#!/usr/bin/env python3
"""Launcher for the agency-growth Python tools (standard library only).

Usage:  python run_audit.py [--data-dir DIR] [--dev] <agency-growth command> [args...]

1. Plugin root = three folders up from this file (skills/brand-growth-audit/scripts/).
2. Private environment in <data-dir>/venv (data dir = --data-dir, else $CLAUDE_PLUGIN_DATA, else ~/.agency-growth).
3. First run (or new plugin version): create the venv and install the package (uv if available, else pip).
4. Run `python -m agency_growth <args>` inside it, pass through output and exit code.
Exit 4 = environment could not be prepared.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def plugin_version() -> str:
    try:
        return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, KeyError, ValueError):
        return "unknown"


def source_hash() -> str:
    """Fingerprint of the package code + config, so local edits trigger a reinstall too."""
    h = hashlib.sha256()
    files = [ROOT / "pyproject.toml", *sorted((ROOT / "src").rglob("*.py")), *sorted((ROOT / "config").glob("*.yaml")),
             *sorted((ROOT / "src").rglob("*.j2"))]
    for f in files:
        try:
            h.update(f.relative_to(ROOT).as_posix().encode())
            h.update(f.read_bytes())
        except OSError:
            continue
    return h.hexdigest()[:16]


def venv_python(venv: Path) -> Path:
    return venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def fail(msg: str) -> None:
    sys.stderr.write(f"[agency-growth] {msg}\n")
    sys.stdout.write(json.dumps({"ok": False, "error": msg}) + "\n")
    sys.exit(4)


def run(cmd: list[str], quiet: bool = True) -> int:
    kw = {"stdout": subprocess.DEVNULL, "stderr": subprocess.PIPE} if quiet else {}
    p = subprocess.run(cmd, **kw)
    if p.returncode and quiet and p.stderr:
        sys.stderr.write(p.stderr.decode("utf-8", "replace")[-3000:])
    return p.returncode


def ensure_env(data: Path, dev: bool) -> Path:
    venv = data / "venv"
    py = venv_python(venv)
    marker = data / "installed.json"
    want = {"version": plugin_version(), "root": str(ROOT), "dev": dev, "source": "" if dev else source_hash()}
    if py.is_file() and marker.is_file():
        try:
            if json.loads(marker.read_text(encoding="utf-8")) == want:
                return py
        except ValueError:
            pass
    if sys.version_info < (3, 10):
        fail(f"Python 3.10+ is required (found {sys.version.split()[0]}). Install it from https://www.python.org")
    data.mkdir(parents=True, exist_ok=True)
    sys.stderr.write("[agency-growth] preparing the Python environment (first run or new version, ~1-2 min)...\n")
    target = f"{ROOT}[dev]" if dev else str(ROOT)
    uv = shutil.which("uv")
    if uv:
        if not py.is_file() and run([uv, "venv", "--python", sys.executable, str(venv)]):
            fail("uv could not create the virtual environment")
        args = [uv, "pip", "install", "--python", str(py)] + (["-e", target] if dev else [target])
        if run(args):
            fail("uv pip install failed (see messages above)")
    else:
        if not py.is_file() and run([sys.executable, "-m", "venv", str(venv)]):
            fail("python -m venv failed. On Debian/Ubuntu install python3-venv.")
        run([str(py), "-m", "pip", "install", "--quiet", "--upgrade", "pip"])
        args = [str(py), "-m", "pip", "install", "--quiet"] + (["-e", target] if dev else [target])
        if run(args):
            fail("pip install failed (see messages above). Check your internet connection.")
    marker.write_text(json.dumps(want), encoding="utf-8")
    sys.stderr.write("[agency-growth] environment ready.\n")
    return py


def main(argv: list[str]) -> int:
    data_dir, dev = None, os.environ.get("AGENCY_GROWTH_DEV") == "1"
    while argv and argv[0] in ("--data-dir", "--dev"):
        if argv[0] == "--dev":
            dev, argv = True, argv[1:]
        else:
            if len(argv) < 2:
                fail("--data-dir needs a value")
            data_dir, argv = argv[1], argv[2:]
    data = Path(data_dir or os.environ.get("CLAUDE_PLUGIN_DATA") or Path.home() / ".agency-growth").expanduser()
    py = ensure_env(data, dev)
    env = dict(os.environ, AGENCY_GROWTH_ROOT=str(ROOT), AGENCY_GROWTH_DATA=str(data), PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.call([str(py), "-m", "agency_growth", *argv], env=env)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
