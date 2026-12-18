import json

from conftest import full_scores
from openpyxl import load_workbook
from typer.testing import CliRunner

from agency_growth.cli import app
from agency_growth.config import research_config

runner = CliRunner()


def _final(audit):
    secs = research_config().final_report_sections
    body = "# Brand Growth Audit: Client\n\n" + "\n\n".join(
        f"## {i}. {s}\n\nText (Verified: https://example.com/{i}) and **HIGH** lever (Inferred)."
        for i, s in enumerate(secs, 1))
    body += ("\n\n| Handle | Tier | Followers |\n|---|---|---|\n| @riya.styles | micro | 45k |\n")
    (audit / "FINAL-brand-growth-audit.md").write_text(body, encoding="utf-8")
    (audit / "06-influencer-opportunities.md").write_text(
        "# Influencers\n\n| Handle | Tier | Followers | Why |\n|---|---|---|---|\n"
        "| @riya.styles | micro | 45k | styling reels (Verified: https://instagram.com/riya.styles) |\n",
        encoding="utf-8")


def test_cli_end_to_end(audit):
    d = str(audit)
    assert runner.invoke(app, ["matrix", d]).exit_code == 0
    (audit / "09-strategy-scores.json").write_text(json.dumps(full_scores()))
    r = runner.invoke(app, ["score", d])
    assert r.exit_code == 0, r.output
    assert json.loads(r.output)["high"]
    _final(audit)
    r = runner.invoke(app, ["render", d])
    assert r.exit_code == 0, r.output
    out = json.loads(r.output)
    html = (audit / "FINAL-brand-growth-audit.html").read_text(encoding="utf-8")
    assert 'class="tag v"' in html and 'class="p-HIGH"' in html and "<nav>" in html
    wb = load_workbook(audit / "FINAL-brand-growth-audit.xlsx")
    assert {"Summary", "Scores", "Budget", "Matrix", "Creators", "Evidence"} <= set(wb.sheetnames)
    ws = wb["Scores"]
    assert ws["H6"].value.startswith("=ROUND(SUMPRODUCT(")
    assert wb["Budget"]["D5"].value == 100000
    assert wb["Creators"]["A5"].value == "@riya.styles"
    assert out["verdict"] in ("Not ready", "Ready with caveats", "Ready")


def test_cli_status_and_bad_dir(audit, tmp_path):
    r = runner.invoke(app, ["status", str(audit)])
    assert r.exit_code == 0 and json.loads(r.output)["next_stage"] == "S1"
    r = runner.invoke(app, ["status", str(tmp_path)])
    assert r.exit_code == 1


def test_versions_match():
    import pathlib
    import re

    from agency_growth import __version__
    root = pathlib.Path(__file__).parents[1]
    plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text())
    # tomllib needs Python 3.11+; the plugin supports 3.10, so read the version line directly
    py = re.search(r'^version = "([^"]+)"', (root / "pyproject.toml").read_text(), re.M).group(1)
    assert plugin["version"] == py == __version__
