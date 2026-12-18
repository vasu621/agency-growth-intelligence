"""FINAL-brand-growth-audit.md -> self-contained, print-ready HTML."""
from __future__ import annotations

import base64
import re
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown_it import MarkdownIt

from agency_growth import __version__
from agency_growth.paths import slugify

TEMPLATES = Path(__file__).parent / "templates"
TAG_HTML = [
    (re.compile(r"\((Verified)(?::\s*(<a [^>]*>[^<]*</a>|[^)]*))?\)"), "v"),
    (re.compile(r"\((Reported)(?::\s*(<a [^>]*>[^<]*</a>|[^)]*))?\)"), "r"),
    (re.compile(r"\((Inferred)([^)]*)\)"), "i"),
    (re.compile(r"\((Not found)([^)]*)\)"), "n"),
]


def _tags(html: str) -> str:
    def rep(cls):
        def f(m):
            label = m.group(1)
            src = m.group(2) or ""
            src = src.lstrip(": ").strip()
            if src.startswith("<a "):
                src = re.sub(r">[^<]*</a>", ">source</a>", src)
            return f'<span class="tag {cls}">{label}{(": " + src) if src else ""}</span>'
        return f
    for rx, cls in TAG_HTML:
        html = rx.sub(rep(cls), html)
    html = re.sub(r"<strong>(HIGH|MEDIUM|LOW)</strong>", r'<strong class="p-\1">\1</strong>', html)
    html = html.replace("<strong>Medium (Test)</strong>", '<strong class="p-TEST">Medium (Test)</strong>')
    return html


SWATCH = re.compile(r"(?<![\w'=/&#;-])#([0-9a-fA-F]{6})(?![0-9a-zA-Z_-])(?![^<]*>)")
IMG = re.compile(r'<img src="([^"]+)"')
MAX_EMBED = 1_500_000


def _swatches(html: str) -> str:
    """Show a colour chip before hex codes in the text (palettes in the look & feel section)."""
    return SWATCH.sub(lambda m: f'<span class="sw" style="background:#{m.group(1)}"></span>#{m.group(1)}', html)


def _embed_images(html: str, base_dir: Path | None) -> str:
    """Inline local screenshots (relative paths) as data URIs so the HTML is one shareable file."""
    if base_dir is None:
        return html

    def rep(m):
        src = m.group(1)
        if src.startswith(("http:", "https:", "data:")):
            return m.group(0)
        f = (base_dir / src).resolve()
        if not f.is_file() or f.stat().st_size > MAX_EMBED or base_dir.resolve() not in f.parents:
            return m.group(0)
        mime = "image/png" if f.suffix.lower() == ".png" else "image/jpeg"
        return f'<img loading="lazy" src="data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}"'
    return IMG.sub(rep, html)


def render_html(md_text: str, brand: str, audit_id: str, base_dir: Path | None = None) -> str:
    md = MarkdownIt("commonmark", {"html": False, "linkify": True, "typographer": True}).enable("table")
    try:
        md.enable("linkify")
    except Exception:  # noqa: BLE001 - linkify-it-py optional
        pass
    tokens = md.parse(md_text)
    toc, used = [], set()
    for i, t in enumerate(tokens):
        if t.type == "heading_open" and t.tag == "h2":
            text = tokens[i + 1].content
            hid = slugify(text)[:60]
            while hid in used:
                hid += "-x"
            used.add(hid)
            t.attrSet("id", hid)
            toc.append({"id": hid, "text": re.sub(r"[*_`]", "", text)})
    body = _embed_images(_swatches(_tags(md.renderer.render(tokens, md.options, {}))), base_dir)
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html", "j2"]))
    tpl = env.get_template("report.html.j2")
    from markupsafe import Markup
    title_m = re.search(r"^#\s+(.+)$", md_text, re.M)
    return tpl.render(title=title_m.group(1) if title_m else f"Brand Growth Audit: {brand}", brand=brand,
                      audit_id=audit_id, generated=datetime.now().strftime("%Y-%m-%d %H:%M"),
                      version=__version__, toc=toc, body=Markup(body))
