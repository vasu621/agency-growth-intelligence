"""`agency-growth` CLI. JSON on stdout, logs on stderr.

Exit codes: 0 ok · 1 invalid input/data · 2 network/blocked · 3 optional tool unavailable.
"""
from __future__ import annotations

import json
import os
import platform
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional

import typer

from agency_growth import __version__

app = typer.Typer(add_completion=False, no_args_is_help=True, help="Python tools for /brand-growth-audit.")
ads_app = typer.Typer(no_args_is_help=True, help="Meta Ad Library / Google Ads Transparency.")
app.add_typer(ads_app, name="ads")


for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass


def emit(data, code: int = 0):
    sys.stdout.write(json.dumps(data, indent=2, ensure_ascii=False, default=str) + "\n")
    sys.stdout.flush()
    raise typer.Exit(code)


def log(msg: str):
    sys.stderr.write(msg + "\n")


def _dir(path: str) -> Path:
    p = Path(path).expanduser().resolve()
    if not (p / "audit.json").is_file():
        emit({"ok": False, "error": f"not an audit folder (no audit.json): {p}"}, 1)
    return p


def _write(model, out: str) -> Path:
    p = Path(out).expanduser()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(model.model_dump(mode="json"), indent=2, ensure_ascii=False), encoding="utf-8")
    return p


@app.command()
def version():
    """Print the package version."""
    emit({"version": __version__})


@app.command()
def doctor():
    """Check Python, package, config, outputs folder and optional tools."""
    from agency_growth.config import research_config, scoring_config
    from agency_growth.integrations import browser
    from agency_growth.paths import config_dir, outputs_root, plugin_root

    checks = {"python": platform.python_version(), "package_version": __version__,
              "plugin_root": str(plugin_root()) if plugin_root() else None}
    ok = sys.version_info >= (3, 10)
    try:
        research_config(), scoring_config()
        checks["config"] = str(config_dir())
    except Exception as e:  # noqa: BLE001
        checks["config"] = f"ERROR: {e}"
        ok = False
    out = outputs_root()
    try:
        out.mkdir(parents=True, exist_ok=True)
        probe = out / ".write-test"
        probe.write_text("ok")
        probe.unlink()
        checks["outputs"] = str(out.resolve())
    except OSError as e:
        checks["outputs"] = f"ERROR: {e}"
        ok = False
    try:
        import yt_dlp  # noqa: F401
        checks["yt_dlp"] = "ok"
    except ImportError:
        checks["yt_dlp"] = "missing"
    checks["browser"] = "playwright installed" if browser.available() else \
        "not installed: run `setup --browser` (needed for look & feel screenshots and mobile speed; ads also use it)"
    has_fb = browser.session_file("facebook").is_file()
    checks["facebook_session"] = ("saved (facebook command reads recent posts)" if has_fb
                                  else "none (optional: setup --facebook-login to read Facebook posts)")
    emit({"ok": ok, **checks}, 0 if ok else 1)


@app.command()
def setup(browser_: bool = typer.Option(False, "--browser", help="Install Playwright + Chromium (~150 MB)."),
          facebook_login: bool = typer.Option(False, "--facebook-login",
                                              help="Open a browser window, log in to Facebook by hand, save the session."),
          logout: bool = typer.Option(False, "--facebook-logout", help="Delete the saved Facebook session.")):
    """One-time optional installs and the optional Facebook login session."""
    from agency_growth.integrations import browser

    if logout:
        f = browser.session_file("facebook")
        f.unlink(missing_ok=True)
        emit({"ok": True, "removed": str(f)})
    if facebook_login:
        sys.stderr.write("A browser window is opening: log in to Facebook there (5 minutes). "
                         "Only the session is saved, in the private data folder, never in the plugin." + chr(10))
        try:
            f = browser.login_session("facebook", "https://www.facebook.com/login", cookie="c_user")
        except browser.Unavailable as e:
            emit({"ok": False, "error": str(e)}, 3)
        except TimeoutError as e:
            emit({"ok": False, "error": str(e)}, 2)
        emit({"ok": True, "session": str(f), "note": "facebook command now reads recent posts"})
    if not browser_:
        emit({"ok": True, "note": "nothing to do; use --browser or --facebook-login"})
    rc = browser.install_browser()
    emit({"ok": rc == 0, "installed": "playwright chromium" if rc == 0 else None}, 0 if rc == 0 else 4)


@app.command()
def init(url: str, context: str = typer.Option("", help="Business context: goal, budget, market..."),
         competitors: Optional[int] = typer.Option(None, help="Number of comparable brands (4-20)."),
         country: Optional[str] = typer.Option(None, help="ISO country code, default from config (IN)."),
         new: bool = typer.Option(False, "--new", help="Start a fresh audit instead of resuming."),
         quick: bool = typer.Option(False, "--quick", help="Quick audit: fewer brands and deep dives (~25-35 min).")):
    """Create or resume outputs/<brand-slug>/<audit-id>/."""
    from agency_growth.workflow.audit_dir import init_audit

    emit({"ok": True, **init_audit(url, context=context, new=new, competitors=competitors, country=country, quick=quick)})


@app.command()
def status(audit_dir: str):
    """Stage status of an audit."""
    from agency_growth.workflow.stages import next_stage, stage_status

    d = _dir(audit_dir)
    emit({"audit_dir": str(d), "next_stage": next_stage(d), "stages": [s.model_dump() for s in stage_status(d)]})


@app.command()
def crawl(url: str, out: str = typer.Option(..., help="Output website.json path.")):
    """Crawl a website (home + a few pages) -> website.json."""
    from agency_growth.research.website import crawl as do_crawl

    snap = do_crawl(url)
    p = _write(snap, out)
    emit({"ok": not snap.blocked, "file": str(p), "blocked": snap.blocked, "error": snap.error,
          "platform": snap.stack.platform, "products": snap.price_stats.count,
          "price_median": snap.price_stats.median, "socials": snap.socials.model_dump(exclude_none=True)},
         2 if snap.blocked else 0)


@app.command("crawl-competitors")
def crawl_competitors(audit_dir: str, force: bool = typer.Option(False, help="Re-crawl existing files.")):
    """Crawl every competitor in competitors.json (4 sites at a time, polite per domain)."""
    from agency_growth.analysis.matrix import load_competitors
    from agency_growth.config import research_config
    from agency_growth.research.website import crawl as do_crawl

    d = _dir(audit_dir)
    comps = load_competitors(d).competitors
    todo = [c for c in comps if force or not (d / "research" / c.slug / "website.json").is_file()]

    def one(c):
        log(f"crawling {c.slug} {c.url}")
        try:
            snap = do_crawl(c.url)
        except Exception as e:  # noqa: BLE001 - keep going for other brands
            return c.slug, False, str(e)[:200]
        _write(snap, str(d / "research" / c.slug / "website.json"))
        return c.slug, not snap.blocked, snap.error

    workers = int(research_config().crawl["max_concurrent_sites"])
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one, todo))
    emit({"ok": True, "crawled": [r[0] for r in results if r[1]],
          "blocked_or_failed": {r[0]: r[2] for r in results if not r[1]},
          "skipped_existing": [c.slug for c in comps if c not in todo]})


@app.command("brand-identity")
def brand_identity(url: str, out: str = typer.Option(..., help="Output brand-identity.json path."),
                   brand: str = typer.Option(..., help="Brand slug.")):
    """Look & feel of a website: screenshots, fonts, colours, logo, headlines, popups, mobile speed (slow 4G)."""
    from agency_growth.research.brand_identity import fetch_brand_identity

    p = Path(out).expanduser()
    bi = fetch_brand_identity(url, brand, p.parent)
    _write(bi, out)
    code = 0 if bi.available else (3 if "Chromium" in (bi.error or "") else 2)
    emit({"ok": bi.available, "file": str(p), "error": bi.error, "heading_font": bi.heading_font,
          "body_font": bi.body_font, "palette": [c.hex for c in bi.palette[:5]], "popups_on_load": bi.popups_on_load,
          "mobile_lcp_seconds": bi.mobile_lcp_seconds, "page_weight_kb": bi.page_weight_kb,
          "screenshots": bi.screenshots, "notes": bi.notes}, code)


@app.command()
def seo(url: str, out: str = typer.Option(..., help="Output seo.json path."), brand: str = typer.Option(...),
        pages: int = typer.Option(5, help="Pages to audit (home + key pages)."),
        pagespeed: bool = typer.Option(True, help="Ask Google PageSpeed (mobile); skipped quietly if rate-limited.")):
    """On-page SEO: robots/sitemaps, blog freshness, titles/H1/schema/alt on key pages, PageSpeed -> seo.json."""
    from agency_growth.research.seo import audit_seo

    rep = audit_seo(url, brand, max_pages=pages, with_pagespeed=pagespeed)
    p = _write(rep, out)
    emit({"ok": rep.available, "file": str(p), "error": rep.error, "onpage_score": rep.onpage_score,
          "sitemap_by_type": rep.sitemap_by_type, "blog_posts": rep.blog_posts, "blog_latest": rep.blog_latest,
          "pagespeed_mobile": rep.pagespeed_mobile, "issues": rep.issues[:8], "notes": rep.notes},
         0 if rep.available else 2)


@app.command("scan-competitors")
def scan_competitors(audit_dir: str, force: bool = typer.Option(False, help="Redo existing files."),
                     client: bool = typer.Option(True, help="Also scan the client (research/_client)."),
                     identity: bool = typer.Option(True, help="Run brand-identity (needs Chromium)."),
                     pagespeed: bool = typer.Option(False, help="Ask Google PageSpeed per site (often rate-limited).")):
    """For every brand: crawl (if missing) + SEO + brand identity. Sites in parallel, the browser one at a time."""
    import threading

    from agency_growth.analysis.matrix import load_competitors
    from agency_growth.config import research_config
    from agency_growth.research.brand_identity import fetch_brand_identity
    from agency_growth.research.seo import audit_seo
    from agency_growth.research.website import crawl as do_crawl

    d = _dir(audit_dir)
    meta = json.loads((d / "audit.json").read_text(encoding="utf-8"))
    brands = [(c.slug, c.url) for c in load_competitors(d).competitors]
    if client:
        brands.insert(0, ("_client", meta.get("brand_url")))
    browser_slots = threading.Semaphore(int(research_config().crawl.get("max_concurrent_browsers", 3)))

    def ok_file(f: Path) -> bool:  # done unless missing or saved as a failure (then a rerun retries it)
        try:
            return f.is_file() and json.loads(f.read_text(encoding="utf-8")).get("available", True) is not False
        except json.JSONDecodeError:
            return False

    def one(item):
        slug, url = item
        out, done, errs = d / "research" / slug, [], {}
        out.mkdir(parents=True, exist_ok=True)
        if not url:
            return slug, done, {"all": "no URL"}
        try:
            if force or not (out / "website.json").is_file():
                log(f"crawl {slug}")
                _write(do_crawl(url), str(out / "website.json"))
                done.append("website")
            if force or not ok_file(out / "seo.json"):
                log(f"seo {slug}")
                rep = audit_seo(url, slug, with_pagespeed=pagespeed)
                _write(rep, str(out / "seo.json"))
                if rep.available:
                    done.append("seo")
                else:
                    errs["seo"] = rep.error
            if identity and (force or not ok_file(out / "brand-identity.json")):
                with browser_slots:
                    log(f"brand-identity {slug}")
                    bi = fetch_brand_identity(url, slug, out)
                _write(bi, str(out / "brand-identity.json"))
                if bi.available:
                    done.append("brand-identity")
                else:
                    errs["brand-identity"] = bi.error
        except Exception as e:  # noqa: BLE001 - keep going for other brands
            errs["error"] = str(e)[:200]
        return slug, done, errs

    workers = int(research_config().crawl["max_concurrent_sites"])
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one, brands))
    emit({"ok": True, "done": {s: x for s, x, _ in results if x}, "failed": {s: e for s, _, e in results if e}})


@app.command("check-sites")
def check_sites_cmd(audit_dir: str):
    """Right after S2: does every competitor URL open and show that brand (not a parked or wrong domain)?"""
    from agency_growth.analysis.matrix import load_competitors
    from agency_growth.research.site_check import check_sites

    d = _dir(audit_dir)
    res = check_sites([(c.slug, c.name, c.url) for c in load_competitors(d).competitors])
    (d / "research").mkdir(exist_ok=True)
    (d / "research" / "site-check.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    emit({"ok": res["ok"], "to_fix": {s: res["sites"][s]["problem"] for s in res["to_fix"]},
          "notes": {s: r["problem"] for s, r in res["sites"].items() if r["ok"] and r["problem"]}})


@app.command("draft-report")
def draft_report(audit_dir: str, force: bool = typer.Option(False, help="Overwrite an existing FINAL md.")):
    """S9: write FINAL-brand-growth-audit.md with all headings and data tables; only <!-- WRITE: --> parts are left."""
    from agency_growth.reporting.draft import run_draft

    emit({"ok": True, **run_draft(_dir(audit_dir), force=force)})


@app.command()
def presence(target: str):
    """Presence map from collected files + presence-extra.json (a research/<slug>/ or a whole audit -> 03b)."""
    from agency_growth.analysis.presence import run_presence

    t = Path(target).expanduser().resolve()
    if not t.is_dir():
        emit({"ok": False, "error": f"folder not found: {t}"}, 1)
    emit({"ok": True, **run_presence(t)})


@app.command("where-you-stand")
def where_you_stand(audit_dir: str):
    """Client facts on one page (channels, look & feel, speed, SEO, social, ads) -> 01b-where-you-stand.md."""
    from agency_growth.analysis.snapshot import run_where_you_stand

    d = _dir(audit_dir)
    if not (d / "research" / "_client").is_dir():
        emit({"ok": False, "error": "research/_client/ missing: run S1 (brand-researcher) first"}, 1)
    emit({"ok": True, **run_where_you_stand(d)})


@app.command()
def scorecard(audit_dir: str):
    """Channel scorecard 0-10 for every brand, best per channel, client gaps -> 08b-channel-scorecard.md/.json."""
    from agency_growth.analysis.scorecard import run_scorecard

    emit({"ok": True, **run_scorecard(_dir(audit_dir))})


@ads_app.command("meta")
def ads_meta(query: str, out: str = typer.Option(...), country: str = typer.Option("IN"),
             brand: Optional[str] = typer.Option(None, help="Brand name to record (default: query)."),
             page_url: Optional[str] = typer.Option(None, help="Brand's Facebook page URL (picks the right advertiser)."),
             page_id: Optional[str] = typer.Option(None, help="Meta page ID, if known (skips the search)."),
             max_ads: int = typer.Option(80, help="Max ads to read from the brand-only view.")):
    """Meta Ad Library (brand-only view): ads, platforms (FB/IG), formats, creator ads -> ads-meta.json + summary."""
    from agency_growth.analysis.ads import analyze_file
    from agency_growth.research.ad_library import fetch_meta_ads

    res = fetch_meta_ads(query, brand=brand, country=country, page_url=page_url, page_id=page_id, max_ads=max_ads)
    p = _write(res, out)
    if not res.available:
        emit({"ok": False, "file": str(p), "error": res.error, "url": res.url,
              "fallback": "read the URL with Claude in Chrome / Firecrawl and write the same JSON shape"}, 3)
    zero = not res.ads and res.total_active == 0 and (res.error or "").startswith("no active ads found")
    summary = analyze_file(p) if res.ads or zero else None
    emit({"ok": bool(res.ads) or zero, "file": str(p), "page_name": res.page_name, "page_id": res.page_id,
          "facebook_page_likes": res.page_like_count, "instagram_handle": res.instagram_handle,
          "ads_read": len(res.ads), "total_active": res.total_active, "url": res.url, "error": res.error,
          "long_runners": summary["long_runners"] if summary else 0,
          "placement_mix": summary["placement_mix"] if summary else {},
          "creator_partnership_ads": summary["creator_partnership_ads"] if summary else 0},
         0 if res.ads or zero else 2)


@ads_app.command("google")
def ads_google(domain: str, out: str = typer.Option(...), region: str = typer.Option("IN")):
    """Read Google Ads Transparency for a domain -> ads-google.json."""
    from agency_growth.paths import domain_of
    from agency_growth.research.google_ads import fetch_google_ads

    res = fetch_google_ads(domain_of(domain), region=region)
    p = _write(res, out)
    if not res.available:
        emit({"ok": False, "file": str(p), "error": res.error, "url": res.url,
              "fallback": "read the URL with Claude in Chrome / Firecrawl and write the same JSON shape"}, 3)
    emit({"ok": True, "file": str(p), "total_ads": res.total_active, "formats": res.formats_seen, "url": res.url})


@ads_app.command("analyze")
def ads_analyze(file: str):
    """Summarise an ads-*.json (from Python or written by an agent) -> <name>.summary.json."""
    from pydantic import ValidationError

    from agency_growth.analysis.ads import analyze_file

    p = Path(file)
    if not p.is_file():
        emit({"ok": False, "error": f"file not found: {p}"}, 1)
    try:
        emit({"ok": True, **analyze_file(p)})
    except ValidationError as e:
        emit({"ok": False, "error": str(e)}, 1)


@app.command()
def facebook(page_url: str, out: str = typer.Option(...), brand: Optional[str] = typer.Option(None),
             posts: int = typer.Option(12, help="Recent posts to read (needs `setup --facebook-login`; 0 = header only).")):
    """Facebook page -> facebook.json: followers/likes, plus recent posts when a login session is saved."""
    from agency_growth.research.facebook import fetch_facebook_page

    fb = fetch_facebook_page(page_url, brand, posts=posts)
    p = _write(fb, out)
    code = 0 if fb.available else (3 if "playwright" in (fb.error or "") or "Chromium" in (fb.error or "") else 2)
    emit({"ok": fb.available, "file": str(p), "page_name": fb.page_name, "followers": fb.followers,
          "likes": fb.likes, "posts_read": len(fb.posts), "error": fb.error, "notes": fb.notes}, code)


@app.command("meta-insights")
def meta_insights(brand_dir: str):
    """Instagram + Facebook + Meta ads in one read -> meta-insights.json/.md (a research/<slug>/ or a whole audit)."""
    from pydantic import ValidationError

    from agency_growth.analysis.meta_insights import run_meta_insights

    d = Path(brand_dir)
    if not d.is_dir():
        emit({"ok": False, "error": f"folder not found: {d}"}, 1)
    if (d / "audit.json").is_file():  # whole audit: every research/<slug>/ that has Meta or Instagram data
        done, errors = [], {}
        for b in sorted(x for x in (d / "research").iterdir() if x.is_dir()):
            if not any((b / f).is_file() for f in ("instagram.json", "facebook.json", "ads-meta.json")):
                continue
            try:
                run_meta_insights(b)
                done.append(b.name)
            except ValidationError as e:
                errors[b.name] = str(e)[:300]
        emit({"ok": not errors, "brands": done, "errors": errors}, 0 if not errors else 1)
    try:
        emit({"ok": True, **run_meta_insights(d)})
    except ValidationError as e:
        emit({"ok": False, "error": str(e)}, 1)


@app.command()
def youtube(channel_url: str, out: str = typer.Option(...)):
    """YouTube channel stats (recent videos + shorts, median views) -> youtube.json."""
    from agency_growth.config import research_config
    from agency_growth.research.youtube import fetch_channel

    stats = fetch_channel(channel_url, int(research_config().youtube["videos_to_read"]))
    p = _write(stats, out)
    emit({"ok": stats.available, "file": str(p), "error": stats.error, "channel": stats.channel,
          "subscribers": stats.subscribers, "videos": len(stats.videos), "shorts_share": stats.shorts_share,
          "median_views": stats.median_views}, 0 if stats.available else 2)


@app.command("social-growth")
def social_growth(instagram_json: str, ads: Optional[str] = typer.Option(None, help="ads-meta.json of the brand.")):
    """Analyse collected Instagram posts + follower history -> social-growth.json/.md (breakouts, hikes)."""
    from pydantic import ValidationError

    from agency_growth.analysis.social_growth import run_social_growth

    p = Path(instagram_json)
    if not p.is_file():
        emit({"ok": False, "error": f"file not found: {p}"}, 1)
    ads_path = Path(ads) if ads else p.with_name("ads-meta.json")
    try:
        emit({"ok": True, **run_social_growth(p, ads_path if ads_path.is_file() else None)})
    except ValidationError as e:
        emit({"ok": False, "error": str(e)}, 1)


@app.command()
def validate(audit_dir: str):
    """Validate every JSON file of an audit against the data contracts."""
    from agency_growth.workflow.validate import validate_audit

    r = validate_audit(_dir(audit_dir))
    emit(r, 0 if r["ok"] else 1)


@app.command()
def matrix(audit_dir: str):
    """Build 08-competitor-matrix.md/.json from research/*/levers-*.json."""
    from agency_growth.analysis.matrix import write_matrix

    d = _dir(audit_dir)
    if not (d / "competitors.json").is_file():
        emit({"ok": False, "error": "competitors.json missing"}, 1)
    r = write_matrix(d)
    emit({"ok": not r["errors"], **r}, 0 if not r["errors"] else 1)


@app.command()
def score(audit_dir: str):
    """Score levers from 09-strategy-scores.json + matrix -> 09-strategy-prioritization.md + budget."""
    from pydantic import ValidationError

    from agency_growth.analysis.scoring import run_score

    d = _dir(audit_dir)
    try:
        emit({"ok": True, **run_score(d)})
    except (ValidationError, FileNotFoundError, json.JSONDecodeError) as e:
        emit({"ok": False, "error": str(e)}, 1)


@app.command()
def check(audit_dir: str):
    """Evidence check -> 12-evidence-check.md (keeps any '## Manual verification' section)."""
    from agency_growth.analysis.evidence import run_check

    emit({"ok": True, **run_check(_dir(audit_dir))})


@app.command()
def summary(audit_dir: str):
    """One page: broad-topic scores 0-10, top 15 actions, what worked for similar brands -> 00-at-a-glance.md/.json
    (also placed at the top of FINAL-brand-growth-audit.md if it exists)."""
    from agency_growth.analysis.summary import run_summary

    emit({"ok": True, **run_summary(_dir(audit_dir))})


@app.command()
def render(audit_dir: str):
    """FINAL-brand-growth-audit.md -> .html + .xlsx (runs the evidence check first)."""
    from agency_growth.analysis.evidence import run_check
    from agency_growth.reporting.excel import build_workbook
    from agency_growth.reporting.html import render_html

    d = _dir(audit_dir)
    final = d / "FINAL-brand-growth-audit.md"
    if not final.is_file():
        emit({"ok": False, "error": "FINAL-brand-growth-audit.md missing"}, 1)
    from agency_growth.analysis.summary import run_summary

    glance = run_summary(d)            # puts "At a glance" at the top of the final report
    chk = run_check(d)
    meta = json.loads((d / "audit.json").read_text(encoding="utf-8"))
    html = render_html(final.read_text(encoding="utf-8"), meta.get("brand_slug", ""), meta.get("audit_id", ""), d)
    (d / "FINAL-brand-growth-audit.html").write_text(html, encoding="utf-8")
    xlsx = build_workbook(d, chk["verdict"])
    from agency_growth.reporting.dashboard import run_dashboard

    dash = run_dashboard(d)            # one-page, plain-language view of the whole audit
    left = final.read_text(encoding="utf-8").count("<!-- WRITE:")
    emit({"ok": True, "verdict": chk["verdict"], "reasons": chk["reasons"], "at_a_glance": glance,
          "unwritten_parts": left, "dashboard": dash["file"],
          "files": [dash["file"], str(final), str(d / "FINAL-brand-growth-audit.html"), str(xlsx)]})


def main():  # pragma: no cover
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    app()
