# Changelog

## 0.5.1 (2026-12-18)
- Dashboard redesigned as tabs: Overview, Instagram, Facebook & Meta ads, Google Ads, Google search, LinkedIn,
  Look & feel and Plan. Each channel tab has a Focus / Test / Skip verdict, the brand's own numbers, a competitor
  table, best posts and ads, what to do and what not to do.
- Plain-language layer: the orchestrator writes `dashboard-plain.json` (what / why / why not, one number per reason,
  no jargon). The dashboard shows it first and keeps exact specs under "Exact details for your team". Without the
  file the dashboard falls back to the tabbed layout built from the audit files.
- Look & feel tab: side-by-side fonts, colour swatches, load time, page size and screenshots, plus a
  "Now / Change to / Why" table.

## 0.5.0 (2026-12-18)
- Faster: about 45–55 min for a full audit (was ~90). 8 comparable brands by default (was 12), 3 deep dives.
- `--quick`: 5 brands, 2 deep dives, half depth per brand, about 25–35 min.
- Stages run side by side: the scan runs in the background while 4 analysts start; brand-experience and search
  analysts start when the scan ends; growth patterns start once social and ads are done; creative plan, roadmap
  and evidence check run together. Look & feel scan uses 3 browsers at once.
- New `check-sites` command after S2: every competitor URL must open and show that brand (catches parked or wrong
  domains before any research is spent on them).
- New `draft-report` command: Python writes the final report's headings and all data tables; Claude only writes the
  marked summary parts. `render` reports `unwritten_parts`.
- New `DASHBOARD.html`: a one-page, plain-language dashboard of the whole audit, built by `render`.
- Every agent has a hard tool-call limit; failing sites are skipped after two tries.

## 0.4.2 (2026-12-18)
- Up-to-date plugin and marketplace descriptions (0-10 scores, At a glance page, B2B support).

## 0.4.1 (2026-12-18)
- Final chat reply: send the HTML, Excel and Markdown reports into the chat when a SendUserFile tool is
  available (cloud and desktop chat, Claude Code with remote follow), not only their paths.

## 0.4.0 (2026-12-18)
- New `summary` command and `00-at-a-glance.md/.json`: overall score, scores by broad topic (0–10, weighted for
  B2B or consumer brands), top 15 actions from the master list, what worked for similar brands. `render` puts it
  at the top of the HTML report and as the first Excel tab; Claude's final chat reply shows it.
- All scores 0–10. New scorecard row `offer_proof` (competitor-analyst, `ratings-business.json`); LinkedIn row.
- B2B growth engines (local reviews, LinkedIn, partner programmes, case studies, directories, outbound, tenders).
- Every analyst ends with a concrete "What to change for the client" table; 09b has one master list; Excel tab
  "What to change". 01b opens with quick scores and actions.
- Scorecard: benchmark only against competitors whose growth engine fits the client; rows nobody uses are
  ignored; a dead Facebook page scores 0.
- Fixes: relative sitemap URLs (crash), escaped pipes in markdown tables.

## 0.3.0 — 2026-12-18
Full brand presence audit, client first.
- New flow: the client is researched first (S1) and summarised in `01b-where-you-stand.md` (S1b) before competitors.
- `brand-identity <url>`: desktop, full-page and mobile screenshots; heading / body / button fonts; colour palette by
  painted area; logo; headlines and button texts; popups on load; mobile speed in local Chromium on slow 4G with 4×
  CPU (LCP, CLS, load time, page weight, requests).
- `seo <url>`: robots.txt, sitemaps (large sitemap indexes sampled per type and extrapolated), products / collections /
  blog counts, newest blog post, home + key pages (title and description length, H1, canonical, noindex, schema types,
  alt text), Google PageSpeed when available, on-page score 0–100 and grouped issues.
- `scan-competitors <audit>`: crawl + SEO + brand identity for every brand (sites in parallel, browser one at a time).
- `presence <audit>`: every brand × every channel from collected data + analysts' `presence-extra.json`
  (marketplaces, quick commerce, apps, Google Business, stores) → `presence.json`, `03b-presence-map.md`.
- `scorecard <audit>`: 16 channels scored 0–5 per brand (automatic from data, analyst ratings in `ratings-*.json`
  win), best brand per channel, client gap ranked by gap × lever fit → `08b-channel-scorecard.md/.json`.
- 17 levers: L16 Website experience and conversion, L17 Brand identity and creative consistency (new
  brand-experience-analyst); L10 SEO moves to the new search-analyst. L03 renamed "UGC, reviews and testimonials".
- Growth engines per brand (`07b-growth-engines.json`, validated): SEO-led, reels-led, creator-led, ads-led,
  marketplace-led and more, with evidence, why it worked and fit for the client.
- Action plan `09b-action-plan.md`: Start / Do more / Fix / Keep / Stop. The chat answer ends with it.
- `where-you-stand <audit>`: the client's facts on one page (`01b-where-you-stand.md`); the orchestrator adds the
  read under "First read", which survives rebuilds.
- `validate` reports `missing_by_owner` (which agent must redo which brands and files); `scan-competitors` retries
  brands whose earlier scan failed.
- Excel Summary lists the biggest gaps vs the best competitor; priority counts now cover all 17 levers (they stopped
  at row 20 before). Evidence totals skip the generated presence map and scorecard.
- Final report: new sections "Where your brand stands today", "Look & feel and website", "Search and SEO", "What
  worked for each competitor and why", "What's lacking and what to do". HTML embeds screenshots and shows colour
  chips next to hex codes; Excel adds Scorecard, Presence, Growth engines, Brand identity (colour cells), SEO sheets.

## 0.2.0 — 2026-12-18
Meta insights for Instagram + Facebook.
- Meta Ad Library reader now uses the page's structured data and the **brand-only view** (`view_all_page_id`):
  exact active-ad count, Facebook page likes, platforms per ad (Facebook / Instagram / Threads / WhatsApp),
  formats (catalog, multi-version, video, image), creator partnership ads, Meta's AI/digital-media label.
  `ads meta --page-url/--page-id/--max-ads`.
- New `facebook <page-url>`: public page followers / following.
- New `meta-insights <research/slug | audit>`: Instagram vs Facebook audience table, organic cadence, Meta ads by
  platform, creator partnership ads, signals → `meta-insights.json/.md`; Excel sheet "Meta (IG + FB)".
- Instagram posts: `ai_label`, `author`; signals for collab-vs-own likes and sparse data.
- `setup --facebook-login` / `--facebook-logout`: one manual login per computer; the saved session lets `facebook`
  read recent page posts (reactions, comments, shares, views). No password is stored; the session lives in
  `~/.agency-growth/sessions/`, never in the repo. `doctor` shows whether a session is saved.
- Follower history with gaps longer than a month (e.g. year-end values) is shown as average monthly growth and is
  never flagged as a hike month. Creator partner names are merged across spellings (@mostlysane = MostlySane).
- Launcher reinstalls when code changes (source fingerprint), not only on version bumps.

## 0.1.0 — 2026-12-18
First build.
- `/brand-growth-audit <url> [context]` skill (ChatGPT master prompt kept verbatim + orchestration).
- 10 subagents incl. the new growth-pattern-analyst (reverse-engineers social growth spikes).
- Python package `agency_growth`: crawl (Shopify catalogue, JSON-LD, tech stack, socials, offers), Meta Ad Library and
  Google Ads Transparency readers (optional Playwright), YouTube stats (yt-dlp), Instagram social-growth analysis,
  validate, matrix, score + budget, evidence check, HTML + Excel report.
- 10 reference files, 3 templates, 2 YAML configs, 22 offline tests, GitHub Actions CI.
