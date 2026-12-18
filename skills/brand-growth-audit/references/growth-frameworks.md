# Growth frameworks: the 15-lever catalogue

Read by: growth-director (S5 scoring, S7 roadmap) and all analysts (to know what each lever means and what evidence counts). Also used by creative-strategist and growth-pattern-analyst.

IDs, names, owners and spend intensity come from `config/scoring_config.yaml`. Do not rename levers. Heavy/some/none thresholds live in the owner's reference file (listed per lever).

---

## 0. Lever overview

| ID | Name | Owner | Dimension | Spend intensity | Cost tier |
|---|---|---|---|---|---|
| L01 | Micro / nano influencers | influencer-analyst | influencer | 1.5 | Medium |
| L02 | Macro / celebrity influencers | influencer-analyst | influencer | 3.0 | High |
| L03 | UGC, reviews and testimonials | influencer-analyst | influencer | 1.0 | Low–Medium |
| L04 | Professional shoots (photo / video) | social-media-analyst | social | 1.5 | Medium |
| L05 | AI-generated content (AI reels, Higgsfield, AI models) | social-media-analyst | social | 0.5 | Low |
| L06 | Founder / expert-led content | social-media-analyst | social | 0.5 | Low |
| L07 | Organic reels, trends and series formats | social-media-analyst | social | 0.5 | Low |
| L08 | Meta ads (Instagram / Facebook) | performance-analyst | paid | 3.0 | High |
| L09 | Google ads (Search, Shopping, PMax, YouTube) | performance-analyst | paid | 2.0 | Medium–High |
| L10 | SEO and content marketing | search-analyst | search | 1.0 | Low–Medium |
| L11 | Marketplaces (Amazon, Flipkart, Myntra, Nykaa...) | competitor-analyst | business | 2.0 | Medium–High |
| L12 | Retention, WhatsApp, email, loyalty and referral | competitor-analyst | business | 0.5 | Low |
| L13 | Community, PR and brand partnerships | competitor-analyst | business | 1.0 | Low–Medium |
| L14 | Local / offline (stores, events, pop-ups) | competitor-analyst | business | 0.5 | Low (pop-ups); stores are capex, out of scope |
| L15 | B2B, corporate gifting and wholesale | competitor-analyst | business | 1.0 | Low–Medium |
| L16 | Website experience and conversion | brand-experience-analyst | brand | 1.0 | Low–Medium |
| L17 | Brand identity and creative consistency | brand-experience-analyst | brand | 1.0 | Low–Medium |

Spend intensity = relative cost to run the lever at a meaningful level (media + production + fees). It weights budget allocation inside a priority pool (see scoring-framework.md).

All costs, timelines and KPI targets below are **estimates** for India, 2025–26.

---

## 1. Influencer levers

### L01 Micro / nano influencers
- **What:** Waves of 10–50 creators (<100k followers) posting collab reels/stories; barter or ₹5k–₹40k each.
- **Works when:** visual, giftable, ₹300–₹5k products; niche audiences (skincare, fitness, jewellery, home); conversion goals; brand needs trust fast.
- **Fails when:** product needs long explanation or high ticket; creators chosen on follower count only; one-off posts without a wave; no tracking codes.
- **Competitor evidence:** many distinct `collab_with` handles in `instagram.json`, tagged posts, creator codes, partnership ads (influencer-marketing.md §9).
- **Execution:** shortlist 30 → brief → seed product → 15–25 posts in 2–3 weeks → repost best → whitelist top 3 as partnership ads → repeat monthly.
- **Resources:** influencer manager (0.5 FTE), product units, tracking codes, contract template.
- **KPIs:** cost per post, reel plays per ₹1k, code/UTM sales, partnership-ad CPA, follower growth in wave month.

### L02 Macro / celebrity influencers
- **What:** 500k+ creators or film/TV/cricket celebrities as faces, ambassadors or launch partners.
- **Works when:** mass-market launch, trust gap in a crowded category, budget ≥ ₹10L/month total, distribution ready (marketplaces, quick commerce, stores).
- **Fails when:** small budget spent on one post; celebrity has no fit; no paid amplification afterward; brand not ready for demand.
- **Competitor evidence:** ambassador announcements (Reported), celebrity in ads (Verified via Ad Library), macro collab posts.
- **Execution:** define the moment (launch/festive) → 1 macro/celebrity + 10–20 micro around it → shoot assets for 90-day ad usage → PR push.
- **Resources:** talent agency, legal for contracts and usage, production budget.
- **KPIs:** reach, branded search lift (Google Trends / Search Console), follower growth, ad CTR with celebrity creative vs control.

### L03 UGC and testimonials
- **What:** customer and creator-made content (reviews, unboxing, try-on, testimonials) used organically and in ads.
- **Works when:** trust or "does it really look like this?" is the barrier; ads need volume of creatives; reviews exist.
- **Fails when:** product experience is weak (UGC exposes it); fake or scripted-feeling content; no rights.
- **Competitor evidence:** UGC reposts in feed, review apps (`stack.reviews`), UGC-style long-running ads.
- **Execution:** review-request flow (WhatsApp/email after delivery) → photo-review incentive → UGC creator pool (10–20 creators, ₹3k–₹15k per video) → 10–20 new UGC ads/month.
- **Resources:** review app, UGC coordinator, editor.
- **KPIs:** reviews/month, % with media, UGC ad CTR and CPA vs studio, number of usable assets.

## 2. Social levers

### L04 Professional shoots (photo / video)
- **What:** planned studio/location shoots with models, styling, lighting; campaign films.
- **Works when:** premium positioning, detail-critical products (jewellery, apparel, home décor), PDP and catalogue need, marketplaces need quality images.
- **Fails when:** the only content type (feed looks like a catalogue, low engagement); slow and expensive for testing.
- **Competitor evidence:** feed share of studio-quality posts; campaign launches (L04 thresholds in social-media-analysis.md §6).
- **Execution:** quarterly campaign shoot + monthly content day; shot list covering PDP, ads (9:16, 4:5), reels B-roll.
- **Resources:** photographer/videographer, stylist, models, studio; ₹50k–₹3L per day.
- **KPIs:** assets per shoot day, cost per asset, PDP conversion rate, ad CTR of shoot creative.

### L05 AI-generated content (AI reels, Higgsfield, AI models)
- **What:** AI visuals for scenes, models, reels, localisation and ad variations (ai-content-strategy.md).
- **Works when:** need for volume and variety, seasonal sets, low budget, scroll-stopping openers; product accuracy can be locked.
- **Fails when:** product detail is the sale and gets distorted; trust categories; audience comments "fake".
- **Competitor evidence:** AI labels, AI-look posts (social-media-analysis.md §7). Often few competitors use it heavily: the evidence cap may apply.
- **Execution:** 3 AI concepts/month → QA vs real SKU → test against real creative in same ad set.
- **Resources:** AI tool seats + credits, one AI artist/editor.
- **KPIs:** hook rate, CTR, CPA vs real, cost per usable asset, negative-comment rate.

### L06 Founder / expert-led content
- **What:** founder or in-house expert (dermatologist, nutritionist, designer, teacher) on camera: story, BTS, education, opinions.
- **Works when:** trust categories, courses/coaches, B2B, mission-driven brands, founder comfortable on camera; LinkedIn + Instagram.
- **Fails when:** founder inconsistent or uncomfortable; content is self-promotion only.
- **Competitor evidence:** founder in ≥4/24 posts, active founder channels (L06 thresholds).
- **Execution:** 3 posts/week: 1 story, 1 education, 1 BTS/opinion; batch-record 2 hours weekly; repurpose to LinkedIn/YouTube Shorts.
- **Resources:** founder time (3–4 h/week), editor.
- **KPIs:** reach per post vs brand posts, follower growth of founder and brand, DMs/leads mentioning founder.

### L07 Organic reels, trends and series formats
- **What:** high-cadence reels, trending audio/formats, recurring series (episodes with a name and format).
- **Works when:** visual or entertaining products, young audiences (18–34), brand willing to post 12–30 times/month.
- **Fails when:** cadence collapses after two weeks; trends unrelated to the product; quality too low for premium brands.
- **Competitor evidence:** reels share, cadence, series names, breakout rate (`social-growth.json`).
- **Execution:** 3–5 reels/week; 1–2 named series; daily trend check; reuse breakouts as ads.
- **Resources:** content creator/editor (1 FTE or agency pod), phone + light kit.
- **KPIs:** reels/month, breakout rate (≥3× median), plays per reel, follower growth/month, saves + shares per reel.

## 3. Paid levers

### L08 Meta ads (Instagram / Facebook)
- **What:** prospecting + retargeting on Meta: Advantage+ sales, catalogue, partnership ads, Click-to-WhatsApp, lead ads.
- **Works when:** visual products, clear offer, pixel/CAPI set up, ≥ ₹1L/month and fresh creative weekly.
- **Fails when:** few creatives, broken tracking, weak landing page, margin too thin for CAC.
- **Competitor evidence:** Ad Library counts, long runners, testing velocity (performance-marketing.md §8).
- **Execution:** fix tracking → 1 prospecting + 1 retargeting campaign → 10–20 creatives/month → scale winners, kill losers weekly.
- **Resources:** media buyer, creative pipeline (L03/L04/L05/L07 feed it).
- **KPIs:** CPM, hook rate, CTR, CPA, ROAS / CPL, new-customer share.

### L09 Google ads (Search, Shopping, PMax, YouTube)
- **What:** capture existing demand (Search, Shopping/PMax) and build it (YouTube, Demand Gen).
- **Works when:** people search for the category or brand; catalogue with good feed; services/leads with search intent.
- **Fails when:** no search demand (new category), poor feed, broad match without negatives.
- **Competitor evidence:** Ads Transparency formats/counts, Shopping presence.
- **Execution:** brand search → Shopping/PMax with clean feed → non-brand exact/phrase → YouTube Shorts with reels.
- **Resources:** Google Ads specialist, Merchant Center feed.
- **KPIs:** impression share (brand), CPC, conversion rate, ROAS / CPL.

## 4. Business levers

### L10 SEO and content marketing
- **What:** category/product page SEO, blogs/guides, FAQ, YouTube search content.
- **Works when:** search demand exists ("how to style", "best serum for"), long-term horizon, considered purchases, B2B/services/courses.
- **Fails when:** 90-day sales goal only; thin AI-spun content.
- **Competitor evidence:** `seo.json` (on-page score, blog size and freshness), who ranks first on category searches (search-and-seo.md).
- **Execution:** keyword map → fix collection page copy → 8 articles/month → internal links.
- **Resources:** SEO specialist (part-time), writer, Google Search Console; ₹30k–₹1L/month (estimate).
- **KPIs:** organic sessions, ranking keywords, organic revenue/leads.

### L11 Marketplaces (Amazon, Flipkart, Myntra, Nykaa...)
- **What:** selling on marketplaces and quick commerce (Blinkit, Zepto, Instamart) with ads and ratings.
- **Works when:** category is searched on marketplaces (beauty, fashion, electronics, FMCG), price competitive, ops ready; Tier 2–3 reach.
- **Fails when:** margins can't absorb commissions + ads; brand needs D2C data; catalogue unmanaged.
- **Competitor evidence:** brand stores, SKU counts, bestseller badges, ratings.
- **Execution:** 1–2 marketplaces first → A+ content → reviews → sponsored products → quick commerce for repeat-purchase FMCG.
- **Resources:** marketplace manager, catalogue/A+ content, marketplace ad budget, inventory for FBA/Flipkart Assured/quick-commerce dark stores.
- **KPIs:** marketplace GMV, rating, BSR/rank, ACoS/TACoS.

### L12 Retention, WhatsApp, email, loyalty and referral
- **What:** WhatsApp broadcasts and flows, email/SMS, loyalty points, referral, subscriptions, COD-to-prepaid nudges.
- **Works when:** repeat purchase possible (beauty, food, supplements, fashion drops), existing customer base, WhatsApp-first audience.
- **Fails when:** spammy broadcasts (block rates), no segmentation, one-time purchase categories.
- **Competitor evidence:** `stack.marketing`, `stack.chat`, loyalty/referral pages.
- **Execution:** WhatsApp opt-in at checkout → abandoned cart + post-purchase + review flows → monthly broadcast to segments → referral offer.
- **Resources:** WhatsApp BSP (Interakt, Wati, Gallabox, AiSensy), email tool (Klaviyo etc.), CRM owner; ₹10k–₹50k/month tools + per-message fees (estimate).
- **KPIs:** repeat rate (60/90-day), WhatsApp CTR, revenue from owned channels %, referral orders.

### L13 Community, PR and brand partnerships
- **What:** press, awards, co-branded drops, community (clubs, WhatsApp communities, events), founder podcasts.
- **Works when:** brand has a story, launch moments, niche identity (fandom, running, parenting, sustainability).
- **Fails when:** PR without a hook; community without a host.
- **Competitor evidence:** press count, collab collections, community pages.
- **Execution:** 1 PR story/month (data, founder, launch) → 1 brand collab/quarter → community host + monthly meet-up or online session.
- **Resources:** PR freelancer/agency (₹50k–₹2L/month, estimate), community host, partnership outreach.
- **KPIs:** press mentions, referral traffic from PR, community members, UGC from community.

### L14 Local / offline (stores, events, pop-ups)
- **What:** pop-ups, flea markets, exhibitions, college fests, shop-in-shops, stores.
- **Works when:** touch-and-feel products (jewellery, apparel, home), metro concentration, events calendar (Diwali, wedding season).
- **Fails when:** footfall not converted to followers/customers; high rent relative to sales.
- **Competitor evidence:** store locator, event posts, press about openings.
- **Execution:** 1 pop-up/month in a top city → QR to Instagram/WhatsApp → content from the event.
- **Resources:** event fees (₹10k–₹1.5L per pop-up/stall, estimate), stock, staff, display kit, QR/WhatsApp capture.
- **KPIs:** sales per event, WhatsApp/IG sign-ups per event, cost per acquired customer offline.

### L15 B2B, corporate gifting and wholesale
- **What:** corporate gifting catalogues (Diwali, onboarding kits), wholesale/distributors, HoReCa, institutional sales.
- **Works when:** giftable products, festive season, B2B-friendly price points, LinkedIn presence.
- **Fails when:** no customisation/ops capacity; margins too thin for wholesale.
- **Competitor evidence:** corporate gifting pages, bulk forms, client logos.
- **Execution:** gifting page + catalogue PDF → LinkedIn outreach to HR/admin → festive push from Aug.
- **Resources:** B2B sales owner, catalogue, customisation/packaging partner, LinkedIn Sales Navigator (optional).
- **KPIs:** B2B leads, average B2B order value, festive B2B revenue.

## 4b. Brand levers (owner: brand-experience-analyst, details in brand-and-website.md)

### L16 Website experience and conversion
- **What:** mobile speed, first-screen clarity, popups, product pages (photos, size/fit, reviews), trust markers (COD, returns, chat), checkout friction.
- **Works when:** traffic already arrives (ads, Instagram, search) but converts poorly; slow mobile pages on 4G; ads send people to weak pages.
- **Fails when:** there is no traffic to convert; a redesign replaces fixing the basics.
- **Competitor evidence:** `brand-identity.json` (mobile LCP on slow 4G, popups, page weight), screenshots, `website.json` stack (reviews, chat, COD).
- **Execution:** compress hero images and apps → one popup max, after 10 s → reviews and delivery promise above the fold → fix the top 3 checkout frictions → A/B test the product page.
- **Resources:** Shopify / web developer (part-time), CRO tool (Microsoft Clarity is free); ₹20k–₹80k/month (estimate).
- **KPIs:** mobile LCP, add-to-cart rate, checkout conversion rate, bounce rate on ad landing pages.

### L17 Brand identity and creative consistency
- **What:** a distinctive and consistent look across website, Instagram, ads and packaging: logo, 1–2 fonts, a palette, photography style, tone of voice.
- **Works when:** the look is generic or inconsistent between channels; premium pricing needs a premium feel; many similar brands in the category.
- **Fails when:** used as a substitute for product or distribution; a full rebrand in a 90-day sales plan.
- **Competitor evidence:** fonts and palette in `brand-identity.json`, screenshots side by side, Instagram grid, ad creatives (judged in ratings-brand.json).
- **Execution:** one-page brand guide (fonts, colours, photo style, tone) → templates for reels, posts and ads → align website hero and product photos → monthly consistency check.
- **Resources:** brand designer (project), template kit in Canva / Figma; ₹30k–₹1.5L one-off (estimate).
- **KPIs:** consistency checklist score, ad CTR on templated creatives, branded search growth.

---

## 5. Brand factors that change lever fit

| Factor | Low end → favours | High end → favours |
|---|---|---|
| Price band | Impulse: L07, L01, L08, L11 | High-ticket: L06, L09 Search, L12 WhatsApp, L14, lead ads |
| Purchase frequency | One-time: L08, L09, L13 | Repeat: L12, L11 quick commerce, subscriptions |
| Visual-ness | Low (SaaS, services): L06, L10, L09 | High (fashion, jewellery, décor): L07, L04, L05, L01 |
| Trust need | Low (accessories): L07, L05 | High (skincare, supplements, clinics, edtech): L06, L03, L02, L10 |
| Audience age | 16–30: L07 trends, L01, memes | 35+: Facebook, YouTube, Google Search, WhatsApp, L06 |
| Geography | Metro: Instagram, pop-ups, premium | Tier 2–3: marketplaces, Meesho, regional-language creators, COD, YouTube |
| Objective | Sales: L08, L09, L03, L11 · Leads: L08 lead ads, L09 Search, L06 · Awareness: L07, L02, L13 · Launch: L01 wave + L02 + L08 |

## 6. Funnel by price band

| Band | Decision time | Funnel | Must-have levers | Typical first-order economics (estimate) |
|---|---|---|---|---|
| **Impulse < ₹1.5k** | Minutes | Reel/ad → PDP → checkout (COD/UPI) | L07, L08, L03, L01, L12 (repeat) | ROAS 1.5–3×; profit comes from repeat and AOV (bundles) |
| **Considered ₹1.5k–₹10k** | Days–weeks | Reel/creator → site visit → retargeting → reviews → purchase | L01, L03, L08 retargeting, L09 Search, L12 WhatsApp, L04 | ROAS 1.2–2.5× first order; retargeting + reviews carry conversion |
| **High-ticket > ₹10k, courses, services** | Weeks–months | Content/founder → lead (form/WhatsApp/webinar) → call/visit → sale | L06, L09 Search, L08 lead/CTWA, L10, L12, L14 | Track CPL → qualified lead → sale; sales team speed matters most |

For each recommendation, state the band and what stage of the funnel the lever serves.
