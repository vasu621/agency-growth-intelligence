"""Google Ads Transparency Center (public): does the domain advertise, how many ads, which formats."""
from __future__ import annotations

import re
from datetime import date

from agency_growth.integrations import browser
from agency_growth.models.ads import AdLibraryResult

URL = "https://adstransparency.google.com/?region={region}&domain={domain}"

JS = r"""
() => {
  const t = document.body.innerText || '';
  const imgs = document.querySelectorAll('creative-preview img, .creative-container img').length;
  const vids = document.querySelectorAll('creative-preview video, [aria-label*="video" i]').length;
  return {text: t.slice(0, 20000), imgs, vids};
}
"""


def _count(s: str) -> int:
    s = s.replace(",", "").lower()
    mult = 1000 if s.endswith("k") else 1_000_000 if s.endswith("m") else 1
    return int(float(s.rstrip("km")) * mult)


def parse(raw: dict, domain: str, region: str) -> AdLibraryResult:
    text = raw.get("text", "")
    m = re.search(r"~?\s?([\d.,]+\s?[kKmM]?)\s+ads?\b", text)
    total = _count(m.group(1).replace(" ", "")) if m else None
    no_ads = bool(re.search(r"no ads|didn't find any ads|\b0 ads", text, re.I))
    lines = [ln.strip() for ln in text.splitlines()]
    advertisers = sorted({lines[i - 1] for i, ln in enumerate(lines) if ln == "Verified" and i and lines[i - 1]})
    formats = [f for f in ("text", "image", "video") if re.search(r"\bformat:?[^\n]*\b" + f + r"\b", text, re.I)]
    return AdLibraryResult(brand=domain, network="google", query=domain, country=region,
                           url=URL.format(region=region, domain=domain), collected_on=date.today(),
                           source="python", total_active=0 if no_ads else total, formats_seen=formats,
                           page_name=", ".join(advertisers) or None)


def fetch_google_ads(domain: str, region: str = "IN") -> AdLibraryResult:
    url = URL.format(region=region.upper(), domain=domain)
    try:
        raw = browser.run_page(url, JS, scrolls=2)
    except browser.Unavailable as e:
        return AdLibraryResult(brand=domain, network="google", query=domain, country=region, url=url,
                               available=False, error=str(e), collected_on=date.today(), source="python")
    return parse(raw or {}, domain, region.upper())
