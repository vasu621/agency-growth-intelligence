"""Brand look & feel from the live website: screenshots (desktop, mobile), fonts, colours, logo, tone of voice.

The numbers are measured from the rendered page (computed styles of visible elements). Judging the look itself
(premium vs mass, photography style, consistency with Instagram) is done by the brand-analyst agent, which opens
the screenshots saved next to brand-identity.json.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from agency_growth.integrations import browser
from agency_growth.models.brand import BrandIdentity, ColorUse, FontUse

STYLE_JS = r"""
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const fam = s => (s || '').split(',')[0].replace(/["']/g, '').trim();
  const hex = c => { const m = (c || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?/);
    if (!m || (m[4] !== undefined && +m[4] < 0.5)) return null;
    return '#' + [m[1], m[2], m[3]].map(x => (+x).toString(16).padStart(2, '0')).join(''); };
  const first = sel => { for (const el of document.querySelectorAll(sel)) if (vis(el)) return el; return null; };
  const all = [...document.querySelectorAll('body *')].filter(el => el.children.length < 50).slice(0, 4000);
  const fonts = {}, area = {}; let total = 0;
  for (const el of all) {
    if (!vis(el)) continue;
    const s = getComputedStyle(el);
    if ((el.innerText || '').trim() && el.childElementCount === 0) { const f = fam(s.fontFamily); fonts[f] = (fonts[f] || 0) + 1; }
    const bg = hex(s.backgroundColor);
    if (bg) { const r = el.getBoundingClientRect();
      const a = Math.min(r.width, innerWidth) * Math.min(r.height, 3000); area[bg] = (area[bg] || 0) + a; total += a; }
  }
  const h = first('h1') || first('h2'); const btn = first('button:not([aria-hidden]), a[class*="btn" i], a[class*="button" i], [type="submit"]');
  const body = getComputedStyle(document.body);
  const logo = first('header img[alt*="logo" i], header img[src*="logo" i], img[alt*="logo" i], img[src*="logo" i], header svg');
  const meta = n => (document.querySelector(`meta[name="${n}"], meta[property="${n}"]`) || {}).content || null;
  const sources = [...document.querySelectorAll('link[href*="fonts.googleapis"], link[href*="typekit"], link[href*="fonts.shopify"]')].map(l => l.href);
  const faces = []; try { document.fonts.forEach(f => { if (f.status === 'loaded') faces.push(f.family.replace(/["']/g, '')); }); } catch (e) {}
  const txt = sel => [...document.querySelectorAll(sel)].filter(vis).map(e => (e.innerText || '').trim().replace(/\s+/g, ' '))
    .filter(t => t && t.length < 140);
  const dialogs = [...document.querySelectorAll('[role="dialog"], [aria-modal="true"], [class*="popup" i], [class*="modal" i]')].filter(vis).length;
  return {
    fonts: Object.entries(fonts).sort((a, b) => b[1] - a[1]).slice(0, 8),
    palette: Object.entries(area).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([c, a]) => [c, total ? a / total : 0]),
    heading_font: h ? fam(getComputedStyle(h).fontFamily) : null, body_font: fam(body.fontFamily),
    button_font: btn ? fam(getComputedStyle(btn).fontFamily) : null,
    background: hex(body.backgroundColor) || '#ffffff', text_color: hex(body.color),
    button_bg: btn ? hex(getComputedStyle(btn).backgroundColor) : null, button_text: btn ? hex(getComputedStyle(btn).color) : null,
    logo: logo ? (logo.currentSrc || logo.src || (logo.tagName === 'svg' ? 'inline svg' : null)) : null,
    theme_color: meta('theme-color'), og_image: meta('og:image'),
    sources: sources.concat([...new Set(faces)].map(f => 'loaded: ' + f)).slice(0, 12),
    headlines: [...new Set(txt('h1, h2, [class*="hero" i] p, [class*="banner" i] p'))].slice(0, 12),
    ctas: [...new Set(txt('button, a[class*="btn" i], a[class*="button" i]'))].filter(t => t.length < 40).slice(0, 15),
    images: document.images.length, dialogs,
  };
}
"""


def _apply(bi: BrandIdentity, raw: dict) -> BrandIdentity:
    bi.fonts = [FontUse(family=f, elements=n) for f, n in raw.get("fonts", []) if f]
    bi.palette = [ColorUse(hex=c, share=round(s, 3)) for c, s in raw.get("palette", []) if s >= 0.01]
    for k in ("heading_font", "body_font", "button_font", "background", "text_color", "button_bg", "button_text",
              "theme_color", "og_image"):
        setattr(bi, k, raw.get(k) or None)
    bi.logo_url = raw.get("logo")
    bi.font_sources = raw.get("sources", [])
    bi.headlines, bi.ctas = raw.get("headlines", []), raw.get("ctas", [])
    bi.image_count, bi.popups_on_load = raw.get("images"), raw.get("dialogs")
    return bi


def fetch_brand_identity(url: str, brand: str, out_dir: Path) -> BrandIdentity:
    bi = BrandIdentity(brand=brand, url=url, collected_on=date.today(), source="python")
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        res = browser.screenshots(url, out_dir, prefix="brand", js=STYLE_JS)
    except browser.Unavailable as e:
        bi.available, bi.error = False, str(e)
        return bi
    except Exception as e:  # noqa: BLE001 - a site that will not render is reported, not fatal
        bi.available, bi.error = False, f"page did not render: {str(e)[:200]}"
        return bi
    _apply(bi, res.get("js") or {})
    bi.screenshots = res.get("files", {})
    sp = res.get("speed") or {}
    bi.mobile_lcp_seconds, bi.mobile_cls = sp.get("lcp_seconds"), sp.get("cls")
    bi.mobile_load_seconds, bi.page_weight_kb, bi.requests = sp.get("load_seconds"), sp.get("page_weight_kb"), sp.get("requests")
    bi.speed_conditions = sp.get("conditions")
    if sp.get("note"):
        bi.notes.append(sp["note"])
    if bi.popups_on_load:
        bi.notes.append(f"{bi.popups_on_load} popup/modal element(s) visible right after load (check the mobile screenshot)")
    if not bi.fonts:
        bi.notes.append("no text styles read (page may be blocked or rendered in a canvas)")
    return bi
