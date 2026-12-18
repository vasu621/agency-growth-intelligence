# Performance marketing

Read by: performance-analyst (S3: `research/<slug>/ads-meta.json`, `ads-google.json`, `*.summary.json`, `ads.md`, `levers-paid.json`, `05-performance-marketing.md`), growth-director (S5/S7: paid budget and roadmap).

Also read: research-methodology.md (exit codes, no spend claims), influencer-marketing.md §6 (partnership ads).

---

## 1. Collecting ad data (per brand, ~3 calls)

```
$AG ads meta "<brand or page name>" --country IN --out research/<slug>/ads-meta.json
$AG ads google <domain> --region IN --out research/<slug>/ads-google.json
$AG ads analyze research/<slug>/ads-meta.json      # writes research/<slug>/ads-meta.summary.json
$AG ads analyze research/<slug>/ads-google.json    # writes research/<slug>/ads-google.summary.json
```

- Use `facebook_page` from `competitors.json` as the query when present (exact page name avoids unrelated advertisers).
- **Exit 3** (browser not installed): open the public library yourself (Chrome first, else Firecrawl):
  - Meta: `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IN&q=<brand>&search_type=keyword_unordered`
  - Google: `https://adstransparency.google.com/?region=IN&domain=<domain>`
  Then write the **same JSON shape** (AdLibraryResult) with `"source": "chrome"` or `"firecrawl"`, `url` = the library URL, and as many `ads[]` as you can read (start date, format, CTA, landing URL, text). Run `ads analyze` on it.
- **Exit 2** or `available: false`: retry once later; then fallback as above. Still nothing → L08/L09 `unknown` + `(Not found: …)`.
- Check the advertiser is the right page (logo, page name, landing domain). Brands may run ads from several pages (brand, founder, marketplace store): note all.

## 2. Reading `ads-meta.json` and the `.summary.json`

| Summary field | Meaning | How to read |
|---|---|---|
| `total_active` | Count shown by the library | Scale of the ad programme (not spend) |
| `ads_read` | Ads actually parsed | If ≪ total_active, say the analysis covers a sample |
| `long_runners` (`long_runner_days` = 30) | Active ads running ≥30 days | **Probable winners**: brands rarely keep paying for losing ads (Inferred) |
| `top_long_runners` | Oldest active ads with details | Study each: hook, format, offer, creator/UGC, landing page |
| `oldest_active_days` | Age of oldest live ad | >180 days = evergreen winner |
| `new_last_n_days` (`recent_days` = 30) | Ads started in last 30 days | **Testing velocity**. ÷ total_active: >30% = aggressive testing; <10% = static account |
| `format_mix` | video / image / carousel / dco / text / unknown | `dco` = dynamic creative or catalogue ads (Inferred); heavy video = reels-first |
| `cta_mix` | Shop now, Learn more, Send WhatsApp message, Sign up, Book now… | Funnel intent (section 3) |
| `landing_domains` | Where clicks go | Own site vs marketplace vs WhatsApp vs lead form |
| `launch_months` | YYYY-MM → ads started | Bursts = sale/launch periods; align with hike months in `social-growth.json` |

Also read individual ads: `creative_note` (UGC, creator, model, product, offer), `variants` ("N ads use this creative" = scaled concept), `platforms` (instagram-only vs all).

Write facts like: "9 of 46 active ads have run ≥30 days; the oldest (212 days) is a creator try-on reel with 'Shop now' to a bestseller collection (Verified: <ad library url>) → probable winner (Inferred)".

Never state spend, ROAS or results of a competitor's ads as fact. The Ad Library does not show spend for commercial ads in India.

## 3. Inferring funnel and campaign structure

| Observation | Likely structure (Inferred) |
|---|---|
| Many `dco`/catalogue-style ads, product-grid creatives | Advantage+ sales/shopping or catalogue (DPA) retargeting |
| Same video in many variants, multiple hooks | Creative testing in one campaign (often Advantage+) |
| Creator names as advertiser / "with <Brand>" | Partnership ads (whitelisting) |
| CTA "Send WhatsApp message", `wa.me` landing | Click-to-WhatsApp: conversational commerce, COD/high-ticket, leads |
| CTA "Sign up"/"Get quote", no landing URL | Lead ads with instant forms (services, real estate, edtech) |
| Landing to Amazon/Myntra/Nykaa | Marketplace sales push / ranking support |
| Landing to collection/quiz/LP rather than home page | Mature funnel, CRO focus |
| Offer-heavy text in `launch_months` bursts | Sale-period scaling (EOSS, Diwali, Big Billion Days, Valentine's, Raksha Bandhan, Akshaya Tritiya, wedding season) |
| Few ads, all > 90 days, none new | Low-maintenance always-on, little testing |

### Google Ads Transparency

- `formats_seen` text → Search; image → Display/Demand Gen; video → YouTube.
- Shopping/PMax product ads are often not shown in the Transparency Center. Spot-check 1–2 non-brand product queries on Google (note that results are personalised; tag what you saw with the search URL and date).
- Brand-term defence: search the brand name; competitor ads on it = brand bidding by rivals.

## 4. Landing page checklist (client and top competitor landing pages)

- [ ] Message match: ad promise = headline above the fold.
- [ ] Load under ~3 s on mobile 4G; no heavy pop-up before content.
- [ ] Price, offer and COD/free-shipping visible above the fold.
- [ ] Social proof near CTA: rating, review count, UGC, "10,000+ customers" (only if true).
- [ ] Product video / try-on / size guide; real photos for detail-critical categories.
- [ ] One primary CTA; sticky add-to-cart on mobile.
- [ ] Trust: returns, warranty, certifications (BIS hallmark, FSSAI, dermatologist-tested), secure payment badges, UPI.
- [ ] Checkout: COD, UPI, prepaid discount, one-click checkout (GoKwik / Shiprocket / Razorpay Magic), address autofill.
- [ ] WhatsApp chat for high-ticket or doubts.
- [ ] Tracking: Meta Pixel + Conversions API, GA4, UTM consistency (check `website.json → stack.analytics`).

## 5. Meta structures to recommend

| Structure | When | Notes |
|---|---|---|
| Advantage+ sales (shopping) campaign | D2C with ≥ ~50 purchases/week possible and a pixel with history | Broad targeting; creative is the targeting; 10–30 creatives |
| Manual prospecting (broad + interest test) | New accounts, low budget | 1–2 campaigns; CBO; 3–6 creatives per ad set |
| Catalogue / DPA retargeting | ≥ ~50 SKUs, decent traffic | Viewed/added-to-cart 1–14 days |
| Partnership ads | Creator content exists | Test vs brand-handle ads on same budget |
| Click-to-WhatsApp | High-ticket, COD-heavy, services, real estate, local | Needs fast WhatsApp response (WhatsApp Business API / Interakt / Wati) |
| Lead ads (instant forms) | Services, edtech, real estate, clinics | Add qualifying questions; call within 5 minutes |
| Reach/awareness for launches | Drops, store openings, events | Pair with creator wave |

Learning-phase rule of thumb: an ad set needs ~50 optimisation events per week; budget per ad set ≈ 50 × target CPA ÷ 7 per day (estimate). If not affordable, optimise for a higher-funnel event (add to cart, lead) or consolidate.

## 6. Google structures to recommend

| Campaign | When | Notes |
|---|---|---|
| Search: brand | Always once brand demand exists | Cheap; defends against competitor bidding |
| Search: non-brand / category | Products people search for ("gold plated earrings", "IELTS coaching Pune") | Tight ad groups; landing page per intent |
| Shopping / Performance Max | E-commerce with Merchant Center feed | Feed quality = titles, GTIN, images, price; separate bestsellers |
| Demand Gen | Visual products, retargeting across YouTube/Discover/Gmail | Reuse reels |
| YouTube (in-stream, Shorts) | Awareness, edtech, electronics, real estate | Reuse 9:16 reels for Shorts |
| Local / Maps (Google Business Profile) | Clinics, salons, restaurants, stores | GBP reviews + call ads |

## 7. India benchmark ranges (estimates, 2025–26, verify with the client's own account)

| Metric | Impulse D2C (<₹1.5k) | Considered (₹1.5k–10k) | High-ticket / services / courses |
|---|---|---|---|
| Meta CPM | ₹80–200 | ₹120–300 | ₹150–400 |
| Meta link CTR | 0.8–2.0% | 0.7–1.5% | 0.5–1.2% |
| Meta CPC (link) | ₹6–20 | ₹10–35 | ₹15–60 |
| Site conversion rate | 1.5–3.5% | 0.8–2% | Lead form 5–15% |
| First-purchase ROAS (Meta) | 1.5–3.0× | 1.2–2.5× | n/a (track CPL, CPQL) |
| Google Search CPC | ₹5–25 | ₹10–50 | ₹30–200 (edtech, real estate, B2B, clinics) |
| Shopping / PMax ROAS | 2–5× | 2–4× | n/a |
| YouTube CPV | ₹0.2–1.0 | ₹0.3–1.5 | ₹0.5–2.0 |

Indicative CPL (estimate): edtech ₹80–400 · clinics/salons ₹150–800 · real estate ₹300–1,500 · B2B services/SaaS ₹500–3,000.
Seasonality: Oct–Nov festive CPMs often +30–80% (estimate); plan creative and budget before, not during.
Category notes (estimate): beauty and fashion have the most competition for attention; jewellery depends on trust (reviews, hallmark); food/beverage lives on repeat (ROAS on first order is low, LTV matters).

## 8. Levers L08–L09: heavy / some / none

Owner: performance-analyst → `research/<slug>/levers-paid.json` (exactly L08, L09).

| Lever | heavy | some | none |
|---|---|---|---|
| **L08 Meta ads** | ≥20 active ads **or** ≥5 long runners (≥30 days) | 1–19 active ads and <5 long runners | 0 active ads (checked brand + page name, country IN) |
| **L09 Google ads** | ≥20 ads in Ads Transparency, or ≥2 formats incl. video, or Shopping ads seen on ≥2 non-brand queries | 1–19 ads, text only, or Shopping seen once | No ads for the domain/advertiser in IN |

Evidence example: `{"observation": "46 active ads, 9 long runners (oldest 212 days), 14 new in last 30 days; 70% video", "source": "https://www.facebook.com/ads/library/?...&q=example%20jewels"}`.
Could not check → `unknown`, not `none`.

## 9. Writing `ads.md` (per brand) and `05-performance-marketing.md`

`ads.md`: summary numbers, 3 top long runners (hook / format / offer / landing), CTA and landing pattern, launch bursts, inferred structure, Google presence.

`05-performance-marketing.md`:
1. TL;DR: who spends visibly, what wins (formats/offers), client gap.
2. Table: brand | active Meta ads | long runners | new 30d | main format | main CTA | landing | Google formats.
3. Winning creative patterns from long runners across brands (hooks, UGC vs studio, offers).
4. Seasonality from `launch_months`.
5. Recommended structure for the client (Meta + Google) per budget scenario (₹1L / ₹3L / ₹10L per month), with benchmark ranges labelled estimate.
6. Tracking and landing-page fixes.
7. KPIs: CPM, hook rate, CTR, CPC, CVR, CPA, ROAS / CPL, new-customer share.
8. Open questions / gaps.

## 10. Brand-only Ad Library view and the Facebook / Instagram split

`$AG ads meta "<brand>" --page-url <facebook page url>` first finds the brand's own advertiser page in the keyword
search, then reads the **brand-only view** (`view_all_page_id=<id>`), so other advertisers mentioning the brand
(marketplaces, quick commerce, resellers) are excluded. The summary gives:

| Field | How to read it |
|---|---|
| `total_active` | all active ads of the page (library count); `ads_read` is the sample analysed (default 80) |
| `placement_mix` | `facebook+instagram` (broad / Advantage+ placements), `instagram (no facebook)` (Instagram bought on purpose), `facebook (no instagram)` |
| `platform_mix` | ads per platform incl. Threads, WhatsApp, Messenger, Audience Network |
| `format_mix` | `catalog` = dynamic product ads (retargeting / Advantage+ shopping from the feed); `dco` = multiple versions; `video`, `image`, `carousel` |
| `creator_partnership_ads`, `creator_partners` | partnership (branded content) ads = creator whitelisting; names shown when Meta exposes them |
| `ai_or_digital_media_ads` | Meta's "digitally created media" label |
| `page_like_count` | Facebook page likes |
| `long_runners`, `new_last_n_days` | probable winners vs testing velocity |

Example (GIVA, 18 Dec 2026, Verified from the Ad Library): 312 active ads; of 80 read, all on Facebook + Instagram,
57 running ≥ 30 days, 24 new in 30 days, 37 catalog + 19 multi-version, 9 creator partnership ads.
