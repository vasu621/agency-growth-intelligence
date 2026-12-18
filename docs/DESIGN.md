# Design: Agency Growth Intelligence (`/brand-growth-audit`)

Status: **v0.3.0 (v4 design, section 0A) built; live pilot pending** (2026-12-18). Section 0 lists what changed during the v3.1 build. Where an older section disagrees, sections 0A/0, `config/*.yaml` and the code win.

Source: the ChatGPT conversation "Brand Growth Strategy" (repo structure, master SKILL.md, flow), reviewed and corrected here.

| Version | Change |
|---|---|
| v1 | Skill + subagents + small scripts |
| v2 | Distributed from GitHub as a Claude Code plugin; no `.env`, no keys |
| v3 | A real Python package (`src/agency_growth/`, `pyproject.toml`, libraries allowed) that Claude runs as tools. Claude does the thinking and web research; Python does crawling, ad-library reading, YouTube stats, validation, scoring, the matrix and the report (HTML + Excel). Still no `.env` and no API keys. Dependencies install automatically on first run. |
| v3.1 | Built. Adds the social-growth spike analysis (Instagram + Meta), a 10th agent (growth-pattern-analyst, stage S3b), file renumbering 07–12, `ads analyze` and `social-growth` commands. |
| **v4** | **Built as 0.3.0 (section 0A); offline tests pass, live pilot next.** Client-first full presence audit: look & feel, website experience, SEO and Google presence, presence map, reputation, growth engines per brand, channel scorecard, 17 levers, 12 agents, Start / More / Fix / Keep / Stop answer. |

---

## 0A. v4 design: full brand presence audit (18 Dec 2026, built as 0.3.0)

### Your approach, as the tool will run it
1. **You give your brand's website** (plus any context) in the chat.
2. **Your brand first, everywhere it exists:** website look & feel (design, fonts, colours, photos, tone), website
   experience (mobile, speed, popups, trust, offer clarity), SEO and Google presence (what shows when someone
   searches the brand or the category), Instagram, Facebook, Meta ads, Google ads, YouTube, marketplaces, quick
   commerce, app, Google reviews and reputation, press. Result: "where you stand today".
3. **Competitors that are good at something:** similar brands, chosen so that every channel has a champion
   (one that wins on SEO, one on Instagram reels, one on creators, one on ads, one on marketplaces...). Each gets
   the same full scan.
4. **Insight:** for every competitor, *what drives its growth and why it works for that brand*: e.g. "ranks first
   on Google for 'demi fine jewellery' with a 3,000-article blog even though its Instagram is average", "weak website
   but strong Instagram reels", "creator-led", "celebrity-led", "ads-led".
5. **For your brand:** a score for every channel and lever, what is lacking compared with the best competitor,
   and what to do: **Start** (e.g. start Meta ads), **Do more** (more reels, more creator collabs), **Fix**
   (website speed, SEO titles, popups), **Keep** (what already works), **Stop / don't** (e.g. AI posts if they
   underperform in the category), each with a reason, budget, steps and a KPI.

### What exists vs what is new
| Area | Today (v0.2) | v4 |
|---|---|---|
| Website business data (products, prices, offers, stack, socials) | ✅ `crawl` | keep |
| **Look & feel: screenshots, fonts, colours, logo, tone, CTAs, popups** | ❌ | **new `brand-identity`** (built and tested on palmonas.com / giva.co) + agent judgement from screenshots |
| **Website experience (mobile, speed, trust, offer clarity, product page, checkout)** | partial (landing page notes) | **new checklist** in `site-experience` + PageSpeed |
| **SEO (on-page, sitemap, blog, speed) and Google presence (brand + category searches, Shopping, Business profile)** | blog freshness only | **new `seo` command + search-analyst** |
| **Presence map: every channel, present / size / activity** | scattered | **new `presence` command** (tool data + agent discovery) |
| **Reviews and reputation (Google, marketplaces, Reddit/MouthShut themes)** | ❌ | **new** (search-analyst) |
| Instagram, Facebook, Meta ads, Google ads, YouTube | ✅ | keep; add AI-content performance comparison |
| Influencers, creators, UGC | ✅ | keep |
| Growth spikes and playbooks | ✅ (text) | add **growth engines** per brand as data (`growth-engines.json`) |
| Lever scoring, budget, roadmap | ✅ 15 levers | **17 levers** + **channel scorecard** (client vs each competitor vs best) |
| Final answer | report + summary | report + **"what's lacking / Start-More-Fix-Keep-Stop"** list |

### New research dimensions (what is measured, by whom, limits)
| # | Dimension | Measured by Python (facts) | Judged by agent (with evidence) | Limits |
|---|---|---|---|---|
| A | **Brand identity / look & feel** | fonts (heading/body/button), font sources, colour palette by screen area, logo, theme colour, headlines and CTA texts, image count, popups on load; desktop, full-page and mobile screenshots | premium vs mass feel vs price band, distinctiveness, photography style (model / flat-lay / lifestyle / UGC), tone of voice, consistency website ↔ Instagram grid ↔ ads | judgement is opinion: tagged (Inferred) with the screenshot path |
| B | **Website experience** | PageSpeed mobile score, LCP, CLS; popups; trust markers found (COD, returns, reviews on product page, WhatsApp, payment badges); offer banner clarity | product page quality, navigation, checkout friction (agent opens 1 product page per brand) | checkout is not completed (no orders placed) |
| C | **SEO** | robots / sitemap URL counts by type, blog post count and newest date, per page: title and description length, H1, canonical, noindex, schema types (Product, Offer, AggregateRating, FAQ, Organization), images without alt, word count; Lighthouse SEO score; on-page checklist score 0–100 | – | no traffic numbers without Semrush (optional connector) |
| D | **Google presence** | – | brand search: is the own site first, sitelinks, knowledge panel, competitors' ads on the brand name, marketplace listings; 5–10 category searches: who ranks top 10; Google Shopping presence; Google Business rating | results vary by location; recorded as (Verified: search URL, date) |
| E | **Presence map** | builds the channel table from all collected files | discovers what the files cannot: Amazon, Flipkart, Myntra, Nykaa, Ajio, Blinkit, Zepto, Swiggy Instamart, app (Play / App Store rating), LinkedIn, Pinterest, Threads, offline stores | marketplace sizes are what the listing page shows |
| F | **Reputation** | – | Google / marketplace ratings, review counts, top 3 praise and complaint themes (Reddit, MouthShut, Trustpilot, marketplace reviews) | sample-based |
| G | Instagram, Facebook, Meta ads, Google ads, YouTube | as v0.2 (+ AI-labelled posts / ads vs non-AI performance) | as v0.2 | as v0.2 |
| H | Influencers / UGC / PR | as v0.2 | + press mentions last 90 days (share of voice) | |

### Growth engines (new data, per brand)
Catalogue (references/growth-engines.md): **search/SEO-led**, **Instagram content-led (reels)**, **creator/influencer-led**,
**celebrity-led**, **performance-ads-led**, **marketplace-led**, **quick-commerce-led**, **offline/retail-led**,
**community/PR/drop-led**, **AI-content-led**, **offer/discount-led**.
`growth-engines.json`: per brand `primary`, `secondary`, `evidence[]` (URLs), `why_it_works` (product, price,
audience fit), `weak_channels`, and for the client `fits_client: yes | test | no` with the lever IDs. The report
turns this into the table "what worked for whom, and why".

### Channel scorecard (new, Python-computed from facts + agent ratings)
15 rows × (client + each competitor), each 0–5 with a one-line reason and evidence: Brand identity, Website
experience, SEO, Google presence, Reputation, Instagram, Facebook, Meta ads, Google ads, Creators/UGC, YouTube,
Marketplaces, Quick commerce, Retention/WhatsApp, PR/Community, Offline. Python pre-fills the measurable part
(e.g. PageSpeed, on-page score, ER and cadence, ad volume and long runners) using rubrics in
`references/scorecard-rubrics.md`; agents adjust ±1 with a reason. Output: `08b-channel-scorecard.md/.json`, the
**best brand per row** and the **gap** (best − client). "What's lacking" = rows with the biggest gap × lever fit.

### Levers: 15 → 17
- **L16 Website experience and conversion** (speed, mobile, trust, offer clarity, product pages).
- **L17 Brand identity and creative consistency** (visual system, photography, tone across site / Instagram / ads).
- L03 renamed "UGC, reviews and testimonials" (reputation evidence feeds it).
- L10 SEO moves to the new search-analyst.

### Agents: 10 → 12
| Agent | New / changed | Owns |
|---|---|---|
| brand-researcher (S1) | + presence discovery for the client, runs `brand-identity`, `seo`, `facebook` on the client | – |
| market-researcher (S2) | picks **channel champions**: at least one competitor strongest in each of SEO, Instagram, creators, ads, marketplaces | – |
| **brand-experience-analyst** (S3, new) | look & feel from screenshots, website experience, consistency with Instagram and ads | L16, L17 |
| **search-analyst** (S3, new) | SEO, Google brand + category searches, Shopping, reputation, presence discovery for competitors | L10 |
| competitor-analyst | drops L10 | L11–L15 |
| social / performance / influencer analysts | unchanged (+ AI-content comparison in social) | as before |
| growth-pattern-analyst (S3b) | + `growth-engines.json` for **all** brands (not only deep dives) | – |
| growth-director, creative-strategist, evidence-auditor | use scorecard + engines; recommendations as Start / More / Fix / Keep / Stop | – |

### New flow (client first)
| Stage | Who | Python | Writes |
|---|---|---|---|
| S0 | orchestrator | `doctor`, `init` | `audit.json` |
| S1 | brand-researcher | `crawl`, `brand-identity`, `seo`, `facebook`, `ads meta`, `youtube` | `research/_client/*`, `01-brand-profile.md` |
| S1b | orchestrator | `presence`, `meta-insights` (client) | `01b-where-you-stand.md` (presence map + first scores) |
| S2 | market-researcher | `validate` | `02-market-research.md`, `competitors.json` (with channel champions) |
| S2b | orchestrator | `scan-competitors` (= crawl + brand-identity + seo for every competitor) | `research/<slug>/website.json, brand-identity.json + screenshots, seo.json` |
| S3 ×6 parallel | competitor, social, performance, influencer, **brand-experience**, **search** analysts | as before + `seo`, `presence` | `research/<slug>/*`, `levers-*.json`, `03`–`06`, **`03b-presence-map.md`, `04b-brand-and-website.md`, `05b-search-and-seo.md`** |
| S3c | orchestrator | `meta-insights`, `presence`, `scorecard` | per-brand `meta-insights.md`, `presence.json`; `08b-channel-scorecard.md/.json` |
| S3b | growth-pattern-analyst | `social-growth` | `growth-story.md`, `07-social-growth-playbooks.md`, **`07b-growth-engines.md/.json`** |
| S4–S9 | as v0.2 | `matrix`, `score`, `check`, `render` | 08–12, FINAL (new sections below) |

### Final report and answer
New report sections: **Where your brand stands today** (presence map + scorecard row), **Look & feel and website**
(screenshots side by side, fonts, palette swatches), **Search and SEO**, **What worked for each competitor and
why** (growth engines), **What's lacking and what to do** (Start / Do more / Fix / Keep / Stop, each with score,
reason, budget, steps, KPI). Excel adds sheets: Presence, Scorecard, Growth engines, Brand identity (palette
swatches as coloured cells), SEO. The chat answer ends with the Start / More / Fix / Keep / Stop list.

### Cost and time
12 agents and ~2× the data per brand: a 12-competitor audit takes about 60–90 minutes and more tokens than v0.2.
`--competitors 6` keeps a quick audit near 35–45 minutes.

### Build order (then test, then release as 0.3.0)
1. Models + Python: `brand-identity` (done), `seo`, `presence`, `scorecard`, `scan-competitors`, validate contracts, tests.
2. Config: 17 levers, scorecard rubrics, new stage table; references `growth-engines.md`, `scorecard-rubrics.md`,
   `brand-and-website.md`, `search-and-seo.md`.
3. Agents: 2 new, 6 updated; SKILL.md stage table; templates (final report, chat answer).
4. Reporting: HTML (screenshots, swatches) and Excel sheets.
5. Tests offline, then a live pilot on Palmonas (new audit) and one brand from another category.

Status: steps 1–4 done, offline tests pass (43), tools checked live on Palmonas + 4 competitors. Step 5's live pilot
with all 12 agents is next.

### What changed while building v4
- **Speed:** Google PageSpeed without a key answered HTTP 429 in every live run, so `brand-identity` measures mobile
  speed itself (local Chromium, slow 4G, 4× CPU: LCP, CLS, load, page weight, requests). Numbers are for comparing
  brands, not Google's scale. `scan-competitors` skips PageSpeed unless `--pagespeed`.
- **Sitemaps:** large sitemap indexes are grouped by file-name series (`sitemap_products_1..6`,
  `sitemap_articles_1..4`); the first and last file of each series are read and the middle ones assumed full. Live
  check: GIVA 5,713 products and 3,137 articles, equal to a full read.
- **Added during the build:** `where-you-stand` (S1b facts written by Python, the read by the orchestrator),
  `validate` → `missing_by_owner` for the S3 fix loop, Excel Summary gap list, retry of failed scans, presence map
  uses sitemap product counts instead of the crawl sample (500).
- **YouTube:** public view counts include views bought as ads (Palmonas' celebrity videos: median 6.9M); the
  scorecard reason and `01b` say so.

### Decisions needed
| # | Question | Default if not told |
|---|---|---|
| 1 | 17 levers (add L16 website, L17 brand identity) | yes |
| 2 | Connect Semrush for SEO traffic and keyword numbers | no: on-page + Google checks only |
| 3 | Default competitors | 12, at least one champion per channel |
| 4 | Facebook login for post data | optional, per computer (`setup --facebook-login`) |

---

## 0. Changes made during the build (v3.1)

**Your request:** "see the brands' Instagram and Meta, to find what process gave a brand its social hike, so we can use it for similar brands." That is now a stage of its own.

| Area | Change |
|---|---|
| Instagram | Python does **not** fetch Instagram (no private APIs; that was blocked as unauthorised access and is against Instagram's terms). Agents collect public profile/post data through Firecrawl, Social Blade (follower history) and Claude in Chrome at human speed for deep-dive brands → `research/<slug>/instagram.json`. Python analyses it. |
| New command `social-growth` | `analysis/social_growth.py`: median engagement, **breakout posts** (≥ 3× median), format and theme mix of breakouts, cadence, collab / paid-partnership breakout rate, caption words, **follower hike months** (≥ 2× median monthly growth and ≥ 5%) aligned with posts, collabs and Meta ads started in that month → `social-growth.json/.md`. |
| New command `ads analyze` | `analysis/ads.py`: long runners (≥ 30 days = probable winners), new ads in 30 days (testing velocity), format / CTA / landing-domain mix, launch months → `ads-*.summary.json`. Works on Python-read or agent-written ad files. |
| Meta Ad Library | Keyword search mixes in other advertisers; the reader keeps only ads whose advertiser page matches the brand and records `page_name`. English locale forced. |
| New agent + stage | **growth-pattern-analyst**, stage **S3b**: rebuilds the growth timeline of 3–5 `deep_dive` brands, names the pattern (catalogue P01–P15 in `references/social-growth-patterns.md`), writes `research/<slug>/growth-story.md` and `07-social-growth-playbooks.md` (3 replicable playbooks with 30-day tests). |
| Numbering | 07 social-growth playbooks · 08 matrix · 09 scores / prioritisation · 10 creative · 11 roadmap · 12 evidence check. |
| competitors.json | adds `facebook_page`, `growth_signal`, `deep_dive`. |
| References | 10 (adds `social-growth-patterns.md`). |
| Config | `tool_call_budget` per agent; `instagram` and `ads` thresholds. |
| Dependencies | `uv.lock` dropped (uv not installed here); versions are ranged in `pyproject.toml`. `linkify-it-py` added. |
| Report | 17 sections: ChatGPT's 14 + "How comparable brands got their social growth" + evidence + appendix. Excel adds "Social growth" and "Meta ads" sheets. |

### v0.2.0: Meta insights for Instagram + Facebook (18 Dec 2026)
| Need | How it works now |
|---|---|
| Facebook audience | `facebook <page-url>` reads the public page header (followers). Page posts are hidden for logged-out visitors, so agents add posts only for deep-dive brands via Claude in Chrome. Page likes also come from the Ad Library. |
| Instagram audience + content | Agents read the public profile (followers, bio, highlights, 12 latest posts incl. creator co-authored posts) and each post page (likes, comments, co-author, paid partnership, audio, **AI label**) with WebFetch/Firecrawl. Follower history: Social Blade via Firecrawl/Chrome (plain fetch is blocked). |
| Meta ads by platform | Ad Library structured data + **brand-only view**: exact active count, per-ad platforms (Facebook / Instagram / Threads / WhatsApp), formats (catalog / multi-version / video / image), creator partnership ads, AI-media label, Facebook page likes. |
| One read per brand | `meta-insights` → `research/<slug>/meta-insights.md`: Instagram vs Facebook table, Meta ads block, signals (e.g. "Instagram-first 13.7×", "all ads on FB+IG = Advantage+ placements", "collab posts 1,200 likes vs 68 own"). Run for the whole audit after S3; Excel sheet "Meta (IG + FB)". |

### Live checks done (2026-12-18)
| Tool | Result |
|---|---|
| launcher | fresh environment + install in ~2 min; `doctor` OK |
| `crawl giva.co` | Shopify, 500 products, median ₹2,499, offers ("Flat 15% off with code NEW15"), stack (GA4, GTM, CleverTap, GoKwik, Razorpay), all socials |
| `crawl palmonas.com` | Shopify without public feed → price band from page text (labelled approximate), offers incl. "B1G1 is LIVE", Meta pixel, WebEngage |
| `crawl tanishq.co.in` | 403 → `blocked`, exit 2 → agents use Firecrawl (as designed) |
| `youtube` GIVA | 45 recent videos, 93% Shorts, median views 862 (subscriber count not exposed in the flat listing) |
| `ads meta GIVA` (headless) | 72 own ads (6 other advertisers dropped), 57 long runners, 15 new in 30 days, mostly multi-version "Shop now" |
| `ads google giva.co` | ~2,000 ads, advertiser "Indiejewel Fashions Private Limited" |
| tests | 22 offline tests, ruff clean; `claude plugin validate .` passes |

### Current stage table (authoritative)
| Stage | Who | Python | Writes |
|---|---|---|---|
| S0 | orchestrator | `doctor`, `init` | `audit.json` |
| S1 | brand-researcher | `crawl`, `ads meta`, `youtube` | `research/_client/*`, `01-brand-profile.md` |
| S2 | market-researcher | `validate` | `02-market-research.md`, `competitors.json` |
| S2b | orchestrator | `crawl-competitors` | `research/<slug>/website.json` |
| S3 ×4 parallel | competitor / social-media / performance / influencer analysts | `social-growth`, `youtube`, `ads meta/google/analyze`, `validate` | `research/<slug>/*`, `levers-*.json`, `03`–`06` |
| S3b | growth-pattern-analyst | `social-growth` | `research/<slug>/growth-story.md`, `07-social-growth-playbooks.md` |
| S4 | orchestrator | `matrix` | `08-competitor-matrix.md/.json` |
| S5 | growth-director (score) | `score` | `09-strategy-scores.json`, `09-strategy-prioritization.md`, `.computed.json` |
| S6 | creative-strategist | – | `10-creative-strategy.md` |
| S7 | growth-director (roadmap) | – | `11-90-day-growth-roadmap.md` |
| S8 | evidence-auditor | `check` | `12-evidence-check.md` |
| S9 | orchestrator | `render` | `FINAL-brand-growth-audit.md/.html/.xlsx` |

---

## 1. The contract

You push this repo to GitHub. Each team member connects it to Claude Code once (section 2), then types:

```
/brand-growth-audit https://brandwebsite.com [optional context: goal, budget, market, number of competitors]
```

and gets, with no further input:

1. A researched brand profile.
2. Market research and comparable brands (default 8, 5 with --quick; checked live with check-sites).
3. What those brands do on their websites/offers, organic social, ads and influencers, with sources.
4. A competitor × strategy matrix.
5. All 15 growth levers scored and classified HIGH / MEDIUM / LOW, with reasons and evidence.
6. An influencer plan with a creator shortlist; a creative plan (shoots, UGC, AI/Higgsfield); a performance marketing plan.
7. Budget scenarios and a 30/60/90-day roadmap with KPIs.
8. An evidence check separating verified facts from hypotheses.
9. A final report as Markdown + HTML, plus an **Excel workbook** (scores, matrix, budget, creators), saved in `outputs/<brand-slug>/<audit-id>/` inside the folder where Claude Code was started.

### Who does what

| Claude Code (skill + 9 subagents) | Python package (`agency-growth` CLI) |
|---|---|
| Understanding the brand, choosing competitors, judging what a competitor's marketing means | Fetching and parsing websites, Shopify catalogues, JSON-LD prices, tech stack |
| Web search and reading pages through connectors (Firecrawl, Chrome) | Reading Meta Ad Library and Google Ads Transparency pages with a headless browser |
| Scoring factors (judgement), writing analysis, creative concepts, roadmap | YouTube channel stats (yt-dlp) |
| Final report text | Validating every JSON file, building the matrix, scoring maths, budget split, evidence counts, HTML + Excel rendering |

Python never calls an AI model or a paid API, so it needs no keys.

---

## 2. How "connecting the repo to Claude" works

| Way | What it does | Runs this audit? |
|---|---|---|
| **Claude Code plugin from GitHub** | Installs the skill, the 9 subagents and the Python package; Claude Code runs them with web research, in parallel | **Yes. This is the design.** |
| claude.ai GitHub connector | Copies repo files into a chat as reading material (read-only; doesn't run code) | No |
| Uploading the skill on claude.ai / desktop | Loads SKILL.md only; `agents/` ignored; scripts run in a sandbox | No |

One-time setup per person:

```
/plugin marketplace add <your-github-user>/agency-growth-intelligence
/plugin install agency-growth@agency-growth-intelligence
```

- **First run:** the launcher creates a private Python environment and installs the package (about 1–2 minutes once; reused afterwards and refreshed automatically when the plugin version changes). Uses `uv` if installed (fastest), otherwise Python's built-in `venv` + `pip`. The optional browser for ad libraries (~150 MB) is installed with `/brand-growth-audit setup` or when first needed, with the user's OK.
- **Private repo:** uses the git login already on the machine (`gh auth login` once). No token in any file.
- **Command name:** the full name is `/agency-growth:brand-growth-audit`; plain `/brand-growth-audit` works unless another command has that name.
- **Updates:** you push and bump `version` in `.claude-plugin/plugin.json` and `pyproject.toml` (kept equal; a test enforces it). Team: `/plugin marketplace update agency-growth-intelligence` → update in `/plugin` → `/reload-plugins`. Auto-update is off by default for GitHub marketplaces.
- **Each machine needs:** Claude Code, Python 3.10+, git access to the repo. Recommended: `uv`, Firecrawl connector. Optional: Claude in Chrome, Semrush.

---

## 3. Review of the ChatGPT design: what we keep, what we change

| # | ChatGPT proposal | Verdict | Why / what we do instead |
|---|---|---|---|
| 1 | One master skill = one slash command | **Keep** | `skills/brand-growth-audit/SKILL.md` |
| 2 | Master SKILL.md text | **Keep verbatim** as the core | Plus frontmatter fields and a "How to execute" section (9.1). Run in one context, 15 competitors would overflow it, nothing would run in parallel, and a failure would restart everything. |
| 3 | Skill and agents under `.claude/` (drawn twice) | **Change** | Plugins load `skills/` and `agents/` from the repo root, plus `.claude-plugin/plugin.json`. |
| 4 | 7 agents | **Keep all 7, add 2** | Add **market-researcher** (chooses the competitors) and **evidence-auditor** (validates evidence). |
| 5 | Parallel social / ads / influencer / content analysis | **Keep** | One analyst per dimension, launched together, each writing one file per brand as it goes. |
| 6 | `src/` with research, analysis, integrations, models, reporting | **Keep: this is now the Python package** | `src/agency_growth/` with exactly those subpackages + `workflow/` and `cli.py` (section 5). |
| 7 | Skill `scripts/` with 7 scripts | **Replace with one launcher** | Logic lives in the package. `skills/.../scripts/run_audit.py` only sets up the environment and passes the command to the `agency-growth` CLI. The other script names become CLI commands. |
| 8 | `website_crawler.py` | **Keep → `research/website.py`** | httpx + BeautifulSoup: pages, JSON-LD, Shopify `/products.json`, socials, tech stack. |
| 9 | `competitor_discovery.py`, `research_manager.py`, `data_collector.py` | **Drop** | Choosing competitors needs judgement and web search, so the market-researcher agent does it. `workflow/` covers the research manager. The `crawl-competitors` command covers data collection. |
| 10 | `strategy_scorer.py`, `report_generator.py` | **Keep → `analysis/scoring.py`, `reporting/`** | Plus `analysis/evidence.py` (the validate-evidence step ChatGPT had no code for). |
| 11 | `config/*.yaml` at repo root | **Keep as is** | The plugin root is the whole repo, so `config/` ships with it. YAML is fine now that packages are allowed. |
| 12 | `requirements.txt` | **Replace with `pyproject.toml` + `uv.lock`** | Standard packaging, pinned versions, a CLI entry point, dev dependencies. |
| 13 | `.env.example` | **Drop** | No keys anywhere. |
| 14 | `tests/` | **Keep** | pytest, offline fixtures, plus a GitHub Actions workflow running them on every push. |
| 15 | 9 references, 3 templates | **Keep** | One clear reader each (9.2). |
| 16 | `outputs/<brand-slug>/<audit-id>/` | **Keep, in the user's working folder** | The installed plugin sits in a cache that updates overwrite. |
| 17 | LangGraph, FastAPI, PostgreSQL, Qdrant | **Not in v1** | Claude Code orchestrates. The package is built so a FastAPI/MCP layer can import it later without rewrites. |
| 18 | TikTok Creative Center, Similarweb, Google Trends | **Optional** | TikTok is unavailable in India. Similarweb blocks bots, and Google Trends has no stable API. |
| 19 | No `disable-model-invocation` | **Add** | Stops Claude from starting a long audit uninvited. |

---

## 4. Repository tree (= plugin root)

```
agency-growth-intelligence/
├── .claude-plugin/
│   ├── plugin.json                       {"name": "agency-growth", "version": "0.1.0", ...}
│   └── marketplace.json                  the repo is its own marketplace (plugin source "./")
├── skills/
│   └── brand-growth-audit/
│       ├── SKILL.md                      orchestrator (ChatGPT core + how-to-execute)
│       ├── references/                   9 knowledge files (9.2)
│       ├── scripts/
│       │   └── run_audit.py              launcher: sets up env, then runs `agency-growth <command>` (stdlib only)
│       └── templates/
│           ├── final_report.md
│           ├── competitor_matrix.md
│           └── 90_day_roadmap.md
├── agents/                               9 subagents (9.5)
├── config/
│   ├── research_config.yaml
│   └── scoring_config.yaml
├── src/
│   └── agency_growth/                    Python package (section 5)
├── tests/
│   ├── fixtures/                         saved HTML pages, products.json, ad-library HTML, sample audit folder
│   └── test_*.py
├── .github/workflows/tests.yml           run tests on every push
├── outputs/.gitkeep                      local dev audits (git-ignored)
├── pyproject.toml / uv.lock
├── docs/DESIGN.md
├── CHANGELOG.md
├── README.md
└── .gitignore
```

---

## 5. The Python package `agency_growth`

### 5.1 Modules

```
src/agency_growth/
├── __init__.py              __version__ (must equal plugin.json version)
├── __main__.py              python -m agency_growth
├── cli.py                   Typer app: every command in 5.2; JSON on stdout, logs on stderr, exit codes
├── config.py                loads config/*.yaml into typed settings (pydantic)
├── paths.py                 plugin root, outputs root (cwd/outputs), audit folder helpers
├── models/                  pydantic v2 schemas = the data contracts between agents and code
│   ├── audit.py             AuditMeta, StageStatus
│   ├── website.py           WebsiteSnapshot, Product, PriceStats, TechStack, SocialLinks
│   ├── competitor.py        Competitor, CompetitorList (competitors.json)
│   ├── levers.py            LeverUse, LeverEvidence, LeverFile (levers-*.json)
│   ├── ads.py               AdLibraryResult, AdSummary
│   ├── youtube.py           ChannelStats, VideoStat
│   └── strategy.py          StrategyScores (08-strategy-scores.json), ScoredLever, BudgetPlan
├── integrations/            thin wrappers around external tools
│   ├── http.py              httpx client: real browser UA, 1 req/s per domain, retries, timeouts, block detection
│   ├── browser.py           Playwright (optional): headless Chromium, polite waits, "unavailable" if not installed
│   └── ytdlp.py             yt-dlp flat extraction for channel/video metadata
├── research/
│   ├── website.py           crawl home + up to 5 product/collection pages → WebsiteSnapshot
│   ├── shopify.py           detect Shopify; read /products.json (count, min/median/max price, categories)
│   ├── structured_data.py   JSON-LD / OpenGraph product, price, rating extraction
│   ├── stack.py             detect Meta Pixel, GA4, GTM, Klaviyo, Shopify/WooCommerce, Razorpay/COD, WhatsApp widget, review apps
│   ├── socials.py           social links and handles from pages
│   ├── ad_library.py        Meta Ad Library: active ads, start dates (30+ day runners), formats, page name
│   ├── google_ads.py        Google Ads Transparency: does the domain advertise, formats
│   └── youtube.py           channel stats, last 30 videos (views, dates, shorts vs long)
├── workflow/
│   ├── stages.py            stage list + expected files (from research_config.yaml)
│   └── audit_dir.py         init / resume / status / audit.json
├── analysis/
│   ├── matrix.py            merge levers-*.json → competitor × lever matrix + evidence index
│   ├── scoring.py           fit score, priority, evidence cap, confidence
│   ├── budget.py            budget split per scenario (fit × spend intensity)
│   └── evidence.py          tag counts, unsourced files, missing stages/sections; keeps manual section
└── reporting/
    ├── markdown.py          writes 07 matrix md, 08 prioritisation md, 11 evidence md
    ├── html.py              FINAL .md → styled self-contained HTML (markdown-it-py + Jinja2), print-ready
    ├── excel.py             FINAL workbook: Summary, Scores, Matrix, Budget, Creators, Evidence (openpyxl)
    └── templates/report.html.j2
```

### 5.2 CLI (`agency-growth …`, called via the launcher)

| Command | Does | Used in stage |
|---|---|---|
| `doctor` | checks Python, package, browser, outputs folder writable → JSON | S0 |
| `setup [--browser]` | installs Playwright Chromium (one-time, asks first) | on demand |
| `init <url> [--context TEXT] [--new]` | create/resume `outputs/<slug>/<YYYY-MM-DD-HHMM>/` → JSON with stages | S0 |
| `status <dir>` | stage status → JSON | any |
| `crawl <url> --out <file>` | WebsiteSnapshot JSON (blocked → `{"blocked": true}`, exit 0) | S1 |
| `crawl-competitors <dir>` | crawl every competitor in `competitors.json` (4 at a time, polite) | S2b |
| `ads meta <brand or page> --country IN --out <file>` | AdLibraryResult (exit 3 = browser unavailable → agents use connectors) | S1, S3 |
| `ads google <domain> --region IN --out <file>` | Google Ads Transparency summary | S3 |
| `youtube <channel-url> --out <file>` | ChannelStats | S1, S3 |
| `validate <dir>` | validates every JSON in the audit against the models → list of errors | after S2, S3, S5 |
| `matrix <dir>` | `07-competitor-matrix.md/.json` | S4 |
| `score <dir>` | `08-strategy-prioritization.md` + `.computed.json` | S5 |
| `check <dir>` | `11-evidence-check.md` | S8, S9 |
| `render <dir>` | `FINAL-brand-growth-audit.html` + `.xlsx` | S9 |

Exit codes: 0 ok · 1 invalid input/data (errors in JSON) · 2 network/blocked · 3 optional tool unavailable.

### 5.3 Dependencies (pinned in `uv.lock`)

Core: `httpx`, `beautifulsoup4`, `lxml`, `pydantic>=2`, `pyyaml`, `typer`, `markdown-it-py`, `jinja2`, `openpyxl`, `yt-dlp`.
Optional extra `[browser]`: `playwright` (+ Chromium via `setup --browser`).
Dev: `pytest`, `pytest-httpx`, `ruff`.

### 5.4 Launcher `skills/brand-growth-audit/scripts/run_audit.py` (stdlib only)

1. Plugin root = three folders up from the script. Data folder = the `--data-dir` argument (the skill passes `${CLAUDE_PLUGIN_DATA}`, which survives plugin updates), else `~/.agency-growth`.
2. If `uv` is on PATH: `uv run --project <root> agency-growth …`, with the environment placed in `<data>/venv`.
3. Else: create `<data>/venv` with `python -m venv`, `pip install <root>` (and `[browser]` if requested). Store a marker with the plugin version; reinstall when it changes.
4. Pass all remaining arguments to `agency-growth`, stream output, return its exit code.
5. On install failure, print a clear message (e.g. "Python 3.10+ not found; install from python.org") and exit 4.

### 5.5 Responsible data collection
- Public pages only. No logins, no bypassing paywalls or CAPTCHAs.
- At most 1 request per second per domain, a real user agent, small volumes (one audit ≈ 15 brands).
- Ad Library and Ads Transparency are public transparency tools, read at human speed.
- No personal data collected about creators beyond public profile stats.

---

## 6. Runtime flow

```mermaid
flowchart TD
    A["/brand-growth-audit URL + context"] --> B["launcher: env ready → doctor → init<br/>create or resume ./outputs/slug/audit-id"]
    B --> C["S1 brand-researcher<br/>crawl + ads meta + youtube on client, plus web research"]
    C --> D["S2 market-researcher<br/>market + 8 comparable brands → validate + check-sites"]
    D --> W["S2b crawl-competitors"]
    W --> E1["S3 competitor-analyst<br/>website, offers, growth evidence, marketplaces, retention"]
    W --> E2["S3 social-media-analyst<br/>youtube + organic social, formats"]
    W --> E3["S3 performance-analyst<br/>ads meta + ads google, funnels"]
    W --> E4["S3 influencer-analyst<br/>competitor creators + client shortlist"]
    E1 & E2 & E3 & E4 --> V["validate"] --> F["S4 matrix"]
    F --> G["S5 growth-director (scoring)<br/>08-strategy-scores.json → score"]
    G --> H["S6 creative-strategist"]
    H --> I["S7 growth-director (roadmap)"]
    I --> J["S8 evidence-auditor<br/>check + re-verify key claims"]
    J --> K["S9 orchestrator writes FINAL.md → check → render HTML + Excel"]
    K --> L["Summary in chat + paths"]
```

### Stage table

| Stage | Who | Python commands | Writes | Parallel |
|---|---|---|---|---|
| S0 | orchestrator | `doctor`, `init` | `audit.json`, folders | – |
| S1 | brand-researcher | `crawl`, `ads meta`, `youtube` | `research/_client/*.json`, `01-brand-profile.md` | – |
| S2 | market-researcher | `validate` | `02-market-research.md`, `competitors.json` | – |
| S2b | orchestrator | `crawl-competitors` | `research/<slug>/website.json` | inside Python |
| S3 | competitor-analyst | – | `research/<slug>/profile.md`, `levers-business.json`, `03-competitor-intelligence.md` | **4 agents at once** |
| S3 | social-media-analyst | `youtube` | `research/<slug>/social.md`, `levers-social.json`, `04-social-media-analysis.md` | yes |
| S3 | performance-analyst | `ads meta`, `ads google` | `research/<slug>/ads.md`, `levers-paid.json`, `05-performance-marketing.md` | yes |
| S3 | influencer-analyst | – | `research/<slug>/influencers.md`, `levers-influencer.json`, `06-influencer-opportunities.md` | yes |
| S4 | orchestrator | `validate`, `matrix` | `07-competitor-matrix.md/.json` | – |
| S5 | growth-director (scoring) | `score` | `08-strategy-scores.json`, `08-strategy-prioritization.md` | – |
| S6 | creative-strategist | – | `09-creative-strategy.md` | – |
| S7 | growth-director (roadmap) | – | `10-90-day-growth-roadmap.md` | – |
| S8 | evidence-auditor | `check` | `11-evidence-check.md` | – |
| S9 | orchestrator | `check`, `render` | `FINAL-brand-growth-audit.md/.html/.xlsx` | – |

**Resume:** rerunning the command continues at the first unfinished stage. A failed stage-3 analyst is relaunched alone and skips brands already done.
**Fallback:** if a Python research command returns exit 2 or 3, the agent gets the same data through Firecrawl / WebFetch / Chrome and tags it as usual.

### Lever ownership (each lever has exactly one owner)

| Analyst | Levers |
|---|---|
| competitor-analyst | L10 SEO · L11 Marketplaces · L12 Retention · L13 Community/PR · L14 Local · L15 B2B |
| social-media-analyst | L04 Shoots · L05 AI content · L06 Founder/expert · L07 Organic/trends |
| influencer-analyst | L01 Micro/nano · L02 Macro/celebrity · L03 UGC/testimonials |
| performance-analyst | L08 Meta ads · L09 Google ads |

---

## 7. Output folder (user's working folder)

```
outputs/<brand-slug>/<YYYY-MM-DD-HHMM>/
  audit.json                         url, context, start time, plugin version, config snapshot
  01-brand-profile.md
  02-market-research.md
  competitors.json
  research/
    _client/   website.json  ads-meta.json  youtube.json
    <slug>/    website.json  ads-meta.json  ads-google.json  youtube.json
               profile.md  social.md  ads.md  influencers.md
               levers-business.json  levers-social.json  levers-paid.json  levers-influencer.json
  03-competitor-intelligence.md
  04-social-media-analysis.md
  05-performance-marketing.md
  06-influencer-opportunities.md
  07-competitor-matrix.md / .json
  08-strategy-scores.json / 08-strategy-prioritization.md / 08-strategy-scores.computed.json
  09-creative-strategy.md
  10-90-day-growth-roadmap.md
  11-evidence-check.md
  FINAL-brand-growth-audit.md / .html / .xlsx
```

---

## 8. Data contracts (pydantic models, validated by `validate`)

- **competitors.json**: `{competitors: [{name, slug (a-z0-9-), url, instagram?, youtube?, group: direct|aspirational|adjacent, why}]}`, 4–20 entries, unique slugs.
- **levers-*.json**: `{brand, dimension: business|social|paid|influencer, researched (date), levers: {L..: {use: heavy|some|none|unknown, evidence: [{observation, source (url)}]}}}`. The dimension must contain exactly its owned levers; heavy/some need ≥ 1 evidence entry.
- **08-strategy-scores.json**: `{brand, objective: sales|leads|awareness|launch, monthly_budget_inr: number|null, strategies: [{id L01–L15, scores: {audience_fit, industry_evidence, objective_fit, budget_feasibility, expected_impact: int 1–5}, reason, first_actions[2–4], kpis[2–3], extra_evidence?[]}]}`. All 15 IDs are required. Evidence is attached automatically from the matrix.
- **website.json / ads-*.json / youtube.json**: produced by Python only.

---

## 9. Skill, references, config, agents, templates

### 9.1 `skills/brand-growth-audit/SKILL.md`

```yaml
---
name: brand-growth-audit
description: <ChatGPT text, unchanged>
argument-hint: "<brand-website-url> [optional business context]"
disable-model-invocation: true
allowed-tools: Read, Write, Glob, Grep, WebSearch, WebFetch, Bash(python *), Bash(python3 *), Bash(py *), Bash(uv *)
---
```

Body:
1. **ChatGPT text, verbatim.** Rule 12's `outputs/` is the user's working folder.
2. **How to execute:** find Python → `AG = <python> "${CLAUDE_PLUGIN_ROOT}/skills/brand-growth-audit/scripts/run_audit.py" --data-dir "${CLAUDE_PLUGIN_DATA}"` → `AG doctor` → `AG init` → stages from section 6, launching subagents as `agency-growth:<name>` with `AUDIT_DIR`, `AG`, `REFS`, `BRAND_URL`, `CONTEXT`; the 4 stage-3 analysts in **one message**.
3. **Fallbacks:** bare agent name, then `general-purpose` reading `${CLAUDE_PLUGIN_ROOT}/agents/<name>.md`. The pilot confirms the working form, then SKILL.md is simplified.
4. A one-line progress update after each stage; the final chat reply (one-sentence answer, High/Medium table, top 3 actions, evidence verdict, file paths).

### 9.2 References (knowledge layer, `skills/brand-growth-audit/references/`)

| File | Read by | Contents |
|---|---|---|
| research-methodology.md | all agents | evidence tags, no causal claims without a source, tool order (Python command → Firecrawl → WebSearch/WebFetch → Chrome → Semrush), defaults, dated files |
| competitor-analysis.md | market-researcher, competitor-analyst | picking comparables; growth-evidence sources; website/offer/funnel checklist; how to read `website.json` |
| social-media-analysis.md | social-media-analyst, creative-strategist | Instagram/YouTube/LinkedIn method; reading `youtube.json`; format taxonomy |
| influencer-marketing.md | influencer-analyst, creative-strategist | tiers, competitor collabs, vetting, briefs, usage rights, ASCI disclosure |
| ai-content-strategy.md | social-media-analyst, creative-strategist | when AI fits; Higgsfield prompt structure; product accuracy; disclosure |
| performance-marketing.md | performance-analyst, growth-director | reading `ads-meta.json`/`ads-google.json`; long-running ads; landing pages; campaign structures; benchmarks as estimates |
| growth-frameworks.md | growth-director, all analysts | 15-lever catalogue, brand factors, funnel by price band |
| industry-playbooks.md | brand-researcher, market-researcher, growth-director | priors + seed brands per industry |
| scoring-framework.md | growth-director | factor anchors, evidence rule, budget rule, JSON format |

### 9.3 Config (`config/`, YAML with comments)
- **research_config.yaml**: competitor count (12; 4–20), group mix, default market `IN`, budget scenarios, crawl limits (pages, rate, timeouts), stage list with expected files, tool-call budget per agent.
- **scoring_config.yaml**: levers (id, name, owner), weights, thresholds, evidence cap, budget split, spend intensity.

### 9.4 Templates
`final_report.md` (ChatGPT's 14 sections + evidence + appendix), `competitor_matrix.md`, `90_day_roadmap.md`.

### 9.5 Agents (`agents/*.md`; `disallowedTools: Agent`)

| Agent | Python it uses | Output |
|---|---|---|
| brand-researcher | crawl, ads meta, youtube | `01-brand-profile.md` |
| market-researcher | validate | `02-market-research.md`, `competitors.json` |
| competitor-analyst | (reads website.json) | `profile.md`, `levers-business.json`, `03-…` |
| social-media-analyst | youtube | `social.md`, `levers-social.json`, `04-…` |
| performance-analyst | ads meta, ads google | `ads.md`, `levers-paid.json`, `05-…` |
| influencer-analyst | – | `influencers.md`, `levers-influencer.json`, `06-…` (20–30 creators) |
| growth-director | validate, score | `08-strategy-scores.json`, `10-90-day-growth-roadmap.md` |
| creative-strategist | – | `09-creative-strategy.md` |
| evidence-auditor | check | appends `## Manual verification` to `11-…` |

---

## 10. Evidence rules (non-negotiable)

1. Every fact has a tag; Verified/Reported facts have a URL. Data from Python commands counts as Verified, with the source URL recorded in its JSON.
2. "Uses X heavily" is allowed; "grew because of X" only with a source saying so.
3. Missing data is written `(Not found: where we looked)`.
4. A lever with no competitor evidence can't be HIGH; it becomes "Medium (Test)".
5. Benchmarks, budgets and KPI targets are labelled as estimates.
6. Creator data is public profile data only.

---

## 11. Build plan (each step checked before the next)

| Step | Build | Check |
|---|---|---|
| 1 | Plugin + package skeleton: `.claude-plugin/`, `pyproject.toml`, `src/agency_growth/` (empty modules), `config/`, launcher, `.gitignore`, CI workflow; move/delete prototype files (section 12) | `claude plugin validate .`; `run_audit.py doctor` creates the env and prints JSON |
| 2 | `models/`, `config.py`, `paths.py`, `workflow/` + `init/status/validate` | pytest green |
| 3 | `analysis/` (matrix, scoring, budget, evidence) + `reporting/markdown.py` (ported from the tested prototype) + `matrix/score/check` | pytest green, same numbers as prototype |
| 4 | `integrations/http.py`, `research/website.py`, `shopify.py`, `structured_data.py`, `stack.py`, `socials.py` + `crawl/crawl-competitors` | fixtures pass; live run on 3 real sites (Shopify, WooCommerce, custom) |
| 5 | `integrations/browser.py`, `research/ad_library.py`, `google_ads.py`; `ytdlp.py`, `research/youtube.py` + `ads/youtube/setup` | fixtures pass; live check on 2 brands; clean exit 3 without browser |
| 6 | `reporting/html.py`, `excel.py` + `render` | renders sample audit; opens in browser and Excel |
| 7 | References (9), templates (3) | every agent reading list resolves |
| 8 | Agents (9) | frontmatter parses; each output file has exactly one writer |
| 9 | SKILL.md (ChatGPT core verbatim + how-to-execute) | every stage covered |
| 10 | README, CHANGELOG; local install `/plugin marketplace add C:\Users\ADMIN\Downloads\agency-growth-intelligence` | command and `agency-growth:*` agents appear |
| 11 | **Pilot** on one real brand, 4 competitors | all files produced; confirm agent naming; fix failures; note time/cost |
| 12 | Full run, 12 competitors, different industry | evidence verdict Ready / With caveats; team review |
| 13 | Push to your GitHub (you choose public/private) | install from GitHub on a second machine and run one audit |

Later: FastAPI/MCP layer importing the same package (ChatGPT, dashboard); feeding campaign results back into playbooks and weights.

---

## 12. Migration from the current prototype

| Current | Action |
|---|---|
| `.claude/skills/brand-growth-audit/SKILL.md` | rewrite → `skills/brand-growth-audit/SKILL.md` |
| `references/strategy-library.md` | rename/extend → `growth-frameworks.md` |
| `references/research-methodology.md` | trim (channel parts → 4 channel references) and move |
| `references/scoring-framework.md` | update (numbers → `scoring_config.yaml`) and move |
| `references/industry-playbooks.md` | move |
| `scripts/audit.py` | port logic into `workflow/` + `analysis/` + `reporting/markdown.py` (tests carried over), then delete |
| `templates/final-report.md`, `roadmap.md` | rename → `final_report.md`, `90_day_roadmap.md` |
| `templates/brand-profile.md`, `competitor-profile.md` | delete (formats move into agent files) |
| `.claude/agents/bga-*.md` | rewrite → `agents/` with ChatGPT names; creator-scout merges into influencer-analyst |
| `install.ps1`, `install.sh`, `.claude/` | delete |
| `.gitignore`, `README.md` | update |

---

## 13. Decisions taken (change any before we build)

1. **Python = tools Claude runs**, no AI or paid API calls inside Python, so no keys and no `.env`.
2. **Claude builds all the code and tests**, step by step, with your review after each step.
3. **Distribution = Claude Code plugin from your GitHub repo**; plugin `agency-growth`, marketplace `agency-growth-intelligence`.
4. **Dependencies install automatically** on first run into a private environment (uv if present, else venv + pip). The ad-library browser is optional and installed on request.
5. **Per-dimension analysts** in parallel; default 12 competitors.
6. **Report = Markdown + HTML + Excel.**
7. **Python 3.10+.**
