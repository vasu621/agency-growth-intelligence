# Agency Growth Intelligence

A Claude Code plugin for social, performance and AI content agencies. Type one command with a brand's website and get
a researched, evidence-tagged growth audit:

```
/brand-growth-audit https://brandwebsite.com sales, ₹3L/month, India
/brand-growth-audit https://brandwebsite.com --quick
```

A full audit compares 8 brands and takes about 45–55 minutes; `--quick` compares 5 and takes about 25–35
minutes. Stages that do not depend on each other run at the same time.

It starts with **your brand**: website look & feel (screenshots, fonts, colours, mobile speed), SEO and Google
presence, Instagram, Facebook, Meta and Google ads, YouTube, marketplaces, quick commerce and every other place the
brand exists. Then it does the same for 8 comparable brands (5 with `--quick`), finds **what worked for each one and why**
(SEO-led, reels-led, creator-led, ads-led, marketplace-led...), **reverse-engineers how the fastest growers got their
social growth spike**, scores every channel 0–10 against the best brand, scores 17 growth levers HIGH / MEDIUM / LOW,
splits the budget and ends with what to **Start / Do more / Fix / Keep / Stop** and a 30/60/90-day plan. Output: Markdown + HTML report + Excel workbook in
`./outputs/<brand>/<audit-id>/` of the folder where you started Claude Code.

## Install (once per person)

Needs Claude Code, Python 3.10+ and access to this GitHub repo (`gh auth login` for a private repo).

```
/plugin marketplace add <github-user>/agency-growth-intelligence
/plugin install agency-growth@agency-growth-intelligence
```

or, on Claude Code 2.1.275+, in one step: `/plugin install agency-growth --marketplace <github-user>/agency-growth-intelligence`

The first audit creates a private Python environment and installs the tools (about 2 minutes, once; refreshed
automatically when the plugin version changes). No API keys, no `.env`.

**Recommended connectors:** Firecrawl (web search and page reading) and Claude in Chrome (reading the Meta Ad
Library and public Instagram pages at human speed). Optional: Semrush.

**Optional Facebook posts:** `python <plugin>/skills/brand-growth-audit/scripts/run_audit.py setup --facebook-login`
opens a browser window; log in once with the agency's research account. Only the browser session is kept, in
`~/.agency-growth/sessions/` on that computer (never in this repo). Audits then read each brand's recent Facebook posts
(reactions, comments, shares, views). `setup --facebook-logout` removes it. Use a research account, not a personal one.

**Recommended browser:** `python <plugin>/skills/brand-growth-audit/scripts/run_audit.py setup --browser`
installs a headless browser (~150 MB; the audit installs it itself on first run if missing). It takes the website
screenshots, reads fonts and colours, measures mobile speed on slow 4G, and reads the Meta Ad Library and Google Ads
Transparency by Python instead
of Chrome.

## What you get

| File | Content |
|---|---|
| `01-brand-profile.md` | products, price band, audience, funnel, marketing stack, current social/ads, look & feel, SEO snapshot |
| `01b-where-you-stand.md` | the client's presence on every channel and first read of strong / weak / missing |
| `02-market-research.md`, `competitors.json` | market, 8 comparable brands (5 quick) with growth signals, deep-dive picks; every site checked live |
| `03`–`06` | competitor business, social media, performance marketing, influencers (+ 20–30 creator shortlist) |
| `03b-presence-map.md` | every brand × every channel (website, Google, social, ads, marketplaces, quick commerce, apps, stores) |
| `04b-brand-and-website.md` | look & feel and website experience compared, with screenshots, fonts and palettes |
| `05b-search-and-seo.md` | who comes first on Google and why, on-page SEO, blogs, reviews and ratings |
| `07-social-growth-playbooks.md` | how 3 comparable brands (2 quick) got their social spike, and 3 replicable playbooks |
| `07b-growth-engines.md` | for every brand: its main growth engine, the evidence, why it worked, and whether it fits you |
| `08b-channel-scorecard.md` | 18 channels scored 0–10 per brand, best brand per channel, your gaps ranked |
| `08-competitor-matrix.md` | brand × 17 levers matrix with an evidence index |
| `09-strategy-prioritization.md` | fit scores, HIGH/MEDIUM/LOW, budget scenarios (₹1L / ₹3L / ₹10L / yours) |
| `09b-action-plan.md` | Start / Do more / Fix / Keep / Stop, each with score, reason, steps, budget and KPI |
| `10-creative-strategy.md` | pillars, shoot vs UGC vs AI (Higgsfield) split, 10 concepts, prompts, test plan |
| `11-90-day-growth-roadmap.md` | 30/60/90-day plan with owners, resources, KPIs, checkpoints |
| `12-evidence-check.md` | verified vs inferred, manual re-verification of key claims |
| `DASHBOARD.html` | **start here**: one page in plain words: your score, how you compare, what to do first, what worked for similar brands, where you show up, keep / stop, 90-day plan, budget, what to confirm |
| `00-at-a-glance.md / .json` | one page: overall score /10, scores by topic /10 vs the best fitting competitor, top 15 actions, what worked for similar brands (also shown in Claude's chat reply) |
| `FINAL-brand-growth-audit.html / .md / .xlsx` | the client-ready report and workbook (live budget and score formulas) | Opens with the same "At a glance" page; Excel tabs 1–2 are "At a glance" and "What to change". |
| `research/<brand>/meta-insights.md` | Instagram + Facebook in one view: followers on each, posting, engagement, Meta ads by platform (FB+IG / IG-only / FB-only), formats, creator partnership ads |
| `research/<brand>/` | raw data per brand: website, screenshots, brand identity, SEO, presence, Instagram, Facebook, social growth, Meta/Google ads, YouTube, lever and rating files |

Every fact is tagged `(Verified: url)`, `(Reported: url)`, `(Inferred)` or `(Not found: where we looked)`.

## How it works

Claude Code runs the orchestration and judgement (12 subagents: brand-researcher, market-researcher,
competitor-analyst, social-media-analyst, performance-analyst, influencer-analyst, brand-experience-analyst,
search-analyst, growth-pattern-analyst, growth-director, creative-strategist, evidence-auditor). The flow is client
first: your brand (website, look & feel, SEO, Instagram, Facebook, all presences) → where you stand → competitors →
what worked for each and why → scores and what to change. Python tools (`src/agency_growth`) do the data work: website
and Shopify catalogue crawling, screenshots, fonts, colours and mobile speed (local Chromium on slow 4G), SEO checks
(sitemaps, blog freshness, titles, H1, schema, alt text), tech-stack detection, Meta Ad Library and Google Ads
Transparency reading, YouTube stats, Instagram growth analysis (breakout posts, follower hike months), the presence
map, the channel scorecard, validation, the matrix, scoring, budget split, the evidence check and HTML/Excel
rendering. Python never calls an AI model or a paid API.

Interrupted? Run the same command again: it resumes at the next unfinished stage.

## Responsible data use
Public pages only, at most one request per second per site, robots.txt respected. Instagram is never scraped through
private APIs; agents read public pages through your connectors. Creator data is limited to public profile stats.

## Development

```
pip install -e ".[dev]"
pytest -q && ruff check src tests
python skills/brand-growth-audit/scripts/run_audit.py --dev doctor
```

Settings live in `config/research_config.yaml` (stages, competitor count, thresholds) and
`config/scoring_config.yaml` (levers, weights, budget rules). Agents' knowledge lives in
`skills/brand-growth-audit/references/`. Design: `docs/DESIGN.md`.

Releasing: bump `version` in `.claude-plugin/plugin.json`, `pyproject.toml` and `src/agency_growth/__init__.py`
(a test checks they match), push, then team members run `/plugin marketplace update agency-growth-intelligence`.
