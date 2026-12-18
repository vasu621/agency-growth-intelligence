"""DASHBOARD.html: a one-page, plain-language summary of a finished audit for the business owner.

Reads what exists in the audit folder (every section is optional and is left out when its file is missing):
00-at-a-glance.json, FINAL-brand-growth-audit.md (the "> ..." line), 08b-channel-scorecard.json,
research/<slug>/presence.json, competitors.json, 09b-action-plan.md, 11-90-day-growth-roadmap.md,
09-strategy-scores.computed.json, 12-evidence-check.md and the brand-mobile.jpg screenshots.

build_dashboard_data() returns plain dicts and lists; the template only lays them out.
"""
from __future__ import annotations

import base64
import json
import re
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from agency_growth.reporting.excel import _md_table

TEMPLATES = Path(__file__).parent / "templates"
MAX_IMAGE = 600_000  # bytes per embedded screenshot

TOPIC_HELP = {
    "Brand & look": "your logo, colours, fonts and photos",
    "Website": "how fast and easy your site is, and whether it turns visitors into enquiries",
    "Offer & proof": "clear prices or packages, and proof such as reviews, client names and case studies",
    "SEO & Google search": "how easily people find you on Google",
    "Reviews & reputation": "your star ratings and what customers say about you online",
    "Social media": "your LinkedIn, Instagram, Facebook and YouTube pages",
    "Paid ads": "ads on Google, Facebook and Instagram",
    "Creators & UGC": "creators, influencers and customers posting about you",
    "Marketplaces & directories": "listings on sites like Amazon, Justdial or IndiaMART",
    "Retention & partnerships": "repeat customers, referrals, partners and local events",
}
LEVER_PLAIN = {
    "L01": "Small creators and influencers", "L02": "Celebrity ambassadors", "L03": "Reviews and customer stories",
    "L04": "Professional photo and video shoots", "L05": "AI-made content", "L06": "Founder posts (e.g. LinkedIn)",
    "L07": "Short videos and social trends", "L08": "Facebook and Instagram ads", "L09": "Google ads",
    "L10": "Google search (SEO) and helpful articles", "L11": "Marketplaces and directories",
    "L12": "Repeat customers, WhatsApp and referrals", "L13": "Partners and PR", "L14": "Local events and offline",
    "L15": "Packaged offers and B2B sales", "L16": "Website improvements", "L17": "Brand look (logo, colours, photos)",
}
CHANNEL_PLAIN = {
    "website": "Website", "google_search": "Found on Google search", "google_business": "Google Maps listing",
    "google_reviews": "Google reviews", "instagram": "Instagram", "facebook": "Facebook", "youtube": "YouTube",
    "linkedin": "LinkedIn", "x": "X (Twitter)", "whatsapp": "WhatsApp", "whatsapp_channel": "WhatsApp channel",
    "google_ads": "Google ads", "google_ads_search": "Google search ads", "meta_ads": "Facebook / Instagram ads",
    "justdial": "Justdial", "indiamart": "IndiaMART", "sulekha": "Sulekha", "tradeindia": "TradeIndia",
    "clutch": "Clutch", "goodfirms": "GoodFirms", "g2": "G2", "trustpilot": "Trustpilot", "stores": "Shop or office",
    "android_app": "Android app", "ios_app": "iPhone app", "aws_partner": "AWS partner listing",
    "gartner_peer_insights": "Gartner Peer Insights", "tata_cliq": "Tata CLiQ", "swiggy_instamart": "Swiggy Instamart",
}
GROUP_ORDER = ["website", "search", "social", "ads", "marketplace", "quick_commerce", "app", "offline", "other"]
# why a growth model that works for someone else does not fit this brand (keyed by summary.ENGINE_NAMES values)
NOT_FIT = {
    "events and tenders": "needs a bid team and very large contracts",
    "celebrity-led": "needs a national-brand budget",
    "case studies and proof": "built for much bigger buyers",
    "LinkedIn thought leadership": "built for much bigger buyers",
    "ads-led": "needs a much bigger ad budget",
    "marketplace-led": "sells products, not services",
    "partner programmes (OEM)": "relies on big vendor partnerships",
}
# growth-engine labels from summary.ENGINE_NAMES, in everyday words
ENGINE_PLAIN = {
    "SEO-led": "being found on Google", "ads-led": "paid ads",
    "Google reviews + local pages": "Google reviews and local area pages",
    "directory listings": "directory listings (Justdial, IndiaMART and similar)",
    "case studies and proof": "case studies and client proof", "partner programmes (OEM)": "partnerships with big tech brands",
    "LinkedIn thought leadership": "LinkedIn posts by its experts", "sales team / outbound": "a sales team contacting buyers",
    "events and tenders": "events and big tenders", "celebrity-led": "celebrity ads", "marketplace-led": "online marketplaces",
    "Instagram-led": "Instagram", "creator-led": "creators and influencers", "store-led": "its own stores",
    "offer-led": "discounts and offers", "community / PR-led": "community and press coverage",
    "AI-content-led": "AI-made content", "quick-commerce-led": "quick-delivery apps",
}
# short explanations for terms the audit files use; only the ones that appear on the page are shown
GLOSSARY = {
    "SEO": "getting found on Google without paying for ads", "GBP": "Google Business Profile, your listing on Google Maps",
    "LCP": "how many seconds the main part of a page takes to appear", "CPL": "cost per lead: ad spend divided by enquiries",
    "CTA": "call to action, the button that asks people to get in touch", "SERP": "the Google results page",
    "AMC": "annual maintenance contract", "SLA": "a promised response time", "NAP": "your name, address and phone number",
    "RSA": "a standard Google text ad", "UGC": "photos, videos and reviews made by customers",
    "CRM": "a simple system to track every enquiry", "GA4": "Google Analytics, which counts visits and enquiries",
    "GTM": "Google Tag Manager, a tool to add tracking to the site", "H1": "the main headline on a web page",
    "KPI": "a number you track to see progress", "Meta": "the company behind Facebook and Instagram",
    "UTM": "tags on links that show where a visitor came from", "B2B": "selling to other businesses",
}
VERDICT_PLAIN = {
    "ready with caveats": "Most facts were checked. A few numbers need a quick check before you use them.",
    "not ready": "Some key facts could not be checked yet. Check them before acting on the plan.",
    "ready": "The facts behind this plan were checked. It is ready to use.",
}
GROUP_PLAIN = {"start": "New", "do more": "Do more", "fix": "Fix", "keep": "Keep", "stop": "Stop"}
EFFORT_PLAIN = {"S": "Quick job", "M": "Some work", "L": "Big job"}
IMPACT_PLAIN = {"H": "Big impact", "M": "Medium impact", "L": "Small impact"}


# ---------- small helpers ----------

def _engine(label: str | None) -> str:
    return ", ".join(ENGINE_PLAIN.get(x.strip(), x.strip()) for x in (label or "").split(",") if x.strip())


def _glossary(data: dict) -> list[dict]:
    text = json.dumps(data, ensure_ascii=False)
    return [{"term": k, "means": v} for k, v in GLOSSARY.items() if re.search(rf"(?<![\w/.-]){re.escape(k)}(?![\w-])", text)]


def _json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def _text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def _clean(t: str | None) -> str:
    """Drop markdown, evidence tags and file references such as [04b, 10], (09b #8) or "10 §8.1"."""
    t = t or ""
    t = re.sub(r"\s*\((Verified|Reported|Inferred|Not found)[^)]*\)", "", t)
    t = re.sub(r"\s*\[\d{2}b?\b[^\]]*\]", "", t)
    t = re.sub(r"\s*\((?:0[1-9]|1[0-2])b?(?:\s*[§#,:][^)]*)?\)", "", t)
    t = re.sub(r"\b(?:0[1-9]|1[0-2])b?\s+(?=(?:marks|allows|suggests|gives|recommends|sized|says)\b)", "the audit ", t)
    t = re.sub(r"\b(the\s+)?\d{2}b?\s+§\s?[\d.]+\s*", r"\1", t)
    t = re.sub(r"(^|[.!?]\s+)the audit", r"\1The audit", t)
    t = re.sub(r"\b0\db\s+(?=[a-z])", "", t)                       # "08b brand identity rating"
    t = re.sub(r"\s*\(L\d{2}\b[^)]*\)", "", t)                       # "(L12 some)", "(L07 LOW)"
    t = re.sub(r"\bL(\d{2})\b", lambda m: LEVER_PLAIN.get("L" + m.group(1), m.group(0)).lower(), t)
    t = re.sub(r"\*\*|`", "", t).replace("\\|", "|")
    return re.sub(r"\s+", " ", t).strip()


def _short(t: str, n: int) -> str:
    t = t.strip()
    if len(t) <= n:
        return t
    cut = t[: n - 1].rsplit(" ", 1)[0].rstrip(",;:–- ")
    return cut + "…"


def _num(x) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _fmt(x: float | None) -> str:
    return "–" if x is None else f"{x:g}"


def _band(score: float | None) -> str:
    if score is None:
        return "none"
    return "weak" if score < 4 else "ok" if score < 6 else "good"


def _label(score: float | None) -> str:
    if score is None:
        return "Not scored"
    if score < 4:
        return "Needs a lot of work"
    if score < 6:
        return "Below similar brands"
    return "Good" if score < 8 else "Leading"


def _inr(x: float | None) -> str:
    if x is None:
        return "–"
    if x >= 1e5:
        return f"₹{x / 1e5:.1f}".rstrip("0").rstrip(".") + "L"
    if x >= 1e3:
        return f"₹{x / 1e3:.1f}".rstrip("0").rstrip(".") + "k"
    return f"₹{x:.0f}"


def _section(text: str, heading: str) -> str:
    """Body of the first markdown heading matching the regex `heading`, up to the next heading of the same or higher level."""
    m = re.search(rf"^(#+)\s*{heading}.*$", text, re.M | re.I)
    if not m:
        return ""
    level = len(m.group(1))
    rest = text[m.end():]
    end = re.search(rf"^#{{1,{level}}}\s", rest, re.M)
    return rest[: end.start()] if end else rest


def _bullets(body: str) -> list[tuple[str, str]]:
    """Top-level "- **title** rest" bullets (sub-bullets folded into rest) -> [(title, rest)]."""
    items, cur = [], None
    for ln in body.splitlines():
        if re.match(r"^[-*]\s+", ln):
            cur = [re.sub(r"^[-*]\s+", "", ln)]
            items.append(cur)
        elif cur is not None and ln.strip() and (ln.startswith((" ", "\t"))):
            cur.append(re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", ln.strip()))
        elif cur is not None and ln.strip() and not ln.startswith("#"):
            cur.append(ln.strip())
        elif ln.startswith("#"):
            cur = None
    out = []
    for parts in items:
        line = " ".join(parts)
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)", line)
        out.append((m.group(1), m.group(2)) if m else ("", line))
    return out


def _numbered(body: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^\s*\d+\.\s+(.+)$", body, re.M)]


def _col(head: list[str], *keys: str) -> int | None:
    h = [x.lower() for x in head]
    return next((i for i, x in enumerate(h) if any(k in x for k in keys)), None)


def _cell(row: list[str], i: int | None) -> str:
    return row[i].strip() if i is not None and i < len(row) else ""


def _image(p: Path) -> str | None:
    if not p.is_file() or p.stat().st_size > MAX_IMAGE:
        return None
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


# ---------- sections ----------

def _first_thing(final_md: str) -> str:
    lines, started = [], False
    for ln in final_md.splitlines():
        if ln.startswith(">"):
            started = True
            lines.append(ln.lstrip("> ").strip())
        elif started:
            break
    return _clean(" ".join(lines))


def _topics(glance: dict) -> list[dict]:
    out = []
    for t in glance.get("topics") or []:
        c, b = _num(t.get("client")), _num(t.get("best_score"))
        out.append({"topic": t.get("topic", ""), "help": TOPIC_HELP.get(t.get("topic", ""), ""),
                    "client": c, "client_txt": _fmt(c), "best": t.get("best"), "best_score": b, "best_txt": _fmt(b),
                    "band": _band(c), "label": _label(c), "why": _clean(t.get("why")),
                    "lead": c is not None and b is not None and c >= b})
    return out


def _master(plan_md: str) -> list[dict]:
    part = plan_md.split("## Master list", 1)[1] if "## Master list" in plan_md else plan_md
    rows = _md_table(part, "change to")
    if len(rows) < 2:
        return []
    h = rows[0]
    ix = {"area": _col(h, "area"), "element": _col(h, "element"), "now": _col(h, "score now", "score"),
          "best": _col(h, "best competitor"), "change": _col(h, "change to"), "group": _col(h, "group"),
          "effort": _col(h, "effort"), "impact": _col(h, "impact"), "owner": _col(h, "owner"), "week": _col(h, "week")}
    return [{k: _cell(r, i) for k, i in ix.items()} for r in rows[1:]]


def _bucket(week: str) -> int:
    m = re.search(r"\d+", week or "")
    if not m:
        return 2
    w = int(m.group())
    return 0 if w <= 1 else 1 if w <= 4 else 2


def _actions(raw: list[dict]) -> list[dict]:
    groups = [{"label": "This week", "items": []}, {"label": "Weeks 2–4", "items": []},
              {"label": "Week 5 onwards", "items": []}]
    for n, a in enumerate(raw, 1):
        change = _clean(a.get("change"))
        best = (a.get("best") or "").strip()
        m = re.match(r"(.+?)\s*\((\d+(?:\.\d+)?)\)\s*$", best)
        best_name, best_score = (m.group(1), m.group(2)) if m else (best, "")
        groups[_bucket(a.get("week", ""))]["items"].append({
            "n": n, "title": _clean(a.get("element")) or a.get("area", ""), "area": a.get("area", ""), "change": change,
            "short": _short(change, 140), "full": change if len(change) > 140 else "",
            "owner": a.get("owner", ""), "now": (a.get("now") or "").strip(), "best_name": best_name,
            "best_score": best_score, "group": GROUP_PLAIN.get((a.get("group") or "").strip().lower(), a.get("group", "")),
            "effort": EFFORT_PLAIN.get((a.get("effort") or "").strip().upper(), ""),
            "impact": IMPACT_PLAIN.get((a.get("impact") or "").strip().upper(), ""), "week": a.get("week", "")})
    return [g for g in groups if g["items"]]


def _worked(glance: dict) -> tuple[list[dict], list[dict]]:
    fit = []
    for w in glance.get("worked_fit") or []:
        how = _engine(w.get("engine"))
        if w.get("also"):
            how += f", plus {_engine(w['also'])}"
        fit.append({"brand": w.get("brand", ""), "how": how, "proof": _clean(w.get("proof")),
                    "why": _clean(w.get("why")), "lesson": _clean(w.get("lesson")),
                    "fits": "Yes" if w.get("fits") == "yes" else "Worth testing", "fit_class": w.get("fits") or "test"})
    other = [{"brand": w.get("brand", ""), "engine": _engine(w.get("engine")),
              "reason": NOT_FIT.get(w.get("engine") or "", "a different size or type of business")}
             for w in glance.get("worked_other") or []]
    return fit, other


def _brands(audit: Path, scorecard: dict, glance: dict) -> list[dict]:
    comp = _json(audit / "competitors.json").get("competitors") or []
    names = {c.get("slug"): c.get("name") or c.get("slug") for c in comp if c.get("slug")}
    order = [b.get("slug") for b in scorecard.get("brands") or [] if b.get("slug")]
    for b in scorecard.get("brands") or []:
        names.setdefault(b.get("slug"), b.get("name"))
    order += [s for s in names if s not in order]
    client_name = glance.get("name") or "You"
    out = [{"slug": "_client", "name": client_name, "client": True}]
    out += [{"slug": s, "name": names.get(s) or s, "client": False} for s in order if s != "_client"]
    return out


def _presence(audit: Path, brands: list[dict]) -> dict:
    maps = {}
    for b in brands:
        items = _json(audit / "research" / b["slug"] / "presence.json").get("items") or []
        if items:
            maps[b["slug"]] = {i.get("channel"): i for i in items if i.get("channel")}
    if not maps:
        return {}
    cols = [b for b in brands if b["slug"] in maps]
    channels: dict[str, str] = {}
    for m in maps.values():
        for ch, it in m.items():
            channels.setdefault(ch, it.get("group") or "other")
    used = [ch for ch in channels if any(m.get(ch, {}).get("present") == "yes" for m in maps.values())]
    count = {ch: sum(m.get(ch, {}).get("present") == "yes" for m in maps.values()) for ch in used}
    used.sort(key=lambda ch: (GROUP_ORDER.index(channels[ch]) if channels[ch] in GROUP_ORDER else len(GROUP_ORDER), -count[ch]))
    mark = {"yes": "yes", "no": "no"}
    rows = []
    for ch in used:
        cells = []
        for b in cols:
            it = maps[b["slug"]].get(ch) or {}
            note = " · ".join(_clean(str(x)) for x in (it.get("size"), it.get("activity")) if x)
            cells.append({"mark": mark.get(it.get("present"), "unknown"), "note": _short(note, 200)})
        rows.append({"label": CHANNEL_PLAIN.get(ch, ch.replace("_", " ").capitalize()), "cells": cells,
                     "client_missing": bool(cols and cols[0]["client"] and cells[0]["mark"] == "no")})
    return {"brands": cols, "rows": rows}


def _keep_stop(plan_md: str, master: list[dict]) -> tuple[list[dict], list[dict]]:
    def items(heading: str) -> list[dict]:
        out = []
        for title, rest in _bullets(_section(plan_md, heading)):
            if "`" in title:      # technical cross-reference bullets, already covered elsewhere
                continue
            lever = re.match(r"\s*(L\d{2})\b", title)
            t = _clean(re.sub(r"^\s*L\d+\s+", "", title))
            t = re.sub(r":?\s*fit\s+\d+.*$", "", t, flags=re.I).rstrip(".: ")
            full = _clean(rest)
            if t or full:
                out.append({"title": t or _short(full, 140), "text": _short(full, 140) if t else "",
                            "full": full if t and len(full) > 140 else "", "lever": lever.group(1) if lever else ""})
        return out

    keep, stop = items(r"keep\b"), items(r"stop\b")
    if not keep or not stop:
        for want, lst in (("keep", keep), ("stop", stop)):
            if lst:
                continue
            for a in master:
                if (a.get("group") or "").strip().lower() == want:
                    lst.append({"title": _clean(a.get("element")), "text": _short(_clean(a.get("change")), 140),
                                "full": "", "lever": ""})
    return keep[:8], stop[:8]


def _plan(road_md: str) -> tuple[list[dict], list[dict], str]:
    phases = []
    for m in re.finditer(r"^(#+)\s*Days?\s*(\d+)\s*[–-]\s*(\d+)[^\n]*$", road_md, re.M | re.I):
        start, end = int(m.group(2)), int(m.group(3))
        body = _section(road_md[m.start():], re.escape(m.group(0).lstrip("#").strip()))
        goal = re.search(r"^\*{0,2}Goal:?\*{0,2}:?\s*(.+)$", body, re.M | re.I)
        rows = _md_table(body, "action")
        acts = []
        if len(rows) > 1:
            ia, il = _col(rows[0], "action"), _col(rows[0], "lever")
            for r in rows[1:6]:
                lever = re.sub(r"^L\d+\s+", "", _clean(_cell(r, il)))
                lever = re.sub(r"\s*\(.*$", "", lever)
                act = re.sub(r"\s*\([^()]*\)", "", _clean(_cell(r, ia)))
                parts = act.split(";")
                act = parts[0]
                for more in parts[1:]:
                    if len(act) >= 50:
                        break
                    act += ";" + more
                acts.append({"lever": lever, "text": _short(act, 130)})
        else:
            acts = [{"lever": "", "text": _short(_clean(t + " " + r), 130)} for t, r in _bullets(body)[:5]]
        label = "First 30 days" if start <= 1 else f"Days {start}–{end}"
        phases.append({"label": label, "goal": _short(_clean(goal.group(1)), 220) if goal else "", "actions": acts})

    kpis = []
    body = _section(road_md, r"kpi") or road_md
    rows = _md_table(body, "baseline") or _md_table(body, "kpi")
    if len(rows) > 1:
        h = rows[0]
        ik, it = _col(h, "kpi", "metric"), _col(h, "baseline", "today", "now")
        i90 = next((i for i in range(len(h) - 1, -1, -1) if "90" in h[i]), None)
        if i90 is None:
            i90 = _col(h, "target")
        for r in rows[1:]:
            name = _clean(_cell(r, ik))
            today = _clean(_cell(r, it))
            if "__" in today or not today:
                today = "Measure in week 1"
            kpis.append({"kpi": _short(re.sub(r"\s*\([^)]*\)", "", name), 80), "full": name, "today": _short(today, 60),
                         "day90": _short(_clean(_cell(r, i90)), 60)})

    total = ""
    rows = _md_table(_section(road_md, r"budget") or "", "month 1")
    for r in rows[1:]:
        if r and "total" in r[0].lower():
            months = [re.sub(r"\s*\(.*", "", _clean(c)) for c in r[1:4] if c.strip()]
            total = " · ".join(f"month {i}: {m}" for i, m in enumerate(months, 1))
    return phases, kpis, total


def _budget(computed: dict, plan_total: str) -> dict:
    scen = [s for s in computed.get("budget_scenarios") or [] if s.get("lines")]
    if not scen:
        return {"plan_total": plan_total} if plan_total else {}
    names: dict[str, str] = {}
    for s in scen:
        for ln in s["lines"]:
            names.setdefault(ln.get("id") or ln.get("name"), LEVER_PLAIN.get(ln.get("id"), ln.get("name") or ""))
    first = {ln.get("id") or ln.get("name"): ln.get("amount") or 0 for ln in scen[0]["lines"]}
    rows = [{"name": names[k], "amounts": [
        _inr(next((ln.get("amount") for ln in s["lines"] if (ln.get("id") or ln.get("name")) == k), None)) for s in scen]}
        for k in sorted(names, key=lambda k: -(first.get(k) or 0))]
    rows.append({"name": "Kept aside for tests", "amounts": [_inr(s.get("reserve")) for s in scen], "muted": True})
    given = _num(computed.get("monthly_budget_inr"))
    return {"heads": [f"{_inr(s.get('monthly_budget'))} a month" for s in scen], "rows": rows,
            "given": _inr(given) if given else "", "plan_total": plan_total}


def _evidence(check_md: str, road_md: str) -> dict:
    m = re.search(r"verdict:?\**\s*:?\s*\**\s*(ready with caveats|not ready|ready)", check_md, re.I)
    verdict = m.group(1).capitalize() if m else ""
    plain = VERDICT_PLAIN.get(verdict.lower(), "") if verdict else ""
    confirm = []
    for item in _numbered(_section(road_md, r"confirm with client")) or _numbered(_section(check_md, r"confirm with client")):
        item = _clean(item)
        head, _, rest = item.partition(":")
        if rest and len(head) < 60:
            confirm.append({"title": head, "text": _short(rest.strip(), 150)})
        else:
            confirm.append({"title": "", "text": _short(item, 140)})
    weakest = []
    for item in _numbered(_section(check_md, r"weakest assumptions"))[:3]:
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)", item)
        title, rest = (m.group(1), m.group(2)) if m else ("", item)
        check = re.search(r"(Week \d+:.*)", rest)
        weakest.append({"title": _short(_clean(title), 200), "check": _short(_clean(check.group(1)), 200) if check else ""})
    if not (verdict or confirm or weakest):
        return {}
    return {"verdict": verdict, "plain": plain, "band": {"Ready": "good", "Not ready": "weak"}.get(verdict, "ok"),
            "confirm": confirm[:10], "weakest": weakest}


def _date(audit: Path, meta: dict) -> str:
    for raw in (meta.get("created_at"), (meta.get("audit_id") or audit.name)[:10]):
        try:
            return datetime.fromisoformat(str(raw)[:10]).strftime("%d %B %Y").lstrip("0")
        except (TypeError, ValueError):
            continue
    return datetime.now().strftime("%d %B %Y").lstrip("0")


# ---------- levers, "not for this brand", topic cards ----------

VERDICT = {"HIGH": ("Focus", "good", "worth real time and money now"),
           "MEDIUM": ("Test", "ok", "try it small and keep it only if the numbers work"),
           "LOW": ("Skip", "skip", "not worth your money for now")}
# topic -> (master-list areas, levers) used for the "Do" and "Skip" lines on each score card
TOPIC_LINK = {
    "Brand & look": ({"brand"}, ["L17", "L04", "L05"]), "Website": ({"website"}, ["L16"]),
    "Offer & proof": ({"offer", "proof"}, ["L15"]), "SEO & Google search": ({"seo", "google"}, ["L10"]),
    "Reviews & reputation": ({"reputation"}, ["L03"]),
    "Social media": ({"linkedin", "social", "youtube", "content"}, ["L06", "L07"]),
    "Paid ads": ({"paid", "tracking"}, ["L08", "L09"]), "Creators & UGC": ({"creators"}, ["L01", "L02"]),
    "Marketplaces & directories": ({"directories"}, ["L11"]),
    "Retention & partnerships": ({"retention", "partners", "community"}, ["L12", "L13", "L14"]),
}


def _levers(audit: Path) -> dict[str, dict]:
    raw = {s.get("id"): s for s in _json(audit / "09-strategy-scores.json").get("strategies") or [] if isinstance(s, dict)}
    out = {}
    for lv in _json(audit / "09-strategy-scores.computed.json").get("levers") or []:
        lid = lv.get("id")
        src = raw.get(lid) or {}
        reason = _clean(lv.get("reason") or src.get("reason"))
        first = _clean(((lv.get("first_actions") or src.get("first_actions") or [""])[0]))
        out[lid] = {"id": lid, "name": LEVER_PLAIN.get(lid, lv.get("name") or lid), "fit": _num(lv.get("fit")),
                    "priority": (lv.get("priority") or "").upper(), "reason": reason, "first": first}
    return out


def _verdict(lever: dict | None) -> dict:
    if not lever or lever["priority"] not in VERDICT:
        return {}
    label, band, means = VERDICT[lever["priority"]]
    return {"label": label, "band": band, "means": means, "lever": lever["name"], "fit": _fmt(lever["fit"]),
            "short": _short(lever["reason"], 140), "full": lever["reason"] if len(lever["reason"]) > 140 else ""}


def _not_for_you(levers: dict, stop: list[dict]) -> list[dict]:
    by_lever = {s["lever"]: s for s in stop if s.get("lever")}
    out = []
    for lv in levers.values():
        if lv["priority"] != "LOW":
            continue
        s = by_lever.get(lv["id"])
        why = s["text"] if s else _short(lv["reason"], 140)
        full = (s.get("full") if s else (lv["reason"] if len(lv["reason"]) > 140 else "")) or ""
        out.append({"title": lv["name"], "fit": _fmt(lv["fit"]), "why": why, "full": full})
    out += [{"title": s["title"], "fit": "", "why": s["text"], "full": s.get("full", "")}
            for s in stop if not s.get("lever") or s["lever"] not in levers]
    return out


def _topic_cards(topics: list[dict], master: list[dict], levers: dict) -> list[dict]:
    for t in topics:
        areas, ids = TOPIC_LINK.get(t["topic"], (set(), []))
        do = next((a for a in master if a["area"].lower() in areas and a["group"].lower() not in ("stop", "keep")), None)
        t["do"] = f"{_clean(do['element'])}: {_short(_clean(do['change']), 110)}" if do else ""
        low = next((levers[i] for i in ids if i in levers and levers[i]["priority"] == "LOW"), None)
        stop = next((a for a in master if a["area"].lower() in areas and a["group"].lower() == "stop"), None)
        if low:
            t["skip"] = _short(low["first"], 110) if re.match(r"(do not|don't|stop|skip)", low["first"], re.I) else low["name"]
        else:
            t["skip"] = f"{_clean(stop['element'])}: {_short(_clean(stop['change']), 100)}" if stop else ""
    return topics


# ---------- channel tabs ----------

MISSING = {"", "–", "-", "—", "not read", "n/a", "none linked", "not counted"}
GENERIC = {"the", "and", "data", "systems", "services", "digital", "technologies", "technology", "computers", "business",
           "india", "tele", "tata", "network", "solutions", "limited", "ltd", "pvt", "bangalore", "bengaluru", "deep", "dive",
           "client", "group", "you"}


def _dig(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _n(x) -> str:
    """A number from a JSON file, formatted; never invents one."""
    if x is None or x == "":
        return ""
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, (int, float)):
        if float(x).is_integer():
            return f"{int(x):,}"
        return f"{x:.2g}" if abs(x) < 1 else f"{x:,.1f}".rstrip("0").rstrip(".")
    return _clean(str(x))


def _unit(v: str, unit: str) -> str:
    return v + unit if v else ""


def _pct(share) -> str:
    return f"{share * 100:.0f}%" if isinstance(share, (int, float)) else ""


def _top(mix) -> str:
    if not isinstance(mix, dict) or not mix:
        return ""
    k = max(mix, key=lambda x: mix[x] or 0)
    return f"{k} ({mix[k]})"


def _to_num(s: str) -> float | None:
    m = re.search(r"(\d[\d,]*\.?\d*)\s*([kKmM])?\b", s or "")
    if not m:
        return None
    v = float(m.group(1).replace(",", ""))
    return v * {"k": 1e3, "m": 1e6}.get((m.group(2) or "").lower(), 1)


def _tok(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) >= 3 and w not in GENERIC}


def _same_brand(cell: str, brand: dict) -> bool:
    c = cell.lower()
    if brand["client"] and "client" in c:
        return True
    words = re.findall(r"[a-z0-9]+", c)
    acro = "".join(w[0] for w in re.findall(r"[A-Za-z]+", brand["name"]) if w[0].isupper()).lower()
    return brand["name"].lower() in c or bool(_tok(brand["name"]) & _tok(cell)) or (len(acro) >= 3 and acro in words)


def _wtc(text: str) -> list[dict]:
    """Rows of a stage file's "What to change for the client" table."""
    part = text.split("What to change for the client", 1)[1] if "What to change for the client" in text else ""
    rows = _md_table(part, "change to")
    if len(rows) < 2:
        return []
    h = rows[0]
    ix = {"element": _col(h, "element"), "today": _col(h, "client today"), "score": _col(h, "score"),
          "best": _col(h, "best competitor"), "change": _col(h, "change to"), "why": _col(h, "why")}
    return [{k: _clean(_cell(r, i)) for k, i in ix.items()} for r in rows[1:]]


def _points(body: str, limit: int = 5) -> list[dict]:
    """Top-level list items ("1. **Title.** text" or "- **Title** text") with their first link."""
    items, cur = [], None
    for ln in body.splitlines():
        if re.match(r"^(\d+\.|[-*])\s+", ln):
            cur = [re.sub(r"^(\d+\.|[-*])\s+", "", ln)]
            items.append(cur)
        elif cur is not None and ln.startswith((" ", "\t")) and ln.strip():
            cur.append(re.sub(r"^\s*(\d+\.|[-*])\s+", "", ln.strip()))
        elif not ln.strip() or ln.startswith("#"):
            cur = None if ln.startswith("#") else cur
    out = []
    for parts in items:
        raw = " ".join(parts)
        url = re.search(r"https?://[^\s,;)]+", raw)
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)", raw)
        title, rest = (m.group(1), m.group(2)) if m else ("", raw)
        text = _clean(rest)
        out.append({"title": _clean(title).rstrip("."), "text": _short(text, 140), "full": text if len(text) > 140 else "",
                    "url": url.group(0) if url else ""})
    return out[:limit]


class _Ctx:
    """Reads and caches audit files for the channel tabs."""

    def __init__(self, audit: Path, brands: list[dict], scorecard: dict, master: list[dict], stop: list[dict], levers: dict):
        self.audit, self.brands, self.scorecard = audit, brands, scorecard
        self.master, self.stop, self.levers = master, stop, levers
        self._files: dict = {}
        self.exclude = set(scorecard.get("benchmark_excludes") or [])

    def r(self, slug: str, name: str) -> dict:
        key = (slug, name)
        if key not in self._files:
            self._files[key] = _json(self.audit / "research" / slug / name)
        return self._files[key]

    def md(self, name: str) -> str:
        if name not in self._files:
            self._files[name] = _text(self.audit / name)
        return self._files[name]

    def table(self, name: str, must: str) -> list[list[str]]:
        key = (name, "table", must)
        if key not in self._files:
            self._files[key] = _md_table(self.md(name), must)
        return self._files[key]

    def presence(self, slug: str, channel: str) -> dict:
        items = self.r(slug, "presence.json").get("items") or []
        return next((i for i in items if i.get("channel") == channel), {})


def _md_value(ctx: _Ctx, md: tuple, brand: dict) -> str:
    name, must, head = md
    rows = ctx.table(name, must)
    if len(rows) < 2:
        return ""
    h = [x.lower() for x in rows[0]]
    if head.startswith("="):
        i = h.index(head[1:]) if head[1:] in h else None
    else:
        i = _col(rows[0], head)
    row = next((r for r in rows[1:] if r and _same_brand(_clean(r[0]), brand)), None)
    v = _clean(_cell(row, i)) if row else ""
    return "" if v.lower() in MISSING else v


def _safe_url(u) -> str:
    """Only web links go into href attributes."""
    return u if isinstance(u, str) and re.match(r"^https?://", u) else ""


def _ig_top_post(ig: dict) -> str:
    posts = [p for p in ig.get("posts") or [] if isinstance(p.get("likes"), int)]
    if not posts:
        return ""
    p = max(posts, key=lambda x: x["likes"])
    return f"{p.get('type') or 'post'} with {p['likes']:,} likes"


def _li(ctx, slug, field):
    return ctx.presence(slug, "linkedin").get(field)


# (key, label, help, md source (file, table must-have, header keyword; "=" means exact), JSON fallback)
SOCIAL = ("04-social-media-analysis.md", "ig followers")
LINKEDIN = ("04-social-media-analysis.md", "employees")
PAID = ("05-performance-marketing.md", "active meta ads")
SEARCH = ("05b-search-and-seo.md", "on-page")
CHANNELS = [
    {"id": "instagram", "title": "Instagram", "levers": ["L07", "L01"], "rows": ["instagram"], "presence": ["instagram"],
     "help": "Instagram is a photo and short-video app. Brands use it to show their work and stay in front of buyers.",
     "cols": [
         ("followers", "Followers", "people who follow the account", SOCIAL + ("ig followers",),
          lambda c, s: _n(_dig(c.r(s, "meta-insights.json"), "organic_instagram", "instagram_followers")
                          or _dig(c.r(s, "social-growth.json"), "followers"))),
         ("ppw", "Posts a week", "how often they post", SOCIAL + ("posts/week",),
          lambda c, s: _n(_dig(c.r(s, "social-growth.json"), "posts_per_week"))),
         ("reels", "Reels", "share of posts that are short videos (reels)", SOCIAL + ("reel share",),
          lambda c, s: _pct(_dig(c.r(s, "meta-insights.json"), "organic_instagram", "reel_share"))),
         ("er", "Engagement", "likes and comments as a share of followers", SOCIAL + ("=er",),
          lambda c, s: _unit(_n(_dig(c.r(s, "social-growth.json"), "engagement_rate_pct")), "%")),
         ("best", "Best post", "the post that did best", SOCIAL + ("breakout",),
          lambda c, s: _ig_top_post(c.r(s, "instagram.json"))),
         ("theme", "Main theme", "what they post most", SOCIAL + ("top theme",),
          lambda c, s: _top(_dig(c.r(s, "social-growth.json"), "theme_mix"))),
     ],
     "areas": set(), "keywords": ["instagram", "reel"], "wtc": ["04-social-media-analysis.md"], "wtc_all": False},
    {"id": "meta", "title": "Facebook & Meta ads", "levers": ["L08"], "rows": ["facebook", "meta_ads"],
     "presence": ["facebook", "meta_ads"],
     "help": "Meta owns Facebook and Instagram. Meta ads are paid posts shown on both; the Meta Ad Library lists every live ad.",
     "cols": [
         ("ads", "Active Meta ads", "ads running today in the Meta Ad Library", PAID + ("active meta ads",),
          lambda c, s: _n(_dig(c.r(s, "ads-meta.summary.json"), "total_active"))),
         ("long", "Running 30+ days", "ads kept on for a month or more, usually because they work", PAID + ("long runners",),
          lambda c, s: _n(_dig(c.r(s, "ads-meta.summary.json"), "long_runners"))),
         ("new", "New in 30 days", "ads started in the last month", PAID + ("new in 30",),
          lambda c, s: _n(_dig(c.r(s, "ads-meta.summary.json"), "new_last_n_days"))),
         ("fb", "Facebook followers", "people who follow the Facebook page", SOCIAL + ("fb followers",),
          lambda c, s: _n(_dig(c.r(s, "meta-insights.json"), "facebook", "followers")
                          or _dig(c.r(s, "meta-insights.json"), "facebook", "likes"))),
         ("place", "FB+IG / IG / FB", "where the ads are shown: both apps, Instagram only, Facebook only", PAID + ("fb+ig",),
          lambda c, s: " / ".join(_n(v) for v in (_dig(c.r(s, "ads-meta.summary.json"), "placement_mix") or {}).values())),
         ("format", "Main format", "image, video or carousel", PAID + ("main format",),
          lambda c, s: _top(_dig(c.r(s, "ads-meta.summary.json"), "format_mix"))),
         ("cta", "Main button", "the button on the ad", PAID + ("main cta",),
          lambda c, s: _top(_dig(c.r(s, "ads-meta.summary.json"), "cta_mix"))),
     ],
     "areas": set(), "keywords": ["meta ad", "meta pixel", "pixel", "facebook", "click-to-whatsapp"],
     "wtc": ["05-performance-marketing.md", "04-social-media-analysis.md"],
     "wtc_all": False},
    {"id": "google-ads", "title": "Google Ads", "levers": ["L09"], "rows": ["google_ads"], "presence": ["google_ads"],
     "help": "Google Ads are the paid results at the top of Google. "
             "Google's Ads Transparency Center lists every advertiser's ads.",
     "cols": [
         ("gads", "Google ads found", "ads listed in the Ads Transparency Center (India)", PAID + ("google ads",),
          lambda c, s: _n(_dig(c.r(s, "ads-google.summary.json"), "total_active"))),
         ("formats", "Formats seen", "text, image or video ads", None,
          lambda c, s: ", ".join(c.r(s, "ads-google.json").get("formats_seen") or [])),
         ("group", "Type of rival", "direct = same buyers and city", PAID + ("=group",), lambda c, s: ""),
     ],
     "areas": set(), "keywords": ["google search", "google ads", "landing page", "search campaign", "test budget"],
     "wtc": ["05-performance-marketing.md"], "wtc_all": False},
    {"id": "search", "title": "Google search & SEO", "levers": ["L10", "L03"], "rows": ["seo", "google_presence", "reputation"],
     "presence": [],
     "help": "SEO means getting found on Google without paying. It also covers your Google Maps listing and its reviews.",
     "cols": [
         ("onpage", "On-page score", "a 0–100 check of page titles, headings and descriptions", SEARCH + ("on-page",),
          lambda c, s: _n(_dig(c.r(s, "seo.json"), "onpage_score"))),
         ("top10", "Category searches in top 10", "how many of 10 common buyer searches show the brand",
          SEARCH + ("category top",),
          lambda c, s: ""),
         ("rating", "Rating (reviews)", "star rating and number of reviews", SEARCH + ("rating",),
          lambda c, s: _n(c.presence(s, "google_reviews").get("size"))),
         ("blog", "Blog posts / newest", "articles that bring in search visits", SEARCH + ("blog",),
          lambda c, s: _n(_dig(c.r(s, "seo.json"), "blog_posts"))),
         ("lcp", "Mobile load", "seconds until the main part of the page shows on a phone", SEARCH + ("lcp",),
          lambda c, s: _unit(_n(_dig(c.r(s, "brand-identity.json"), "mobile_lcp_seconds")), " s")),
         ("complaint", "Top complaint", "the most common complaint in reviews", SEARCH + ("complaint",), lambda c, s: ""),
     ],
     "areas": {"seo", "google", "reputation", "directories"}, "keywords": ["seo", "google business", "google review", "schema"],
     "wtc": ["05b-search-and-seo.md"], "wtc_all": True},
    {"id": "linkedin", "title": "LinkedIn", "levers": ["L06", "L15"], "rows": ["linkedin"], "presence": ["linkedin"],
     "help": "LinkedIn is the work social network. Business buyers check suppliers and their people there.",
     "cols": [
         ("followers", "Followers", "people who follow the company page", LINKEDIN + ("=followers",),
          lambda c, s: _n(_li(c, s, "size"))),
         ("employees", "Employees", "staff listed on LinkedIn", LINKEDIN + ("employees",), lambda c, s: ""),
         ("cadence", "How often they post", "posting rhythm seen", LINKEDIN + ("cadence",),
          lambda c, s: _n(_li(c, s, "activity"))),
         ("what", "What they post", "the main kinds of posts", LINKEDIN + ("what they post",), lambda c, s: ""),
         ("best", "Best post (reactions)", "reactions on their best recent post", LINKEDIN + ("best post",), lambda c, s: ""),
         ("score", "Audit score /10", "the audit's 0–10 rating of the page", LINKEDIN + ("=score",), lambda c, s: ""),
     ],
     "areas": {"linkedin"}, "keywords": ["linkedin"], "wtc": ["04-social-media-analysis.md"], "wtc_all": False},
]
TILE_SKIP = {"theme", "group", "complaint", "what"}


def _cell_value(ctx: _Ctx, col: tuple, brand: dict) -> str:
    _, _, _, md, js = col
    v = _md_value(ctx, md, brand) if md else ""
    if not v:
        try:
            v = js(ctx, brand["slug"]) or ""
        except (TypeError, ValueError, AttributeError):
            v = ""
    return _short(v, 70) if v.lower() not in MISSING else ""


def _channel_table(ctx: _Ctx, spec: dict) -> dict:
    cols = spec["cols"]
    rows = []
    for b in ctx.brands:
        cells = [_cell_value(ctx, c, b) for c in cols]
        if b["client"] or any(cells):
            rows.append({"name": b["name"] + (" (you)" if b["client"] else ""), "client": b["client"], "slug": b["slug"],
                         "fits": b["slug"] not in ctx.exclude, "cells": [x or "–" for x in cells], "raw": cells})
    rows.sort(key=lambda r: -(_to_num(r["raw"][0]) if _to_num(r["raw"][0]) is not None else -1))

    def isnum(v: str) -> bool:
        return bool(re.match(r"^[~≥≤<>+]?\s*[\d₹]", v))

    numeric = [sum(isnum(r["raw"][i]) for r in rows) * 2 >= max(1, sum(bool(r["raw"][i]) for r in rows))
               for i in range(len(cols))]
    return {"cols": [{"label": c[1], "help": c[2], "num": numeric[i]} for i, c in enumerate(cols)], "rows": rows}


def _todo(ctx: _Ctx, spec: dict) -> list[dict]:
    kws = spec["keywords"]
    out, seen = [], set()

    def hit(*texts: str) -> bool:
        t = " ".join(texts).lower()
        return any(k in t for k in kws)

    rows = [a for a in ctx.master if a["group"].lower() not in ("keep", "stop")]
    picked = [a for a in rows if a["area"].lower() in spec["areas"] or hit(a["area"], a["element"])]
    if len(picked) < 3:
        picked += [a for a in rows if a not in picked and hit(a["change"])][: 3 - len(picked)]
    for a in picked:
        title, change = _clean(a["element"]), _clean(a["change"])
        seen.add(title.lower()[:14])
        meta = (f"now {a['now']}/10" if a["now"] else "", f"week {a['week']}" if a["week"] else "", a["owner"])
        out.append({"title": title, "short": _short(change, 140), "full": change if len(change) > 140 else "",
                    "meta": " · ".join(x for x in meta if x)})
    for name in spec["wtc"]:
        for w in _wtc(ctx.md(name)):
            if not (spec["wtc_all"] or hit(w["element"], w["change"])) or w["element"].lower()[:14] in seen:
                continue
            seen.add(w["element"].lower()[:14])
            out.append({"title": w["element"], "short": _short(w["change"], 140),
                        "full": w["change"] if len(w["change"]) > 140 else "",
                        "meta": f"now {w['score']}/10" if re.match(r"^\d", w["score"]) else ""})
    return out[:10]


def _dont(ctx: _Ctx, spec: dict) -> list[dict]:
    kws = spec["keywords"]
    out = []
    for s in ctx.stop:
        if any(k in s["title"].lower() for k in kws) or s.get("lever") in spec["levers"]:
            out.append({"title": s["title"], "text": s["text"], "full": s.get("full", "")})
    named = {s.get("lever") for s in ctx.stop}
    for lid in spec["levers"]:
        lv = ctx.levers.get(lid)
        if lv and lv["priority"] == "LOW" and lid not in named:
            out.append({"title": f"{lv['name']} (fit {_fmt(lv['fit'])}/100)", "text": _short(lv["reason"], 140),
                        "full": lv["reason"] if len(lv["reason"]) > 140 else ""})
    for a in ctx.master:
        if a["group"].lower() == "stop" and any(k in a["element"].lower() for k in kws):
            out.append({"title": _clean(a["element"]), "text": _short(_clean(a["change"]), 140), "full": ""})
    return out[:6]


def _works(ctx: _Ctx, spec: dict) -> list[dict]:
    """Best posts, ads, pages and patterns from the other brands, with their numbers."""
    out = []
    others = [b for b in ctx.brands if not b["client"]]
    cid = spec["id"]
    if cid == "instagram":
        posts = []
        for b in others:
            for p in ctx.r(b["slug"], "instagram.json").get("posts") or []:
                if isinstance(p.get("likes"), int):
                    posts.append((p["likes"], b["name"], p))
        for likes, name, p in sorted(posts, key=lambda x: -x[0])[:5]:
            txt = _clean(p.get("hook") or p.get("caption") or "")
            meta = " · ".join(x for x in (f"{likes:,} likes", f"{p['comments']:,} comments" if isinstance(p.get("comments"), int)
                                          else "", p.get("type") or "", p.get("date") or "") if x)
            out.append({"title": name, "text": _short(txt, 140) or "(no caption)", "meta": meta, "url": _safe_url(p.get("url"))})
        out += [p for p in _points(_section(ctx.md("04-social-media-analysis.md"), r"\d*\.?\s*What content wins"), 8)
                if "instagram" in (p["title"] + p["text"] + p["full"]).lower()][:2]
    elif cid == "meta":
        ads = []
        for b in others:
            for a in _dig(ctx.r(b["slug"], "ads-meta.summary.json"), "top_long_runners") or []:
                if isinstance(a.get("days"), (int, float)):
                    ads.append((a["days"], b["name"], a))
        seen: set = set()
        for days, name, a in sorted(ads, key=lambda x: -x[0]):
            if (name, a.get("headline")) in seen or len(seen) >= 5:
                continue
            seen.add((name, a.get("headline")))
            parts = (f"running {int(days)} days", a.get("format") or "", f"button: {a['cta']}" if a.get("cta") else "",
                     " + ".join(a.get("platforms") or []))
            meta = " · ".join(x for x in parts if x)
            url = f"https://www.facebook.com/ads/library/?id={a['id']}" if str(a.get("id") or "").isdigit() else ""
            out.append({"title": f"{name}: {_clean(a.get('headline') or '')}".rstrip(": "),
                        "text": _short(_clean(a.get("text") or ""), 140), "meta": meta, "url": url})
        out += _points(_section(ctx.md("05-performance-marketing.md"), r"\d*\.?\s*Winning creative"), 3)
    elif cid == "google-ads":
        rows = ctx.table("05-performance-marketing.md", "landing page")
        if len(rows) > 1:
            h = rows[0]
            for r in rows[1:]:
                b = _clean(_cell(r, 0))
                if any(_same_brand(b, x) for x in ctx.brands if x["client"]):
                    continue
                out.append({"title": f"{b}: {_clean(_cell(r, _col(h, 'landing')))}",
                            "text": _short("Offer: " + _clean(_cell(r, _col(h, "offer")))
                                           + ". Proof: " + _clean(_cell(r, _col(h, "proof")))
                                           + ". Button: " + _clean(_cell(r, _col(h, "form"))), 140),
                            "meta": ("Weak spot: " + _clean(_cell(r, _col(h, "weakness"))))
                            if _clean(_cell(r, _col(h, "weakness"))) not in MISSING else "",
                            "url": ""})
        for b in others:
            g = ctx.r(b["slug"], "ads-google.json")
            note = next((x for x in g.get("notes") or [] if "sample" in x.lower()), "")
            if g.get("total_active") and note:
                out.append({"title": f"{b['name']}: {_n(g['total_active'])} Google ads", "text": _short(_clean(note), 140),
                            "meta": ", ".join(g.get("formats_seen") or []), "url": g.get("url") or ""})
    elif cid == "search":
        out += _points(_section(ctx.md("05b-search-and-seo.md"), r"Search-led brands"), 4)
        rows = ctx.table("05b-search-and-seo.md", "local pack")
        if len(rows) > 1:
            h = rows[0]
            for r in rows[1:6]:
                out.append({"title": "Search: " + _clean(_cell(r, _col(h, "search"))),
                            "text": "Top 3 on Google Maps: " + _short(_clean(_cell(r, _col(h, "local pack"))), 120),
                            "meta": "You: " + _clean(_cell(r, _col(h, "client"))), "url": ""})
    elif cid == "linkedin":
        out += [p for p in _points(_section(ctx.md("04-social-media-analysis.md"), r"\d*\.?\s*What content wins"), 8)
                if "instagram" not in p["title"].lower()][:4]
        rows = ctx.table(*LINKEDIN)
        if len(rows) > 1:
            h = rows[0]
            for r in rows[1:5]:
                out.append({"title": _clean(r[0]), "text": "Best post: " + _clean(_cell(r, _col(h, "best post"))),
                            "meta": _clean(_cell(r, _col(h, "what they post"))), "url": ""})
    return out


def _channel(ctx: _Ctx, spec: dict) -> dict:
    table = _channel_table(ctx, spec)
    client = next((r for r in table["rows"] if r["client"]), None)
    tiles = [{"label": c["label"], "help": c["help"], "value": client["raw"][i] if client else ""}
             for i, c in enumerate(table["cols"]) if spec["cols"][i][0] not in TILE_SKIP] if client else []
    tiles = [t for t in tiles if t["value"]] or []
    statuses = [ctx.presence("_client", ch) for ch in spec["presence"]]
    absent = bool(spec["presence"]) and all(s.get("present") != "yes" for s in statuses)
    notes = [_clean(" ".join(str(x) for x in (s.get("size"), s.get("activity")) if x)) for s in statuses]
    if absent:
        tiles = [t for t in tiles if _to_num(t["value"]) is not None]
    if "facebook" in spec["presence"]:
        fb = ctx.r("_client", "facebook.json")
        if fb.get("available") is False and fb.get("error"):
            notes.append("Facebook page: " + _clean(fb["error"]))
    rows = {r.get("id"): r for r in ctx.scorecard.get("rows") or []}
    names = {b["slug"]: b["name"] for b in ctx.brands}
    scores = []
    for rid in spec["rows"]:
        row = rows.get(rid)
        if not row:
            continue
        cells = row.get("cells") or {}
        c, best = cells.get("_client") or {}, row.get("best")
        reason = _clean(c.get("reason"))
        best_reason = _clean((cells.get(best) or {}).get("reason")) if best else ""
        scores.append({"name": row.get("name") or rid, "client": _fmt(_num(c.get("score"))), "band": _band(_num(c.get("score"))),
                       "best": names.get(best, best) or "–", "best_score": _fmt(_num(row.get("best_score"))),
                       "reason": _short(reason, 140), "reason_full": reason if len(reason) > 140 else "",
                       "best_reason": _short(best_reason, 140)})
    fit_rows = [r for r in table["rows"] if not r["client"] and r["fits"] and _to_num(r["raw"][0]) is not None]
    leader = max(fit_rows, key=lambda r: _to_num(r["raw"][0])) if fit_rows else None
    lever = next((ctx.levers[i] for i in spec["levers"] if i in ctx.levers), None)
    others = [ctx.levers[i] for i in spec["levers"][1:] if i in ctx.levers and ctx.levers[i]["priority"] in VERDICT]
    related = [{"name": lv["name"], "verdict": VERDICT[lv["priority"]][0], "fit": _fmt(lv["fit"])} for lv in others]
    files = sorted({c[3][0] for c in spec["cols"] if c[3]} | set(spec["wtc"]))
    return {"id": spec["id"], "title": spec["title"], "help": spec["help"], "verdict": _verdict(lever), "related": related,
            "absent": absent, "notes": [n for n in notes if n], "tiles": tiles, "scores": scores, "table": table,
            "leader": {"name": leader["name"], "value": leader["raw"][0],
                       "label": table["cols"][0]["label"].lower()} if leader else {},
            "works": _works(ctx, spec), "todo": _todo(ctx, spec), "dont": _dont(ctx, spec),
            "sources": files + ["08b-channel-scorecard.json", "09-strategy-scores.computed.json", "09b-action-plan.md",
                                "research/<brand>/ (presence, meta-insights, social-growth, instagram, ads-*.summary, seo)"]}


# ---------- look and feel ----------

def _look(ctx: _Ctx) -> dict:
    rows = {r.get("id"): r for r in ctx.scorecard.get("rows") or []}

    def score(slug: str, row: str) -> float | None:
        return _num(((rows.get(row) or {}).get("cells") or {}).get(slug, {}).get("score"))

    pool = [b for b in ctx.brands if not b["client"] and b["slug"] not in ctx.exclude and ctx.r(b["slug"], "brand-identity.json")]
    pool.sort(key=lambda b: (-(score(b["slug"], "brand_identity") or -1), -(score(b["slug"], "website_experience") or -1)))
    picked = [b for b in ctx.brands if b["client"]] + pool[:2]
    cols = []
    for b in picked:
        bi = ctx.r(b["slug"], "brand-identity.json")
        if not bi and not b["client"]:
            continue
        fonts = [f for f in bi.get("fonts") or [] if f.get("family")]
        bs, ws = score(b["slug"], "brand_identity"), score(b["slug"], "website_experience")
        cols.append({
            "name": b["name"], "client": b["client"],
            "brand": _fmt(bs), "brand_band": _band(bs), "web": _fmt(ws), "web_band": _band(ws),
            "img": _image(ctx.audit / "research" / b["slug"] / "brand-mobile.jpg"),
            "facts": [
                ("Fonts", f"{len(fonts)}: " + ", ".join(f"{f['family']} ({f.get('elements', '?')})" for f in fonts[:5])
                 if fonts else ""),
                ("Headline font", _n(bi.get("heading_font"))),
                ("Headlines", _short(" · ".join(_clean(h) for h in (bi.get("headlines") or [])[:3]), 120)),
                ("Mobile load (LCP)", _unit(_n(bi.get("mobile_lcp_seconds")), " s")),
                ("Full load time", _unit(_n(bi.get("mobile_load_seconds")), " s")),
                ("Page weight", _unit(_n(bi.get("page_weight_kb")), " KB")),
                ("Files loaded", _n(bi.get("requests"))),
                ("Popups on load", _n(bi.get("popups_on_load"))),
                ("Buttons and links", _short(" · ".join(_clean(x) for x in (bi.get("ctas") or [])[:4]), 110)),
            ],
            "palette": [{"hex": p.get("hex"), "share": _pct(p.get("share"))} for p in bi.get("palette") or []
                        if re.match(r"^#[0-9a-fA-F]{3,8}$", str(p.get("hex") or ""))][:6],
            "logo": _safe_url(bi.get("logo_url")),
        })
    if not any(c["img"] or c["palette"] or any(v for _, v in c["facts"]) for c in cols):
        return {}
    labels = [f[0] for f in cols[0]["facts"]]
    facts = [{"label": lab, "values": [c["facts"][i][1] or "–" for c in cols]} for i, lab in enumerate(labels)
             if any(c["facts"][i][1] for c in cols)]
    text = ctx.md("04b-brand-and-website.md")
    return {"cols": cols, "facts": facts,
            "changes": [{"title": w["element"], "today": _short(w["today"], 110), "score": w["score"],
                         "change": _short(w["change"], 140), "full": w["change"] if len(w["change"]) > 140 else "",
                         "best": _short(w["best"], 120)} for w in _wtc(text)],
            "best_do": _points(_section(text, r"What the best do"), 5),
            "targets": _points(_section(text, r"Fix \(client\)"), 6),
            "keep": _points(_section(text, r"Keep \(client\)"), 5)}


# ---------- public ----------

TABS = [("overview", "Overview"), ("instagram", "Instagram"), ("meta", "Facebook & Meta ads"), ("google-ads", "Google Ads"),
        ("search", "Google search"), ("linkedin", "LinkedIn"), ("look", "Look & feel"), ("plan", "Plan")]


def build_dashboard_data(audit: Path) -> dict:
    audit = Path(audit)
    glance = _json(audit / "00-at-a-glance.json")
    meta = _json(audit / "audit.json")
    scorecard = _json(audit / "08b-channel-scorecard.json")
    plan_md = _text(audit / "09b-action-plan.md")
    road_md = _text(audit / "11-90-day-growth-roadmap.md")
    master = _master(plan_md)

    name = glance.get("name") or meta.get("brand_name") or (meta.get("brand_slug") or audit.parent.name).replace("-", " ").title()
    glance.setdefault("name", name)
    overall = _num(glance.get("overall"))
    brands = _brands(audit, scorecard, glance)
    exclude = set(scorecard.get("benchmark_excludes") or [])
    compared = len([b for b in scorecard.get("brands") or [] if b.get("slug") != "_client" and b.get("slug") not in exclude])
    fit, other = _worked(glance)
    keep, stop = _keep_stop(plan_md, master)
    levers = _levers(audit)
    phases, kpis, plan_total = _plan(road_md)
    actions = _actions(glance.get("actions") or master[:15])
    flat = [a for g in actions for a in g["items"]]
    first = _first_thing(_text(audit / "FINAL-brand-growth-audit.md"))
    first_short = re.split(r"(?<=[.!?])\s+", first, maxsplit=1)[0] if first else ""
    links = [{"href": f, "label": label} for f, label in (
        ("FINAL-brand-growth-audit.html", "Full report (web page)"), ("FINAL-brand-growth-audit.xlsx", "Full report (Excel)"),
        ("FINAL-brand-growth-audit.md", "Full report (text)")) if (audit / f).is_file()]
    ctx = _Ctx(audit, brands, scorecard, master, stop, levers)
    channels = []
    for spec in CHANNELS:
        ch = _channel(ctx, spec)
        if len(ch["table"]["rows"]) > 1 or ch["scores"] or ch["verdict"]:
            channels.append(ch)

    data = {
        "name": name, "url": glance.get("url") or meta.get("brand_url"), "date": _date(audit, meta),
        "audit_id": meta.get("audit_id") or audit.name, "overall": overall, "overall_txt": _fmt(overall),
        "overall_label": _label(overall), "overall_band": _band(overall), "compared": compared,
        "business_type": {"b2b": "business-to-business services brand", "consumer": "consumer brand"}.get(
            glance.get("business_type") or "", ""),
        "engine": _engine(glance.get("client_engine")),
        "first_thing": first, "first_short": first_short, "first_rest": first[len(first_short):].strip(),
        "topics": _topic_cards(_topics(glance), master, levers),
        "not_for_you": _not_for_you(levers, stop),
        "actions": actions, "action_count": len(flat), "top5": flat[:5], "all_actions": flat,
        "worked_fit": fit, "worked_other": other,
        "presence": _presence(audit, brands),
        "keep": keep, "stop": stop,
        "channels": channels,
        "look": _look(ctx),
        "phases": phases, "kpis": kpis,
        "budget": _budget(_json(audit / "09-strategy-scores.computed.json"), plan_total),
        "evidence": _evidence(_text(audit / "12-evidence-check.md"), road_md),
        "links": links,
    }
    data["glossary"] = _glossary({k: v for k, v in data.items() if k not in ("look", "presence")})
    return _no_emoji(_apply_plain(data, _plain(audit)))


# ---------- plain-language layer (dashboard-plain.json, written per audit by the orchestrator) ----------

PLAIN_CHANNELS = ("instagram", "meta", "google-ads", "search", "linkedin")
PLAIN_SUBS = {r"\bTTBS\b": "Tata Tele Business Services",
               r"\s*\((?:[A-Za-z ]+:\s*)?fit\s+\d+(?:/100)?[^)]*\)": "",
               r",?\s*\b[Ff]it\s+\d+(?:/100)?\b": ""}


def _s(x) -> str:
    return x.strip() if isinstance(x, str) else ""


def _ls(x) -> list[str]:
    return [_s(i) for i in x if _s(i)] if isinstance(x, list) else []


def _plain(audit: Path) -> dict:
    """The plain-language file, checked field by field; {} when it is missing or unreadable."""
    raw = _json(audit / "dashboard-plain.json")
    if not isinstance(raw, dict) or not raw:
        return {}

    def rows(key: str, fields: tuple) -> list[dict]:
        items = raw.get(key) if isinstance(raw.get(key), list) else []
        return [{f: (i.get(f) if f == "n" else _s(i.get(f))) for f in fields} for i in items if isinstance(i, dict)]

    chans = raw.get("channels") if isinstance(raw.get("channels"), dict) else {}
    look = raw.get("look") if isinstance(raw.get("look"), dict) else {}
    return {
        "one_thing": _s(raw.get("one_thing")),
        "topics": {t["topic"]: t for t in rows("topics", ("topic", "insight", "do", "skip")) if t["topic"]},
        "actions": {a["n"]: a for a in rows("actions", ("n", "title", "do", "why", "who", "when")) if isinstance(a["n"], int)},
        "not_for_you": [x for x in rows("not_for_you", ("what", "why_not", "instead")) if x["what"]],
        "channels": {k: {"headline": _s(v.get("headline")), **{f: _ls(v.get(f)) for f in ("why", "why_not", "do", "dont")}}
                     for k, v in chans.items() if k in PLAIN_CHANNELS and isinstance(v, dict)},
        "look": {"headline": _s(look.get("headline")),
                 "changes": [c for c in ({f: _s(i.get(f)) for f in ("now", "change_to", "why")}
                                         for i in look.get("changes") or [] if isinstance(i, dict)) if c["change_to"]]},
        "glossary": [{"term": g["term"], "means": g["meaning"]} for g in rows("glossary", ("term", "meaning")) if g["term"]],
    }


def _apply_plain(data: dict, plain: dict) -> dict:
    data["plain"] = bool(plain)
    if not plain:
        return data
    data["one_thing"] = plain["one_thing"]
    for t in data["topics"]:
        t["p"] = plain["topics"].get(t["topic"]) or {}
    for a in data["all_actions"]:
        a["p"] = plain["actions"].get(a["n"]) or {}
    data["not_for_you_plain"] = plain["not_for_you"]
    for c in data["channels"]:
        c["plain"] = plain["channels"].get(c["id"]) or {}
    if plain["look"]["headline"] or plain["look"]["changes"]:
        data["look"] = data["look"] or {"cols": [], "facts": [], "changes": [], "best_do": [], "targets": [], "keep": []}
        data["look"]["plain"] = plain["look"]
    if plain["glossary"]:
        data["glossary"] = plain["glossary"]
    return _expand_names(data)


def _expand_names(v):
    """Analyst shorthand that is still visible next to the plain text gets its full name."""
    if isinstance(v, str):
        if v.startswith("data:"):
            return v
        for pat, full in PLAIN_SUBS.items():
            v = re.sub(pat, full, v)
        return v
    if isinstance(v, dict):
        return {k: _expand_names(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_expand_names(x) for x in v]
    return v


EMOJI = re.compile("[\u2600-\u27bf\U0001f300-\U0001faff\ufe0f]+ ?")


def _no_emoji(v):
    """Quoted ad and post copy can carry emoji; the dashboard shows none."""
    if isinstance(v, str):
        return v if v.startswith("data:") else EMOJI.sub("", v)
    if isinstance(v, dict):
        return {k: _no_emoji(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_no_emoji(x) for x in v]
    return v


def _tabs(data: dict) -> list[dict]:
    have = {"overview": True, "look": bool(data["look"]),
            "plan": bool(data["all_actions"] or data["phases"] or data["kpis"] or data["budget"] or data["evidence"])}
    have.update({c["id"]: True for c in data["channels"]})
    tabs = [{"id": i, "label": label} for i, label in TABS if have.get(i)]
    return tabs or [{"id": "overview", "label": "Overview"}]


def run_dashboard(audit: Path) -> dict:
    audit = Path(audit)
    data = build_dashboard_data(audit)
    tabs = _tabs(data)
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html", "j2"]))
    html = env.get_template("dashboard.html.j2").render(d=data, tabs=tabs, generated=datetime.now().strftime("%Y-%m-%d"))
    out = audit / "DASHBOARD.html"
    out.write_text(html, encoding="utf-8")
    cols = [{k: v for k, v in c.items() if k != "img"} for c in (data["look"] or {}).get("cols", [])]
    slim = dict(data, look=dict(data["look"], cols=cols)
                if data["look"] else {})
    (audit / "dashboard-data.json").write_text(json.dumps(slim, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return {"file": str(out), "data": str(audit / "dashboard-data.json"), "sections": [t["id"] for t in tabs],
            "size_kb": round(out.stat().st_size / 1024)}
