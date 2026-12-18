"""yt-dlp wrapper: flat channel extraction (no downloads)."""
from __future__ import annotations


class YtError(Exception):
    pass


def extract(url: str, limit: int = 30) -> dict:
    try:
        import yt_dlp
    except ImportError as e:
        raise YtError("yt-dlp not installed") from e
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "extract_flat": "in_playlist",
            "playlistend": limit, "ignoreerrors": True}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=False) or {}
    except Exception as e:  # noqa: BLE001 - yt-dlp raises many types
        raise YtError(str(e)) from e
