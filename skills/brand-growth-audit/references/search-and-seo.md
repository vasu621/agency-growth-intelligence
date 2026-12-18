# Search, SEO, Google presence, reputation and the presence map (lever L10)

Read by: search-analyst (owner), brand-researcher (client scan), growth-director, evidence-auditor.

Some brands win on Google without posting much on Instagram: the brand name and the category searches lead to them
first. This file is how we measure that.

## 1. On-page SEO (tool)
`$AG seo <url> --brand <slug> --out research/<slug>/seo.json` reads robots.txt and the sitemap(s), counts URLs by
type (product / collection / blog / page), the newest blog post, checks the home page and up to 5 key pages
(title and description length, H1, canonical, noindex, schema types, images without alt, words) and asks Google
PageSpeed (mobile) for performance, LCP, CLS and the Lighthouse SEO score. `onpage_score` (0–100) is the share of
checks passed. Google often rate-limits PageSpeed without a key (HTTP 429): then the fields are null and a note says
so; use `mobile_lcp_seconds` from `brand-identity.json` (measured locally on slow 4G) instead, or open
pagespeed.web.dev for the client only. `scan-competitors` skips PageSpeed unless `--pagespeed` is given.

| Signal | Good |
|---|---|
| Title | 30–60 characters, brand + category words ("Demi-Fine Jewellery Online – Palmonas") |
| Description | 70–160 characters, unique per page |
| H1 | exactly one, descriptive |
| Schema | Organization on home; Product + Offer + AggregateRating on product pages; FAQPage / Article where relevant |
| Sitemap | products and collections listed; blog posts with recent lastmod |
| Blog | ≥ 4 posts a month, buying-intent topics (gifting, "how to", "best X under ₹Y") |
| Speed | see brand-and-website.md |

## 2. Google presence (agent, WebSearch / WebFetch)
Record each search as `(Verified: <search URL or result URL>, <date>)`. Results vary by location; India / English.

| Search | What to record |
|---|---|
| Brand name | Is the own site #1? Sitelinks? Knowledge panel? Instagram / marketplaces / news on page 1? Competitor or reseller ads on the brand name? Negative results (complaints) on page 1? |
| 5–10 category searches | e.g. "demi fine jewellery", "gold plated earrings online", "anti tarnish jewellery", "gifts for her under 2000". Who ranks top 10 (brand sites vs marketplaces vs blogs)? Where is the client? |
| Google Shopping | Does the brand show product listings for category searches? |
| Google Business profile | rating and review count (main store or brand) |
| News (90 days) | number of distinct press articles = share of voice |

**Search-led brand** (growth engine): owns its brand SERP, appears top 10 for several category searches, large fresh
blog and product schema — often with average social.

## 3. Reputation (agent)
Ratings with counts (Google, Amazon, Myntra, Nykaa, Play Store / App Store) and the top 3 praise and top 3 complaint
themes from reviews, Reddit, MouthShut, Trustpilot. Quote short phrases with URLs. A recurring complaint (tarnish,
delivery, refunds) becomes a **Fix** item and feeds L03 (reviews) and L16 (trust).

## 4. Presence map (agent + tool)
The tool fills what the files show (website socials, Instagram, Facebook, YouTube, Meta ads, Google ads, SEO). You add
what needs discovery in `research/<slug>/presence-extra.json`:
```json
{"brand": "<slug>", "collected_on": "YYYY-MM-DD", "source": "agent",
 "items": [{"channel": "myntra", "group": "marketplace", "present": "yes", "url": "https://www.myntra.com/<brand>",
            "size": "50+ products, top item 3,278 ratings", "activity": "listed", "evidence": "https://www.myntra.com/<brand>"}]}
```
Channels to check: amazon, flipkart, myntra, nykaa, ajio, tata_cliq, meesho (marketplace); blinkit, zepto,
swiggy_instamart (quick_commerce); android_app, ios_app (app); google_business (search); linkedin, pinterest,
threads, x, whatsapp_channel (social); stores (offline: count and cities). `present`: yes / no / unknown — "no" only
after you searched (cite the search). Then `$AG presence "<AUDIT_DIR>"` builds `presence.json` per brand and
`03b-presence-map.md`.

## 5. Ratings for the scorecard (`research/<slug>/ratings-search.json`)
Rows you rate 0–10 with a reason and an evidence URL: `seo`, `google_presence`, `reputation`, `marketplaces`,
`quick_commerce`. Rubrics: scorecard-rubrics.md.

## 6. Lever L10 SEO and content marketing
heavy = blog ≥ 4 posts/month or ≥ 300 articles with recent updates, schema on product pages, ranks top 10 for
several category searches; some = 1–2 of these; none = no blog / stale, not ranking. Evidence: sitemap URL, search URLs.
