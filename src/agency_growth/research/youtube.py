"""YouTube channel stats: subscribers, recent videos and shorts, median views."""
from __future__ import annotations

from datetime import date, datetime
from statistics import median

from agency_growth.integrations.ytdlp import YtError, extract
from agency_growth.models.youtube import ChannelStats, VideoStat


def _entries(info: dict) -> list[dict]:
    out = []
    for e in info.get("entries") or []:
        if e and e.get("_type") == "playlist" or (e and e.get("entries")):
            out += [x for x in (e.get("entries") or []) if x]
        elif e:
            out.append(e)
    return out


def _day(e: dict):
    if e.get("upload_date"):
        return datetime.strptime(e["upload_date"], "%Y%m%d").date()
    if e.get("timestamp"):
        return datetime.fromtimestamp(e["timestamp"]).date()
    return None


def from_info(info: dict, url: str, shorts_info: dict | None = None) -> ChannelStats:
    vids = []
    for e in _entries(info):
        vid = e.get("id")
        if not vid:
            continue
        dur = e.get("duration")
        vids.append(VideoStat(id=vid, title=(e.get("title") or "")[:200], url=e.get("url") or f"https://youtu.be/{vid}",
                              views=e.get("view_count"), duration_s=dur,
                              is_short=(dur is not None and dur <= 60) or "/shorts/" in (e.get("url") or ""),
                              published=_day(e)))
    if shorts_info:
        have = {v.id for v in vids}
        for e in _entries(shorts_info):
            if e.get("id") and e["id"] not in have:
                vids.append(VideoStat(id=e["id"], title=(e.get("title") or "")[:200],
                                      url=f"https://www.youtube.com/shorts/{e['id']}",
                                      views=e.get("view_count"), is_short=True, published=_day(e)))
    views = [v.views for v in vids if v.views is not None]
    sv = [v.views for v in vids if v.is_short and v.views is not None]
    lv = [v.views for v in vids if not v.is_short and v.views is not None]
    return ChannelStats(
        url=url, collected_on=date.today(), source="python",
        channel=info.get("channel") or info.get("uploader") or info.get("title"),
        subscribers=info.get("channel_follower_count"), videos=vids,
        shorts_share=round(sum(1 for v in vids if v.is_short) / len(vids), 3) if vids else None,
        median_views=median(views) if views else None,
        median_views_shorts=median(sv) if sv else None, median_views_long=median(lv) if lv else None)


def fetch_channel(url: str, limit: int = 30) -> ChannelStats:
    base = url.rstrip("/")
    for suffix in ("/videos", "/shorts", "/featured", "/streams"):
        if base.endswith(suffix):
            base = base[: -len(suffix)]
    try:
        info = extract(base + "/videos", limit)
        try:
            shorts = extract(base + "/shorts", limit // 2)
        except YtError:
            shorts = None
    except YtError as e:
        return ChannelStats(url=url, available=False, error=str(e)[:300], collected_on=date.today(), source="python")
    return from_info(info, url, shorts)
