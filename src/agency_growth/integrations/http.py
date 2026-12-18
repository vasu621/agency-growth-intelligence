"""Polite HTTP: one request per second per domain, robots.txt, retries, block detection."""
from __future__ import annotations

import time
import urllib.robotparser
from urllib.parse import urlparse

import httpx

from agency_growth.config import research_config

BLOCK_MARKERS = ("cf-chl", "challenge-platform", "Attention Required! | Cloudflare", "Access Denied",
                 "captcha", "Request unsuccessful. Incapsula")


class Blocked(Exception):
    """The site refused automated access (status, challenge page or robots.txt)."""


class PoliteClient:
    def __init__(self, timeout: float | None = None, rate: float | None = None, client: httpx.Client | None = None):
        cfg = research_config().crawl
        self.ua = cfg["user_agent"]
        self.rate = cfg["rate_limit_seconds"] if rate is None else rate
        self.respect_robots = cfg.get("respect_robots_txt", True)
        self._last: dict[str, float] = {}
        self._robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}
        self.client = client or httpx.Client(
            timeout=timeout or cfg["timeout_seconds"], follow_redirects=True,
            headers={"User-Agent": self.ua, "Accept-Language": "en-IN,en;q=0.9",
                     "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"})

    def close(self):
        self.client.close()

    def _wait(self, host: str):
        gap = time.monotonic() - self._last.get(host, 0)
        if gap < self.rate:
            time.sleep(self.rate - gap)
        self._last[host] = time.monotonic()

    def allowed(self, url: str) -> bool:
        if not self.respect_robots:
            return True
        p = urlparse(url)
        key = f"{p.scheme}://{p.netloc}"
        if key not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                self._wait(p.netloc)
                r = self.client.get(key + "/robots.txt")
                if r.status_code >= 400:
                    rp = None  # no robots.txt -> allowed
                else:
                    rp.parse(r.text.splitlines())
            except httpx.HTTPError:
                rp = None
            self._robots[key] = rp
        rp = self._robots[key]
        return True if rp is None else rp.can_fetch(self.ua, url)

    def get(self, url: str, retries: int = 2) -> httpx.Response:
        if not self.allowed(url):
            raise Blocked(f"robots.txt disallows {url}")
        host = urlparse(url).netloc
        last_exc: Exception | None = None
        for attempt in range(retries + 1):
            self._wait(host)
            try:
                r = self.client.get(url)
            except httpx.HTTPError as e:
                last_exc = e
                time.sleep(1.5 * (attempt + 1))
                continue
            if r.status_code in (429, 503) and attempt < retries:
                time.sleep(3 * (attempt + 1))
                continue
            if r.status_code in (401, 403, 429, 503):
                raise Blocked(f"HTTP {r.status_code} for {url}")
            head = r.text[:4000] if "text" in r.headers.get("content-type", "") else ""
            if any(m.lower() in head.lower() for m in BLOCK_MARKERS) and r.status_code != 200:
                raise Blocked(f"challenge page for {url}")
            return r
        raise Blocked(f"network error for {url}: {last_exc}")
