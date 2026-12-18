# Research methodology

Read by: ALL agents (brand-researcher, market-researcher, competitor-analyst, social-media-analyst, performance-analyst, influencer-analyst, growth-pattern-analyst, growth-director, creative-strategist, evidence-auditor).

These rules are not optional. The evidence-auditor checks every file against them and `$AG check <audit-dir>` counts the tags.

---

## 1. Evidence tags

Every fact in every `.md` file carries exactly one tag. Every `evidence[]` entry in a JSON file carries a URL.
In `levers-*.json` an evidence entry is `{"observation", "source": "https://…", "tag": "Verified" | "Reported"}`:
`tag` defaults to Verified (you saw it on the page); set `"Reported"` for claims made by the brand, a founder or
the press (revenue shares, growth figures). The matrix and scoring print the tag you give.

| Tag | Use when | Needs URL | Example |
|---|---|---|---|
| `(Verified: <url>)` | You saw it yourself on the page, or a Python command produced it (the URL is in that JSON's `url` / `source`) | Yes | "Runs 46 active Meta ads, 9 of them for 30+ days (Verified: https://www.facebook.com/ads/library/?q=example%20jewels&country=IN)" |
| `(Reported: <url>)` | A third party says it: press, founder interview, case study, Tracxn/Entrackr/Inc42/YourStory, podcast | Yes | "FY24 revenue ₹X crore (Reported: https://inc42.com/...)" |
| `(Inferred)` | Your judgement from observed facts. Say what it is based on | No (cite the facts it rests on nearby) | "Collab reels drive most reach: 5 of 7 breakouts were collabs (Inferred)" |
| `(Not found: <where we looked>)` | You looked and found nothing | No | "(Not found: Meta Ad Library IN for 'Brand X' and page 'brandx.official', 2026-12-18; Google Ads Transparency for brandx.com)" |

Rules:
1. A Python-produced number is Verified only if you cite the URL stored in its JSON (`url`, `source`, post `url`). Write the JSON path too when helpful: "(Verified: https://..., research/example-jewels/ads-meta.summary.json)".
2. A screenshot or Chrome view of a public page is Verified with that page URL.
3. Social Blade follower history is Verified for "Social Blade shows …" and Reported for the underlying follower count (third-party estimate). Write: "Social Blade shows +180k followers in Mar 2025 (Verified: https://socialblade.com/instagram/user/<handle>)".
4. A founder saying "Instagram built our brand" in an interview is Reported, not Verified.
5. One tag per claim. If a sentence has two claims from two sources, give two tags.
6. Benchmarks, budgets, rate cards, KPI targets and cost figures are labelled **estimate** (e.g. "CPM ₹120–220 (estimate)"). They never carry Verified.

## 2. The causal-claim rule

| Allowed | Condition | Example |
|---|---|---|
| "Uses X heavily / regularly / rarely" | From observation, with count and source | "Posts 18 reels/month, 70% of last 24 posts are reels (Verified: <profile url>)" |
| "X grew because of Y" | ONLY if a source says so; quote it and tag Reported | "Founder credits Shark Tank for a 10× jump in orders (Reported: <url>)" |
| "X's growth coincided with Y" | Default wording for timeline links you observed | "The Mar 2025 follower hike coincided with 11 creator collab posts and 23 new Meta ads (Inferred)" |
| "X likely works for them" | Long-running ads, repeated formats, breakouts | "The UGC unboxing ad has run 94 days, a probable winner (Inferred)" |

Never write: "went viral because", "drove sales", "caused", "led to", "resulted in", "thanks to" without a Reported source.

## 3. Tool order and fallbacks

Always try in this order and stop at the first that works:

1. **Python command** (`$AG crawl`, `$AG ads meta`, `$AG ads google`, `$AG ads analyze`, `$AG youtube`, `$AG social-growth`). Structured, dated, reproducible.
2. **Firecrawl** (`firecrawl_search`, `firecrawl_scrape`). Public pages, search results, press.
3. **WebSearch / WebFetch**.
4. **Claude in Chrome**: only for public pages that need a real browser (Ad Library, Instagram public profiles of deep-dive brands). Human speed, no logins to third-party accounts.
5. **Semrush** (only if connected): organic traffic, keywords, paid search.

### Exit codes from `$AG`

| Code | Meaning | What you do |
|---|---|---|
| 0 | OK | Use the JSON. For `crawl`, still check `"blocked": true` (a blocked site can exit 0) |
| 1 | Invalid input / data | Read the error, fix the input or your JSON, rerun once |
| 2 | Network error / blocked | Fall back to Firecrawl scrape of the same URL. Note "crawl blocked, used Firecrawl" in the md |
| 3 | Optional tool unavailable (headless browser not installed) | Read the same public page yourself (Chrome → Firecrawl) and write the **same JSON shape** with `"source": "chrome"` or `"firecrawl"` |
| 4 | Launcher could not install the environment | Stop and report to the orchestrator; do not fake JSON |

Fallback JSON must still validate: run `$AG validate <audit-dir>` after writing it. Leave unknown fields `null` (never `0` when you mean "unknown").

## 4. Files, names and dates

- Audit folder: `outputs/<brand-slug>/<YYYY-MM-DD-HHMM>/` (given to you as the audit dir).
- Slugs: lowercase `a-z0-9` and hyphens (`the-souled-store`, `giva`). The client is always `_client`.
- Per-brand raw data lives in `research/<slug>/`:

| File | Writer | Shape |
|---|---|---|
| `website.json` | `$AG crawl` / `scan-competitors` | WebsiteSnapshot |
| `brand-identity.json`, `brand-desktop.jpg`, `brand-desktop-full.jpg`, `brand-mobile.jpg` | `$AG brand-identity` / `scan-competitors` | BrandIdentity |
| `seo.json` | `$AG seo` / `scan-competitors` | SeoReport |
| `presence-extra.json` | brand-researcher (client), search-analyst (competitors) | PresenceMap |
| `presence.json` | `$AG presence` | PresenceMap (computed) |
| `ratings-brand.json`, `ratings-search.json` | brand-experience-analyst, search-analyst | RatingFile |
| `ads-meta.json`, `ads-google.json` | `$AG ads …` or agent fallback | AdLibraryResult |
| `ads-meta.summary.json`, `ads-google.summary.json` | `$AG ads analyze` | AdSummary |
| `youtube.json` | `$AG youtube` | ChannelStats |
| `instagram.json` | social-media-analyst / growth-pattern-analyst | InstagramData |
| `social-growth.json`, `social-growth.md` | `$AG social-growth` | computed |
| `profile.md`, `social.md`, `ads.md`, `influencers.md` | the matching analyst | notes |
| `growth-story.md` | growth-pattern-analyst | template in social-growth-patterns.md |
| `levers-business.json`, `levers-social.json`, `levers-paid.json`, `levers-influencer.json`, `levers-search.json`, `levers-brand.json` | owning analyst | LeverFile |

- Every JSON you write has `collected_on: "YYYY-MM-DD"` (or `researched` in levers files) and a `source`.
- Every md file starts with: `Collected: YYYY-MM-DD · Agent: <name> · Sources checked: <n>`.
- Write absolute dates. "Last month" becomes "Nov 2026". Ad durations count from the ad's `start_date` to the collection date.
- One file, one writer. Never edit another agent's file; add notes to your own.
- Write per-brand files as you go (resume-friendly). If a file already exists and validates, skip that brand.

## 5. Tool-call budget and stop rules

| Agent | Budget (approx. calls) | Typical split |
|---|---|---|
| brand-researcher | 30 | 3 Python + 10 site/press + 10 social + 7 marketplace/reviews |
| market-researcher | 40 | 15 discovery searches + 20 checks (site, IG, growth signal) + validate |
| competitor-analyst | 40 | ~3 per competitor (website.json read is free) |
| social-media-analyst | 40 | ~3 per competitor; more on the client |
| performance-analyst | 40 | 2 Python per brand + analyze + spot checks |
| influencer-analyst | 40 | ~1.5 per competitor + ~15 for the creator shortlist |
| growth-pattern-analyst | 40 | ~10 per deep-dive brand (Social Blade, profile, 3–6 posts, press, ads) |
| growth-director | 15 | reading files + validate + score |
| creative-strategist | 15 | reading files + 3–5 reference checks |
| evidence-auditor | 25 | `check` + re-open 10–15 key URLs |

Stop rules:
- **Per fact:** 3 attempts across at least 2 tools, then write `(Not found: …)` and move on.
- **Per brand:** stop when its levers file has every owned lever set (`heavy` / `some` / `none` / `unknown`) and each heavy/some has a URL.
- **At 80% of budget:** stop opening new sources; finish files with what you have; mark gaps `unknown` + `(Not found: …)`.
- Never loop on a blocked site. Blocked twice = blocked.
- Prefer breadth (all brands covered at basic depth) over depth on one brand, except for growth-pattern-analyst on deep-dive brands.

## 6. Writing `(Not found: …)`

Name the place, the query and the date. A reader must be able to repeat the search.

- Good: `(Not found: Meta Ad Library, country IN, queries "Brand X" and "brandx.official", 2026-12-18)`
- Good: `(Not found: Google search "Brand X funding OR revenue" + Tracxn + Entrackr, 2026-12-18)`
- Good: `(Not found: Social Blade page exists but shows no history before Sep 2026)`
- Bad: `(Not found)`, `(No data)`, `(N/A)`.

`none` vs `unknown` in levers files: `none` = you checked the right place and it is absent. `unknown` = you could not check (blocked, out of budget).

## 7. Never invent numbers

- No guessed likes, views, followers, revenue, ad spend, ROAS, CAC, creator fees as facts.
- Missing numbers stay `null` in JSON and "not visible" in md.
- Ranges you estimate are labelled `estimate` and say what they rest on ("based on 3 public rate cards" or "agency experience").
- Ad Library does not show spend for commercial ads in India: never state a competitor's ad spend as fact. "Spend intensity looks high (46 active ads, 9 new in 30 days) (Inferred)" is fine.
- Round only when the source rounds ("1.2M followers" stays 1.2M, not 1,200,000 as if exact).

## 8. What "done" means for an agent

1. Every file in your stage's list exists (see `config/research_config.yaml` stages).
2. Per-brand files exist for every brand you own (or a note saying why not).
3. `$AG validate <audit-dir>` returns no errors for your JSON files.
4. Every lever you own is set for every brand; every heavy/some has ≥1 `{observation, source}` with an `https://` URL.
5. Every md fact is tagged; gaps use `(Not found: …)`.
6. Your stage summary file opens with a 3–5 line TL;DR and ends with "Open questions / gaps".
7. You return a short message to the orchestrator: files written, brands covered, gaps, calls used.

## 9. Ethics and data limits

- **Public data only.** Public websites, public social profiles and posts, Meta Ad Library, Google Ads Transparency Center, public YouTube, press, Social Blade public pages.
- **No private or undocumented APIs**, no scraping tricks, no CAPTCHA bypass, no paywall bypass, no fake accounts.
- **No logins** to third-party accounts. Claude in Chrome may use the user's own browser only to view public pages; do not like, follow, comment, DM or click "Send message".
- **Human speed.** Instagram via Chrome only for deep-dive brands, max 24 posts per brand, pauses between pages. Python already rate-limits (1 req/s per domain, robots.txt respected).
- **Creators:** only public profile stats (handle, follower count, public engagement, niche, public contact/business email shown on the profile). No personal phone numbers, home city beyond what the profile states, family details, or minors' data.
- Do not download or republish competitors' creative assets; link to them.
- If a page says "do not scrape" or robots.txt disallows it, use another source.
