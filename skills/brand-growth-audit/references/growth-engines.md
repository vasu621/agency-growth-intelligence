# Growth engines: what drives each brand, and why it works for that brand

Read by: growth-pattern-analyst (writes `07b-growth-engines.json/.md`), growth-director, creative-strategist.

Every brand grows mainly through one or two engines. Name them from evidence, not from what the brand says.

| Engine (`id`) | Signs in the data | Typical fit |
|---|---|---|
| `search_seo` | owns brand SERP, top 10 for category searches, big fresh blog, product schema, often average social | considered purchases, gifting, high-intent categories |
| `instagram_content` | high posting cadence, own reels are the breakouts, strong ER on own posts | visual products, trend-driven categories |
| `creators` | many co-authored / creator posts, creator partnership ads, codes per creator | new or mid-size brands, ₹500–5,000 products |
| `celebrity` | ambassador/co-founder, launch moments, follower steps after announcements | mass reach, trust for premium price points |
| `performance_ads` | hundreds of active Meta ads, many long runners, catalog ads, Google Shopping | catalogue brands with good margins |
| `marketplace` | strong ratings and ranks on Amazon/Myntra/Nykaa, weak own site | price-led, wide catalogues |
| `quick_commerce` | Blinkit/Zepto listings, gifting moments, low-ticket SKUs | impulse and gifting under ₹1,500 |
| `offline_retail` | store count growth, store events, "visit your nearest store" content | trust categories, wedding / jewellery |
| `community_pr_drops` | collections as events, waitlists, sell-outs, press waves, Shark Tank-type moments | strong founders, collectible products |
| `ai_content` | many AI-labelled posts/ads that perform at or above own average | fashion visuals, fast-testing brands (rarely primary) |
| `offers_discounts` | permanent B1G1 / bundles / deep MRP gaps drive most ads and posts | price-sensitive mass segments (risky for premium) |
| **B2B / services** | | |
| `local_reviews` | hundreds of Google reviews at 4.5+, locality pages ("CCTV installation in Whitefield"), map-pack presence | local services, installers, clinics |
| `linkedin_thought_leadership` | founder / expert posts, LinkedIn followers growing, events and reports shared | enterprise IT, consulting, B2B SaaS |
| `partner_ecosystem` | OEM partner badges (Cisco, Microsoft, Tata), co-marketing, partner-sourced deals and case studies | integrators and resellers |
| `case_studies_proof` | named client logos, case studies with numbers, certifications, analyst rankings (Gartner) | high-ticket, risk-averse buyers |
| `directories_listings` | IndiaMART / Justdial / Clutch / Sulekha listings with ratings and many enquiries | SMB buyers searching for vendors |
| `outbound_sales` | sales team hiring, tender / GeM listings, account-based campaigns; little public marketing | enterprise and government accounts |
| `events_tenders` | trade shows, partner events, government tenders and empanelments | infrastructure, public sector |

For a B2B client, use the B2B engines first; a consumer engine (e.g. `instagram_content`) is primary only with
clear evidence. "Fits the client" is judged against the client's size and buyers (SMB offices vs enterprise).

## File format: `AUDIT_DIR/07b-growth-engines.json`
```json
{"brands": [
  {"slug": "giva", "primary": "celebrity", "secondary": ["performance_ads", "offline_retail"],
   "evidence": [{"observation": "...", "source": "https://...", "tag": "Verified"}],
   "why_it_works": "Silver at ₹2–3k needs trust; a celebrity + 300 stores gives it; catalog ads convert the demand.",
   "weak_channels": ["ai_content"],
   "lesson_for_client": "Copy the launch-moment structure with the celebrity the client already has.",
   "fits_client": "yes", "levers": ["L13", "L06"]}
]}
```
`fits_client`: `yes` (do it), `test` (small test first), `no` (does not fit: say why: price band, audience,
budget, stage). Include the client too (`slug: "_client"`, `fits_client` omitted): its current engine is the
starting point.

## Writing `07b-growth-engines.md`
Table: brand | primary engine | secondary | proof (1 line + URL) | why it works for them | lesson for the client |
fits? Then 3–5 lines: which engines win in this category, which the client already has, which it lacks, and which
it should not copy (with the reason).
