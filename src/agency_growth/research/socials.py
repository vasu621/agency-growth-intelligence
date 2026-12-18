"""Social profile links from page HTML."""
from __future__ import annotations

import re

from bs4 import BeautifulSoup

from agency_growth.models.website import SocialLinks

PATTERNS = {
    "instagram": re.compile(r"https?://(?:www\.)?instagram\.com/(?!p/|reel/|explore/|accounts/)([A-Za-z0-9_.]+)/?", re.I),
    "facebook": re.compile(r"https?://(?:www\.|m\.)?(?:facebook|fb)\.com/(?!sharer|share|dialog|plugins|tr\b)([A-Za-z0-9_.\-/]+)", re.I),
    "youtube": re.compile(r"https?://(?:www\.)?youtube\.com/(@[A-Za-z0-9_.\-]+|channel/[A-Za-z0-9_\-]+|c/[A-Za-z0-9_.\-]+|user/[A-Za-z0-9_.\-]+)", re.I),
    "linkedin": re.compile(r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/(company|in)/([A-Za-z0-9_.\-]+)", re.I),
    "x": re.compile(r"https?://(?:www\.)?(?:twitter|x)\.com/(?!intent|share|home)([A-Za-z0-9_]+)", re.I),
    "pinterest": re.compile(r"https?://(?:[a-z]{2}\.)?pinterest\.[a-z.]+/([A-Za-z0-9_]+)", re.I),
    "whatsapp": re.compile(r"https?://(?:wa\.me|api\.whatsapp\.com/send)[^\s\"'<>]*", re.I),
    "tiktok": re.compile(r"https?://(?:www\.)?tiktok\.com/@([A-Za-z0-9_.]+)", re.I),
}


def find_socials(soup: BeautifulSoup) -> SocialLinks:
    hrefs = [a.get("href", "") for a in soup.find_all("a", href=True)]
    found = {}
    for key, rx in PATTERNS.items():
        for h in hrefs:
            m = rx.match(h.strip())
            if m:
                found[key] = m.group(0).split("?")[0].rstrip("/")
                break
    return SocialLinks(**found)


def instagram_handle(url: str | None) -> str | None:
    if not url:
        return None
    m = PATTERNS["instagram"].match(url)
    return m.group(1) if m else None
