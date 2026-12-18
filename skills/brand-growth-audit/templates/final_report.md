# Brand Growth Audit: {Brand name}

> {One sentence: the single most important thing this brand should do in the next 90 days, and why.}

Audit ID {audit-id} · {date} · {brand URL} · objective: {sales/leads/awareness/launch} · budget: {₹/month or "scenarios"}
Evidence verdict: **{Ready / Ready with caveats / Not ready}** (see section 21)

<!-- Rules for the orchestrator:
- Keep every section heading below (the `check` command looks for them; numbering is optional).
- Summarise and link; do not paste whole stage files. Link files as `[03-competitor-intelligence.md](03-competitor-intelligence.md)`.
- Keep evidence tags on every fact you carry over: (Verified: url) (Reported: url) (Inferred) (Not found: where).
- Every recommendation = reason + execution steps + resources + measurable success criteria.
-->

## 1. Executive summary
- **Where the brand is today:** 3 bullets (positioning, strongest channel, biggest gap vs the best competitor, with scores from 08b) with tags.
- **What worked for comparable brands:** 3 bullets, each naming brands and their growth engine (from 07b) or social pattern (from 07).
- **What we recommend:** Start / Do more / Fix / Keep / Stop, one line each (from 09b), then the HIGH levers with fit score.
- **Expected outcome (estimate):** KPI targets for day 90.

## 2. Where your brand stands today
Presence table for the client only (channel | present | size | activity | evidence) from 03b / research/_client/presence.json, including marketplaces, quick commerce, apps, Google Business and stores. Then the client column of the channel scorecard next to the best competitor per channel (from 08b-channel-scorecard.md): channel | client | best brand | best score | gap. Close with 3 lines: where the client is already strong (Keep), where it is missing (Start), where it is present but weak (Fix / Do more). Source: 01b, 03b, 08b.

## 3. Brand diagnosis
Products, price band (from website.json price_stats), audience, business model, value proposition, current marketing stack (pixel, email/WhatsApp, reviews, COD), current social presence (followers, cadence, formats), strengths / weaknesses table. Source: 01-brand-profile.md.

## 4. Look & feel and website
Desktop and mobile screenshots of the client next to the 2–3 best competitors (`![](research/<slug>/brand-mobile.jpg)`), fonts, colour palette, tone of headlines, first-screen clarity, popups, mobile speed on slow 4G, trust markers, checkout friction. Table: brand | look & feel score | website score | what they do better. Then the brand-experience-analyst's **What to change** table from 04b in full (fonts to keep / remove by name, palette hex codes, new headline and button text, proof to add, speed targets), each with the competitor that does it better. Source: 04b-brand-and-website.md, research/*/brand-identity.json.

## 5. Search and SEO
Who comes first on Google for the category searches and the brand name, on-page score, blog size and freshness, reviews and ratings, Google Business profile. Name brands that win on search with weak social, and brands strong on social with weak search, and what that means for the client. Then the search-analyst's **What to change** table from 05b (pages to create, titles to rewrite, 10 article titles, review plan). Source: 05b-search-and-seo.md, research/*/seo.json.

## 6. Market analysis
Category size/growth signals (Reported), demand drivers, seasonality and key dates (festivals, sale events), channel landscape, where the white space is. Source: 02-market-research.md.

## 7. Competitor intelligence
Table: brand | group | price band | positioning | strongest growth lever | growth signal (tagged). Then 4–6 short notes on what the best brands do differently. Presence map summary (03b): which channels nearly everyone uses, and which only the leaders use. Source: 03, 03b.

## 8. Competitor comparison matrix
Paste the matrix table (● heavy ◐ some ○ none ? unknown) from 08-competitor-matrix.md, plus the channel scorecard table from 08b (0–10). Then 3 bullets reading them: what nearly everyone does (table stakes), what the fastest growers do that others don't, where the client lags.

## 9. What worked for each competitor and why
One row per brand from 07b-growth-engines.md: brand | main growth engine (SEO-led, reels-led, creator-led, ads-led, marketplace-led, celebrity, offline, community, AI content, offers) | evidence | why it worked | weak channels | fits the client (yes / test / no). Then 3–4 lines on the patterns: e.g. "brands that rank first on Google post little on Instagram", "brands with weak websites sell through Instagram and marketplaces".

## 10. Social media analysis
Meta table, client vs comparables (from research/*/meta-insights.md): Instagram followers | Facebook followers | IG posts/week | reel share | engagement rate | collab vs own-post likes | active Meta ads | FB+IG / IG-only / FB-only ads | creator partnership ads. Then breakout formats/themes (social-growth.json) and what the Instagram-vs-Facebook split means for this client. Content pillars that work in the category. YouTube/Shorts read. Source: 04.

## 11. How comparable brands got their social growth
For each deep-dive brand: 3–5 line growth story (hike period, what changed, evidence) → named pattern. Then the 2–3 replicable playbooks for this client, ranked, each with a 30-day test and KPIs. Source: 07-social-growth-playbooks.md.

## 12. Influencer strategy
Tier mix and why, competitor creator patterns, shortlist summary (top 10 from 06, full list in Excel "Creators"), brief, budget range (estimate), usage rights / whitelisting, ASCI disclosure.

## 13. AI content and production strategy
What to shoot vs generate with AI (Higgsfield etc.), monthly content calendar volume by format, 3–5 creative concepts with hooks, production resources. Source: 10-creative-strategy.md.

## 14. Performance marketing strategy
Competitor ad activity (active ads, long runners, formats, CTAs, landing pages from ads summaries), recommended Meta and Google structure, creative testing cadence, landing page fixes, benchmark ranges (estimate). Source: 05.

## 15. What's lacking and what to do
From 09b-action-plan.md, five groups: **Start** (channels or tactics the client does not use and the best competitors do), **Do more** (in use but below the best), **Fix** (present but broken: website speed, SEO issues, inconsistent look), **Keep** (where the client leads), **Stop** (spend or effort with no evidence of return). Each item: gap or score from 08b, reason with evidence, first 3 steps, monthly budget (estimate), KPI. Then paste the **Master list: everything to change** table from 09b in full (every element with score, best competitor, the specific change, effort, impact, owner, week); this is the page the client acts on.

## 16. Recommended growth opportunities
All HIGH and MEDIUM levers: for each, reason, execution steps, resources (people/tools/₹), success criteria.

## 17. Priority scoring and justification
The full scoring table from 09-strategy-prioritization.md (17 levers, fit, priority, confidence) and 2–3 lines on why the top levers won and why any capped "Medium (Test)" levers are tests.

## 18. Budget allocation scenarios
Budget table from 09 (₹1L / ₹3L / ₹10L and the client's budget). Explain the split rule in one line. Labelled estimate.

## 19. 30/60/90-day execution roadmap
Condensed from 11-90-day-growth-roadmap.md: per phase the goals, key actions with owners, deliverables, and the go/no-go checkpoint.

## 20. KPIs and measurement framework
Table: KPI | baseline (tagged or "to measure in week 1") | day-30 | day-60 | day-90 target (estimate) | tool/source. Plus tracking setup (pixel/CAPI, UTMs, GA4 events, creator codes) and the weekly review ritual.

## 21. Evidence and confidence
Verdict and reasons from 12-evidence-check.md, totals table, the 3 weakest assumptions and how to validate them in week 1.

## 22. Appendix
Links to every file in the audit folder, list of comparable brands with URLs, method notes, what could not be researched and why.
