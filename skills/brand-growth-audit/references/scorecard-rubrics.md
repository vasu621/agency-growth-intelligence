# Channel scorecard rubrics (0–10)

Read by: brand-experience-analyst, search-analyst, growth-director, evidence-auditor.

`$AG scorecard "<AUDIT_DIR>"` builds `08b-channel-scorecard.md/.json`: one row per channel, one column per brand
(client first), each 0–10, plus the best brand per row and the **gap** (best − client). Python computes a score from
the data where it can (column "auto"); an analyst rating in `ratings-*.json` replaces it (it must give a reason and
an evidence URL); any row can be rated, the analyst rating always wins. **All scores are 0–10.** The automatic
bands in the table are written on a 0–5 base and doubled by the tool (e.g. 4 → 8); analyst ratings are
given directly on 0–10. 0 = absent, 2 = present but weak, 6 = solid, 10 = category-leading.

| Row (`id`) | Auto score from | 5 = |
|---|---|---|
| `brand_identity` | analyst only (`ratings-brand.json`) | distinctive and consistent everywhere |
| `website_experience` | mobile LCP on slow 4G from `brand-identity.json` (≤6 s = 5, ≤10 = 4, ≤15 = 3, ≤25 = 2; PageSpeed score if no LCP), −1 for 2+ popups on load, +0.5 for 3+ trust markers (reviews, chat, COD, rating) | fast, clean, trusted, great product pages |
| `seo` | 60% `onpage_score`/20 + 40% blog (1,000+ posts = 5, 300+ = 4, 50+ = 3, any = 2; −1 if newest > 90 days, −1 more if > 1 year) | big fresh blog, full schema, strong on-page |
| `google_presence` | analyst only (`ratings-search.json`) | owns brand SERP + top 10 on most category searches |
| `reputation` | analyst only | ≥ 4.3★ with thousands of ratings, few complaint themes |
| `instagram` | average of: followers (log scale vs the largest in the set), posts/week (7+ = 5, 4+ = 4, 2+ = 3, 1+ = 2), breakouts in the sample (2 + count, max 5) | top followers and ER in the set, weekly breakouts |
| `facebook` | followers on a log scale vs the largest page in the set | large, active page |
| `meta_ads` | active ads (300+ = 4.5, 100+ = 4, 30+ = 3, 5+ = 2, 1+ = 1, 0 = 0), +0.5 when 40%+ of read ads run 30+ days | hundreds of ads, many long runners, steady testing |
| `google_ads` | Google Transparency count (1,000+ = 5, 200+ = 4, 50+ = 3, 1+ = 2, 0 = 0) | thousands of ads incl. Shopping |
| `creators_ugc` | L01 + L03 use (mapping below), +0.5 when 25%+ of Meta ads are creator partnership ads | continuous creator waves, whitelisted |
| `youtube` | median views of recent videos, log scale vs the best in the set. Public counts include views bought as YouTube ads: a very high median with few comments or subscribers usually means promoted videos; the social-media-analyst should say so and may rate the row in its notes | active channel with real views |
| `offer_proof` | analyst only (`ratings-business.json`, competitor-analyst): a clear offer (packages, prices or "from ₹", entry offer, guarantee) plus proof (named clients, case studies with numbers, reviews shown, certifications, partner badges) | priced packages and an entry offer on the first screen, 5+ named case studies, ratings and partner badges shown |
| `linkedin` | analyst only (`ratings-social.json`, social-media-analyst): followers, posting cadence, employee advocacy, thought leadership | active company page with growing followers and expert posts every week |
| `marketplaces` | marketplaces marked present in `presence-extra.json` (4+ = 5, 3 = 4, 2 = 3, 1 = 2, 0 = 0), else L11 use | listed widely with strong ratings |
| `quick_commerce` | quick-commerce apps present in `presence-extra.json` (2+ = 4, 1 = 3, 0 = 0) | on 2+ apps with gifting SKUs |
| `retention` | L12 use | WhatsApp + loyalty + referral running |
| `pr_community` | L13 use | regular press waves, community, drops |
| `offline` | L14 use | large, growing store network |

Lever-use mapping when only a lever rating exists: heavy = 8, some = 5, none = 1, unknown = blank (0–10).

Auto scores are relative to the brands in this audit (log scales use the largest brand in the set), so they compare,
they do not grade. **What's lacking** = rows sorted by `gap × lever fit` (fit from 09; before `score` has run, by gap
only, so run `scorecard` again after S5). The growth director turns the top rows into
Start / Do more / Fix items; rows where the client leads become Keep.

## Rating file format (`research/<slug>/ratings-<owner>.json`)
```json
{"brand": "<slug>", "ratings": {"brand_identity": {"score": 7, "reason": "...", "evidence": "https://..."}}}
```
