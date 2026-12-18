"""Optional headless browser (Playwright) for JavaScript-only public pages such as the Meta Ad Library."""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path


class Unavailable(Exception):
    """Playwright or its Chromium is not installed. Agents fall back to their connectors."""


def available() -> bool:
    try:
        import playwright  # noqa: F401
    except ImportError:
        return False
    return True


def install_browser() -> int:
    """pip install playwright (if needed) + download Chromium. Returns exit code."""
    if not available():
        rc = subprocess.call([sys.executable, "-m", "pip", "install", "playwright>=1.45,<2"])
        if rc:
            return rc
    return subprocess.call([sys.executable, "-m", "playwright", "install", "chromium"])


def run_page(url: str, js: str, scrolls: int = 4, wait_ms: int = 2500, timeout_ms: int = 45000):
    """Open url headless, scroll slowly, then evaluate `js` in the page and return its result."""
    try:
        from playwright.sync_api import Error as PwError
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        raise Unavailable("playwright not installed (run: setup --browser)") from e
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(locale="en-US", viewport={"width": 1366, "height": 900},
                                    extra_http_headers={"Accept-Language": "en-US,en;q=0.9"})
            page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")
            page.wait_for_timeout(wait_ms)
            for _ in range(scrolls):
                page.mouse.wheel(0, 2500)
                page.wait_for_timeout(1500)
            result = page.evaluate(js)
            browser.close()
            return result
    except PwError as e:
        msg = str(e)
        if "Executable doesn't exist" in msg or "playwright install" in msg:
            raise Unavailable("Chromium not installed (run: setup --browser)") from e
        raise


def data_dir() -> Path:
    """Private per-machine data folder (set by the launcher); never inside the plugin repo."""
    return Path(os.environ.get("AGENCY_GROWTH_DATA") or Path.home() / ".agency-growth")


def session_file(site: str) -> Path:
    """Login sessions live in one fixed per-user folder (~/.agency-growth/sessions), whatever --data-dir is used,
    so a login made from the terminal is found by audits run through Claude Code, and survives plugin updates."""
    base = os.environ.get("AGENCY_GROWTH_SESSIONS")
    return (Path(base) if base else Path.home() / ".agency-growth" / "sessions") / f"{site}.json"


MOBILE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
             "Version/17.5 Mobile/15E148 Safari/604.1")


def screenshots(url: str, out_dir: Path, prefix: str = "page", js: str | None = None, wait_ms: int = 4500,
                timeout_ms: int = 45000, full_max_height: int = 6000, measure_speed: bool = True) -> dict:
    """Desktop (1440x900) + full-page (capped) + mobile (390x844) screenshots as JPEG; evaluate `js` on desktop.

    The mobile visit is throttled (slow 4G, 4x CPU) and measures LCP, CLS, load time, page weight and requests.
    Returns {"files": {"desktop", "desktop_full", "mobile"}, "js": result, "speed": {...}}."""
    try:
        from playwright.sync_api import Error as PwError
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        raise Unavailable("playwright not installed (run: setup --browser)") from e
    out_dir.mkdir(parents=True, exist_ok=True)
    files, result, speed = {}, None, {}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(locale="en-US", viewport={"width": 1440, "height": 900},
                                      extra_http_headers={"Accept-Language": "en-US,en;q=0.9"})
            page = ctx.new_page()
            page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")
            page.wait_for_timeout(wait_ms)
            if js:
                result = page.evaluate(js)          # measured before popups are dismissed (counts them)
            page.keyboard.press("Escape")
            page.wait_for_timeout(600)
            f = out_dir / f"{prefix}-desktop.jpg"
            page.screenshot(path=str(f), type="jpeg", quality=70)
            files["desktop"] = str(f)
            height = min(page.evaluate("document.documentElement.scrollHeight") or 900, full_max_height)
            for _ in range(0, height, 900):         # scroll so lazy images load before the full capture
                page.mouse.wheel(0, 900)
                page.wait_for_timeout(250)
            f = out_dir / f"{prefix}-desktop-full.jpg"
            page.screenshot(path=str(f), type="jpeg", quality=60,
                            clip={"x": 0, "y": 0, "width": 1440, "height": height})
            files["desktop_full"] = str(f)
            mctx = browser.new_context(locale="en-US", viewport={"width": 390, "height": 844}, is_mobile=True,
                                       has_touch=True, device_scale_factor=2, user_agent=MOBILE_UA)
            m = mctx.new_page()
            m.add_init_script(PERF_INIT)
            if measure_speed:
                cdp = mctx.new_cdp_session(m)
                net = {"bytes": 0, "requests": 0}
                cdp.on("Network.loadingFinished",
                       lambda ev: net.__setitem__("bytes", net["bytes"] + ev.get("encodedDataLength", 0)))
                cdp.on("Network.requestWillBeSent", lambda ev: net.__setitem__("requests", net["requests"] + 1))
                cdp.send("Network.enable")
                cdp.send("Network.emulateNetworkConditions", SLOW_4G)
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            m.goto(url, timeout=max(timeout_ms, 90000), wait_until="domcontentloaded")
            try:
                m.wait_for_load_state("load", timeout=60000)
            except PwError:
                speed_note = "page still loading after 60 s on slow 4G"
            else:
                speed_note = None
            m.wait_for_timeout(wait_ms)
            speed = m.evaluate(PERF_READ)
            if measure_speed and net["requests"]:
                speed["page_weight_kb"], speed["requests"] = round(net["bytes"] / 1024), net["requests"]
            if speed_note:
                speed["note"] = speed_note
            speed["conditions"] = "local Chromium, mobile 390x844, slow 4G (1.6 Mbps, 150 ms), 4x CPU" \
                if measure_speed else "local Chromium, mobile, no throttling"
            f = out_dir / f"{prefix}-mobile.jpg"
            m.screenshot(path=str(f), type="jpeg", quality=70)
            files["mobile"] = str(f)
            browser.close()
    except PwError as e:
        msg = str(e)
        if "Executable doesn't exist" in msg or "playwright install" in msg:
            raise Unavailable("Chromium not installed (run: setup --browser)") from e
        if not files:
            raise
    return {"files": files, "js": result, "speed": speed}


SLOW_4G = {"offline": False, "latency": 150, "downloadThroughput": 1.6 * 1024 * 1024 / 8,
           "uploadThroughput": 750 * 1024 / 8}
PERF_INIT = """
window.__lcp = 0; window.__cls = 0;
try {
  new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lcp = e.startTime; })
    .observe({type: 'largest-contentful-paint', buffered: true});
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
    .observe({type: 'layout-shift', buffered: true});
} catch (e) {}
"""
PERF_READ = """() => {
  const res = performance.getEntriesByType('resource'), nav = performance.getEntriesByType('navigation')[0] || {};
  const bytes = res.reduce((s, r) => s + (r.transferSize || r.encodedBodySize || 0), nav.transferSize || 0);
  return {lcp_seconds: window.__lcp ? Math.round(window.__lcp / 100) / 10 : null,
          cls: Math.round((window.__cls || 0) * 1000) / 1000,
          load_seconds: nav.loadEventEnd ? Math.round(nav.loadEventEnd / 100) / 10 : null,
          page_weight_kb: Math.round(bytes / 1024), requests: res.length + 1};
}"""


def login_session(site: str, login_url: str, cookie: str, timeout_s: int = 300) -> Path:
    """Open a visible browser; the person logs in by hand; save the session (cookies) for later headless runs.

    No password is read or stored by this tool: only the browser session, in the private data folder.
    """
    try:
        from playwright.sync_api import Error as PwError
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        raise Unavailable("playwright not installed (run: setup --browser)") from e
    path = session_file(site)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            ctx = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 860})
            page = ctx.new_page()
            page.goto(login_url, wait_until="domcontentloaded")
            end = time.time() + timeout_s
            while time.time() < end:
                if any(c["name"] == cookie for c in ctx.cookies()):
                    page.wait_for_timeout(3000)
                    ctx.storage_state(path=str(path))
                    browser.close()
                    return path
                page.wait_for_timeout(2000)
            browser.close()
    except PwError as e:
        msg = str(e)
        if "Executable doesn't exist" in msg or "playwright install" in msg:
            raise Unavailable("Chromium not installed (run: setup --browser)") from e
        raise
    raise TimeoutError(f"not logged in within {timeout_s} s")


def capture_page(url: str, scrolls: int = 4, response_contains: str = "graphql", wait_ms: int = 5000,
                 timeout_ms: int = 45000, js: str | None = None, storage_state: str | None = None) -> dict:
    """Open url headless, scroll slowly, return {html, text, responses[], final_url, js}.

    responses = bodies of XHR whose URL contains `response_contains`; js = result of evaluating `js` at the end;
    storage_state = a saved login session (see login_session)."""
    try:
        from playwright.sync_api import Error as PwError
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        raise Unavailable("playwright not installed (run: setup --browser)") from e
    hits = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(locale="en-US", viewport={"width": 1366, "height": 900},
                                      extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
                                      storage_state=storage_state)
            page = ctx.new_page()
            page.on("response", lambda r: hits.append(r) if response_contains in r.url else None)
            page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")
            page.wait_for_timeout(wait_ms)
            for _ in range(scrolls):
                page.mouse.wheel(0, 3000)
                page.wait_for_timeout(1800)
            bodies = []
            for r in hits:
                try:
                    bodies.append(r.text())
                except PwError:
                    continue
            out = {"html": page.content(), "text": page.evaluate("document.body.innerText"), "responses": bodies,
                   "final_url": page.url, "js": page.evaluate(js) if js else None}
            browser.close()
            return out
    except PwError as e:
        msg = str(e)
        if "Executable doesn't exist" in msg or "playwright install" in msg:
            raise Unavailable("Chromium not installed (run: setup --browser)") from e
        raise
