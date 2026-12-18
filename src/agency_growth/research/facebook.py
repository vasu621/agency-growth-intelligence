"""Facebook page: followers / following / likes (public) and recent posts (needs a saved login session)."""
from __future__ import annotations

import re
from datetime import date, timedelta

from agency_growth.integrations import browser
from agency_growth.models.facebook import FacebookData, FbPost

NUM = r"([\d.,]+\s?[KkMm]?)"


def to_int(s: str | None) -> int | None:
    if not s:
        return None
    s = s.replace(",", "").replace(" ", "")
    mult = 1
    if s[-1] in "Kk":
        mult, s = 1000, s[:-1]
    elif s[-1] in "Mm":
        mult, s = 1_000_000, s[:-1]
    try:
        return int(float(s) * mult)
    except ValueError:
        return None


def parse_header(text: str, title: str, url: str, brand: str) -> FacebookData:
    fb = FacebookData(brand=brand, url=url, collected_on=date.today(), source="python")
    fb.page_name = re.sub(r"\s*\|\s*Facebook\s*$", "", title or "").strip() or None
    if fb.page_name and fb.page_name.lower() == "facebook":
        fb.page_name = None                                    # generic title: login wall or missing page
    if re.search(r"(content|page) isn.t available|this page isn.t available|link you followed may be broken",
                 text, re.I):
        fb.available = False
        fb.error = "page not available (deleted, renamed or restricted); check the link on the website"
        return fb
    m = re.search(NUM + r"\s+followers", text)
    fb.followers = to_int(m.group(1)) if m else None
    m = re.search(NUM + r"\s+following", text)
    fb.following = to_int(m.group(1)) if m else None
    m = re.search(NUM + r"\s+likes", text)
    fb.likes = to_int(m.group(1)) if m else None
    if fb.followers is None and fb.likes is None:
        fb.available = False
        fb.error = "no follower/like count visible to a logged-out visitor"
    if "Log in" in text or "Log In" in text:
        fb.notes.append("posts are hidden from logged-out visitors: run `setup --facebook-login` once to read recent posts")
    return fb


POSTS_JS = r"""
() => {
  const units = [...document.querySelectorAll('div[aria-posinset], div[role="article"]')]
    .filter(el => !el.parentElement.closest('div[aria-posinset], div[role="article"]'));
  return units.slice(0, 40).map(el => {
    const links = [...el.querySelectorAll('a[href]')].map(a => ({
      href: a.href, label: a.getAttribute('aria-label') || '', text: (a.innerText || '').trim()}));
    const labels = [...el.querySelectorAll('[aria-label]')].map(x => x.getAttribute('aria-label')).filter(Boolean);
    return {text: (el.innerText || '').slice(0, 3000), links: links.slice(0, 60), labels: labels.slice(0, 80),
            video: !!el.querySelector('video')};
  });
}
"""

POST_URL = re.compile(r"facebook\.com/(?:[^/?#]+/(?:posts|videos)/[^/?#]+|reel/\d+|watch/?\?v=\d+|"
                      r"permalink\.php\?story_fbid=[^&#]+|photo(?:\.php)?/?\?fbid=\d+|[^/?#]+/photos/[^?#]+)")
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], 1)}
REL = re.compile(r"^(\d{1,2})\s?(m|h|d|w|y)$", re.I)
ABS = re.compile(r"^([A-Z][a-z]+)\s+(\d{1,2})(?:,\s*(\d{4}))?(?:\s+at\s+.*)?$")


def _post_date(candidates: list[str], today: date) -> date | None:
    for c in candidates:
        c = c.strip()
        m = REL.match(c)
        if m:
            n, u = int(m.group(1)), m.group(2).lower()
            days = {"m": 0, "h": 0, "d": n, "w": 7 * n, "y": 365 * n}[u]
            return today - timedelta(days=days)
        if c.lower() in ("yesterday",):
            return today - timedelta(days=1)
        m = ABS.match(c)
        if m and m.group(1).lower() in MONTHS:
            y = int(m.group(3)) if m.group(3) else today.year
            try:
                d = date(y, MONTHS[m.group(1).lower()], int(m.group(2)))
            except ValueError:
                continue
            return d.replace(year=y - 1) if d > today and not m.group(3) else d
    return None


def _first(rx: str, text: str) -> int | None:
    m = re.search(rx, text, re.I)
    return to_int(m.group(1)) if m else None


def parse_posts(units: list[dict], page_url: str, today: date | None = None, limit: int = 12) -> list[FbPost]:
    today = today or date.today()
    posts, seen = [], set()
    for u in units or []:
        text = u.get("text") or ""
        url = None
        for a in u.get("links", []):
            m = POST_URL.search(a.get("href", ""))
            if m:
                url = "https://www." + m.group(0)
                break
        if not url or url in seen:
            continue
        seen.add(url)
        cands = [a.get("text", "") for a in u.get("links", [])] + [a.get("label", "") for a in u.get("links", [])]
        kind = ("reel" if "/reel/" in url else "video" if ("/videos/" in url or "watch" in url or u.get("video"))
                else "photo" if "photo" in url else "post")
        labels = " | ".join(u.get("labels", []))
        reactions = _first(r"All reactions:?\s*\n?\s*" + NUM, text) or _first(NUM + r"\s+(?:reactions?|people reacted)", labels)
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        noise = re.compile(r"comments?|shares?|reactions?|Like|Comment|Share$")
        body = [ln for ln in lines[2:12] if len(ln) > 25 and not noise.search(ln)]
        posts.append(FbPost(url=url, date=_post_date(cands, today), type=kind, reactions=reactions,
                            comments=_first(NUM + r"\s+comments?\b", text), shares=_first(NUM + r"\s+shares?\b", text),
                            views=_first(NUM + r"\s+(?:views|plays)\b", text), caption=body[0][:300] if body else None))
        if len(posts) >= limit:
            break
    return posts


def fetch_facebook_page(url: str, brand: str | None = None, posts: int = 12) -> FacebookData:
    """Header from the public page; recent posts too when a saved login session exists (setup --facebook-login)."""
    brand = brand or url.rstrip("/").rsplit("/", 1)[-1]
    state = browser.session_file("facebook")
    logged_in = state.is_file() and posts > 0
    try:
        cap = browser.capture_page(url, scrolls=max(2, posts // 3) if logged_in else 0,
                                   response_contains="__no_capture__", wait_ms=5000,
                                   js=POSTS_JS if logged_in else None,
                                   storage_state=str(state) if logged_in else None)
    except browser.Unavailable as e:
        return FacebookData(brand=brand, url=url, available=False, error=str(e), collected_on=date.today(),
                            source="python")
    title = re.search(r"<title[^>]*>([^<]*)</title>", cap["html"])
    fb = parse_header(cap["text"], title.group(1) if title else "", url, brand)
    if not logged_in:
        return fb
    final = cap.get("final_url") or ""
    if "/login" in final or "checkpoint" in final:
        fb.notes = [n for n in fb.notes if "logged-out" not in n]
        fb.notes.append("saved Facebook session expired or needs a check: run `setup --facebook-login` again")
        return fb
    fb.posts = parse_posts(cap.get("js") or [], url, limit=posts)
    fb.source = "python (logged-in session)"
    fb.notes = [n for n in fb.notes if "logged-out" not in n]
    if not fb.posts:
        fb.notes.append("logged in, but no posts were found on the page (layout change or no recent posts)")
    else:
        n_date = sum(1 for p in fb.posts if p.date)
        fb.notes.append(f"{len(fb.posts)} recent posts read with the saved session; {n_date} with a readable date")
    return fb
