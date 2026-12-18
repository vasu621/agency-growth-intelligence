# Social growth patterns: how comparable brands got their spike, and how to replicate it

Read by: growth-pattern-analyst (S3b: `research/<slug>/growth-story.md` per deep-dive brand, `07-social-growth-playbooks.md`). Also read by social-media-analyst (what to watch for), creative-strategist (S6: turn playbooks into content) and growth-director (S5/S7: playbooks feed scoring and the roadmap).

Also read: research-methodology.md (tags, causal rule, ethics), social-media-analysis.md §1–3 (collecting `instagram.json`, reading `social-growth.json`), performance-marketing.md §2 (ads summary).

The question this file answers: **"What process did this brand use to get its social growth spike, and can we run the same process for our client?"** We reconstruct the process from public evidence. We never claim to know the cause unless a source says so.

---

## Part A. Reconstructing a growth timeline

### A1. Inputs per deep-dive brand (~10 tool calls)

| # | Input | How | File |
|---|---|---|---|
| 1 | Follower history | Social Blade `https://socialblade.com/instagram/user/<handle>` (monthly points, as far back as shown) | `instagram.json → follower_history`, `follower_history_source` |
| 2 | Milestone posts | Search the brand's own posts/press for "1M family", "100K", "crossed" → dated follower points | add to `follower_history` with the post URL in `notes` |
| 3 | Last 24 posts | Existing `instagram.json` from the social-media-analyst; extend in Chrome (public view, human speed, max 24) | `instagram.json → posts` |
| 4 | Posts inside older hike windows | Search `site:instagram.com/reel "<brand>"` / `"<handle>" <month year>`; open the hits | add to `posts` (still ≤ 24 total; prefer hike-window posts over routine recent ones for deep dives, note it) |
| 5 | Ads | `research/<slug>/ads-meta.summary.json` (performance-analyst); if missing, `$AG ads meta` + `$AG ads analyze` | `launch_months`, long runners |
| 6 | Press and founder interviews | Firecrawl/Web search: `"<brand>" Instagram growth`, `"<brand>" founder interview marketing`, `"<brand>" Shark Tank`, `"<brand>" viral`, `"<brand>" influencer campaign` | quotes with URLs |
| 7 | Compute | `$AG social-growth research/<slug>/instagram.json --ads research/<slug>/ads-meta.json` | `social-growth.json`, `social-growth.md` |

Limits to state in every growth story:
- Social Blade data is a third-party estimate and may start late or have gaps.
- 24 posts may cover only 1–3 months for a high-cadence brand; an older hike may sit outside the sample.
- The Meta Ad Library in India shows **currently active** ads for commercial advertisers; ads that stopped are usually not visible. So `launch_months` shows starts of ads still running. "No ads visible in that window" is **not** evidence that there were no ads.
- Likes/views may be hidden; keep `null`.

### A2. Find the hike months

A hike month = monthly follower growth ≥ 2× the brand's median monthly growth **and** ≥ 5% (from `research_config.yaml`). `social-growth.json` lists them with what happened in each window. If follower history is missing, use milestone posts and press to bracket a "fast growth period" and say the dates are approximate.

Window to inspect: **the hike month and the month before it** (things that cause growth usually start a few weeks earlier).

### A3. What-changed checklist (run for every hike window)

| Change type | Signal | Where to check | Pattern(s) |
|---|---|---|---|
| Format shift | Reels share jumps (e.g. 30% → 80%) | `posts[].type` by month | Trend-jacking Reels engine |
| Cadence jump | Posts/month up ≥ 50% | `social-growth.json` cadence per month | Trend-jacking, Series |
| Breakout reel / trend | A post ≥ 3× median, often ≥ 10× | breakouts list, views, audio | Trend-jacking, Meme |
| Creator collab wave | ≥ 5 collab/partnership posts in the window | `collab_with`, `paid_partnership`, collab breakout rate | Creator Collab Wave |
| Celebrity moment | Celebrity post, ambassador launch, celeb wearing product | press, celeb's public posts | Celebrity / Shark Tank moment |
| Shark Tank / TV / PR | Air date, major article, award | press dates, sonyliv episode dates | Celebrity / Shark Tank moment |
| Giveaway / contest | "Giveaway", "contest", "tag 3 friends" captions; comment spikes | captions, comments counts | Giveaway / contest loop |
| Meta ads burst | Many `launch_months` starts in window; partnership ads | `ads-meta.summary.json` | Paid-amplified organic |
| Launch / drop | New collection, "drop", "sold out", waitlist | captions, website, press | Drop / launch hype |
| Offline event | Pop-up, store opening, festival stall | posts, press, store locator | Offline-to-online |
| Meme / moment marketing | Topical posts (cricket, film, news, festivals) breaking out | captions, themes `trend-meme` | Meme / moment marketing |
| Series start | A named recurring format begins | captions, hooks with episode names | Series format |
| Founder on camera | Founder posts begin or founder goes viral | theme `founder-bts`, founder's own account | Founder-led storytelling |
| Funding | Round announced shortly before (money for media + creators) | Entrackr/Inc42/YourStory | Context for any pattern |
| Season | Diwali, wedding season, EOSS, Valentine's | calendar | Context: compare with same month last year |
| Unexplained jump | Big follower jump with no visible content/ads/press | everything above | Note "unexplained"; possible giveaway, paid promotion or inorganic followers. Do not accuse; say "no public explanation found" |

### A4. Evidence requirements and language

| Attribution strength | Rule | How to write it |
|---|---|---|
| **Reported** | A source (founder, press, case study) says what drove growth | "The founder credits creator seeding for the 2024 jump (Reported: <url>)" |
| **Strong** | ≥ 3 independent signals inside the window, and the same signal is absent or weaker in non-hike months | "The Mar 2025 hike coincided with 11 collab reels (vs 2/month before), 4 of the month's 5 breakouts being collabs, and 14 new partnership ads (Inferred, strong)" |
| **Moderate** | 2 signals in the window | "… coincided with a cadence jump and one 4M-view trend reel (Inferred, moderate)" |
| **Weak** | 1 signal or timing only | "… coincided with the Diwali drop (Inferred, weak)" |

Rules:
- Always use "coincided with" / "aligned with" for observed links. Never "because of", "drove", "caused" without a Reported source.
- **Counter-check:** did the same activity happen in a non-hike month without growth? If yes, downgrade the attribution and say so.
- Season check: compare with the same month a year earlier when the history allows.
- Each timeline row needs at least one URL (post, ad, press, Social Blade).
- Name a pattern as part of "the playbook" only with Moderate or stronger evidence, or Reported.

---

## Part B. Catalogue of social-growth patterns

Each pattern lists: mechanics · detection signals · typical categories and example brands (**starting points to verify, not facts**) · how to replicate (steps, resources, 30-day test, KPIs) · risks · levers. Costs are estimates (India, 2025–26).

### P01 Creator Collab Wave
- **Mechanics:** many micro/nano creators post co-authored (collab) reels in a short window; each post reaches the creator's audience and the brand's grid; social proof compounds ("everyone is wearing it").
- **Detection:** ≥ 5 distinct `collab_with` handles in 30 days; collab share of posts ↑; collab breakout rate ≥ overall; partnership ads in Ad Library; hike month aligned.
- **Typical:** jewellery, fashion, beauty, cafés, home décor. Examples to verify: beauty and jewellery D2C brands frequently cited for influencer-led growth (e.g. Mamaearth, Sugar, GIVA).
- **Replicate:** (1) shortlist 40 creators in the client's niche (influencer-marketing.md §3–4); (2) seed 20–25 in one 2-week window, collab-post feature mandatory; (3) same hook family, creator's own voice; (4) repost best 5, whitelist top 3 as partnership ads; (5) repeat monthly with the winners.
- **Resources:** influencer coordinator, 25–40 product units, ₹50k–₹3L/month (barter + paid mix).
- **30-day test:** W1 shortlist + outreach · W2 seed + briefs · W3 15–20 collab posts live · W4 whitelist top 3, measure.
- **KPIs:** collab posts live (target 15+), collab breakout rate, followers gained in window vs prior month (+30% estimate), code/UTM sales, partnership-ad CPA.
- **Risks:** low-quality creators (fake followers), undisclosed posts (ASCI), one-off wave with no follow-up.
- **Levers:** L01, L03, L08.

### P02 Trend-jacking Reels Engine
- **Mechanics:** high cadence (15–30 reels/month) on trending audio/formats adapted to the product; volume raises the chance of breakouts; breakouts bring followers.
- **Detection:** reels ≥ 70% of posts; cadence jump before hike; `audio` fields show trending sounds; breakout rate ≥ 10%; breakouts mostly `trend-meme` / `styling-tryon`.
- **Typical:** fashion, jewellery, cafés, accessories, young audiences. Examples to verify: fast-fashion D2C brands with daily reels (e.g. Snitch, Bewakoof).
- **Replicate:** (1) daily trend scan (Reels audio browser, creators in niche); (2) a "trend bank" of 20 formats mapped to products; (3) batch-shoot 10 reels/week; (4) post within 48 h of trend peak; (5) double down on formats with breakouts.
- **Resources:** 1 content creator + 1 editor (or agency pod), phone + lights; ₹60k–₹1.5L/month.
- **30-day test:** 20 reels in 30 days (5/week), 50% trend, 50% product-led.
- **KPIs:** breakout rate (target ≥ 10%), median plays per reel, followers/month (+10% estimate), saves + shares per reel.
- **Risks:** off-brand trends, burnout, copyright on commercial audio (use library/original audio for ads).
- **Levers:** L07, L04 (light), L05 (openers).

### P03 Founder-led Storytelling
- **Mechanics:** the founder (or expert) becomes the face: origin story, BTS, opinions, building in public; people follow people; trust transfers to the brand.
- **Detection:** theme `founder-bts` share ↑; founder breakouts; founder's own account growing in parallel; LinkedIn founder posts; podcasts/interviews.
- **Typical:** food/beverage, skincare, supplements, edtech, B2B, men's grooming. Examples to verify: founders who post regularly about their brands (e.g. The Whole Truth, Minimalist, Bombay Shaving Company).
- **Replicate:** (1) 5 story pillars (why we started, how it's made, mistakes, customer stories, opinions); (2) 2-hour weekly batch recording; (3) 3 posts/week on IG + repurpose to LinkedIn/Shorts; (4) reply to comments personally; (5) a 5-part origin series.
- **Resources:** founder time 3–4 h/week, editor ₹25k–₹60k/month.
- **30-day test:** 12 founder posts; compare reach and follows vs brand posts.
- **KPIs:** reach per founder post vs brand median (target ≥ 1.5×), profile visits, follows per post, DMs/leads.
- **Risks:** founder fatigue, controversy, brand too tied to one person.
- **Levers:** L06, L07, L13.

### P04 UGC Flywheel / Reposts
- **Mechanics:** customers post (unboxing, try-on, results) → brand reposts and credits → more customers post for the feature → steady social proof and ad creatives.
- **Detection:** `ugc-repost` theme ≥ 4/24 posts; tagged posts frequent; review app with media reviews; UGC-style long-running ads.
- **Typical:** jewellery, fashion, home décor, beauty, food gifting. Examples to verify: demi-fine jewellery brands featuring customer stacks.
- **Replicate:** (1) packaging insert + WhatsApp message asking for a tagged post; (2) monthly "customer feature" incentive (store credit); (3) repost 3–5/week with credit; (4) pick best for ads (with permission).
- **Resources:** community manager, review app, ₹10k–₹40k/month incentives.
- **30-day test:** insert + WhatsApp ask to all orders; target 30 tagged posts.
- **KPIs:** tagged posts/month, reviews with media, UGC ad CTR vs studio.
- **Risks:** rights/permissions, low quality, fake reviews (never).
- **Levers:** L03, L12, L08.

### P05 Series Format (recurring episodic content)
- **Mechanics:** a named recurring format ("Stack of the Week", "₹999 vs ₹9,999", "Day 1 to Day 30") trains the audience to come back and follow for the next episode.
- **Detection:** repeated hook/caption prefixes in breakouts (top caption words); episode numbers; same visual template; breakout clusters.
- **Typical:** all categories; strong in edtech, food (recipes), beauty (routines), home (makeovers), B2B (podcast clips).
- **Replicate:** (1) 3 series concepts tied to products; (2) pilot 3 episodes each; (3) keep the winner, publish weekly on a fixed day; (4) carousels/Shorts versions.
- **Resources:** content producer; ₹30k–₹80k/month.
- **30-day test:** 3 series × 3 episodes; keep the best by follows per episode.
- **KPIs:** follows per episode, return viewers (comments "waiting for next"), saves.
- **Risks:** stale format, stopping too early (needs 6–8 episodes to build habit).
- **Levers:** L07, L06.

### P06 Meme / Moment Marketing
- **Mechanics:** fast, witty posts on cricket, films, news, festivals and internet moments; shares drive reach far beyond followers.
- **Detection:** `trend-meme` breakouts tied to dated events; share-heavy posts; brand voice consistently humorous; X/Twitter activity.
- **Typical:** food delivery, FMCG, apps, fashion merch, condoms/personal care. Examples to verify: Amul topicals, Zomato, Swiggy, Durex India.
- **Replicate:** (1) define voice and red lines; (2) moments calendar (IPL, World Cup, releases, festivals); (3) 2-hour turnaround approval; (4) 3–5 topical posts/week around big moments.
- **Resources:** copywriter + designer on call; ₹40k–₹1L/month.
- **30-day test:** 10 topical posts across 3 moments; measure shares and follows.
- **KPIs:** shares per post, reach from non-followers, follows per post.
- **Risks:** offending audiences, brand safety, legal (trademark, celebrity likeness); weak link to sales.
- **Levers:** L07, L13.

### P07 Giveaway / Contest Loop
- **Mechanics:** "follow + tag 3 friends + share" entry rules create follow spikes; collab giveaways with other brands/creators multiply reach.
- **Detection:** captions with giveaway/contest/winner; comment counts ≫ normal; follower spikes with low later engagement; collab giveaways with several brands.
- **Typical:** small D2C brands in jewellery, beauty, home, kids; festive periods.
- **Replicate:** (1) pair with 2–4 non-competing brands of the same audience; (2) prize value ≥ ₹10k; (3) entry: follow + tag + story share; (4) 5–7 days; (5) welcome sequence for new followers (offer via WhatsApp).
- **Resources:** prize cost, partners; ₹15k–₹50k per giveaway.
- **30-day test:** 1 collab giveaway; track retention of new followers 30 days later.
- **KPIs:** net followers, unfollow rate after 30 days, engagement rate change, sales from welcome offer.
- **Risks:** low-quality followers, engagement rate drops, contest-law and platform-rule compliance (clear T&Cs, no purchase necessity).
- **Levers:** L13, L07, L01.

### P08 Celebrity / Shark Tank Moment
- **Mechanics:** a single high-visibility event (celebrity wearing/using the product, ambassador launch, Shark Tank India episode, major news story) sends a burst of searches and follows; brands ready with content and ads capture it.
- **Detection:** one sharp hike month; press on the same dates; "As seen on Shark Tank" on site; celebrity post URLs; branded-search interest spike.
- **Typical:** consumer D2C across categories; celebrity-founded brands (e.g. Kay Beauty, 82°E, Hyphen: verify); Shark Tank India pitch brands (verify air dates).
- **Replicate (what is controllable):** (1) PR pipeline for TV/press; (2) celebrity stylist seeding (gifting to stylists, not direct); (3) be "moment-ready": landing page, stock, ads and creator wave scheduled for the 72 h after the moment.
- **Resources:** PR agency/freelancer, gifting budget; ₹50k–₹5L per push.
- **30-day test:** seed 10 stylists/celebrity managers + 1 PR story; measure pickups.
- **KPIs:** pickups, branded search, followers in 7 days after moment, sales in 72 h.
- **Risks:** not repeatable on demand; spike then decay without follow-up content.
- **Levers:** L02, L13, L08.

### P09 Paid-amplified Organic
- **Mechanics:** best organic and creator posts are boosted as ads (partnership ads/whitelisting); paid reach brings profile visits and follows; long-running winners keep feeding growth.
- **Detection:** many active ads with organic-style creative; partnership ads with creator names; `launch_months` burst aligned with hike; long runners ≥ 90 days that are reels from the feed.
- **Typical:** most scaling D2C brands with Meta budgets ≥ ₹5L/month. Examples to verify: high-ad-volume D2C brands in the Ad Library (check counts during the audit).
- **Replicate:** (1) every week pick the top 2 organic posts by saves/shares; (2) run as ads (engagement or sales objective) with ₹1k–₹3k/day tests; (3) creator partnership ads for top collab posts; (4) keep winners on 30+ days.
- **Resources:** media buyer, ₹50k–₹5L/month media.
- **30-day test:** boost 8 posts (4 brand, 4 creator) with equal budgets; measure cost per follow and CPA.
- **KPIs:** cost per profile visit/follow, CPA, % of followers from paid (Insights).
- **Risks:** bought reach with no retention; ad fatigue.
- **Levers:** L08, L01, L07.

### P10 Drop / Launch Hype
- **Mechanics:** limited collections with countdowns, waitlists and "sold out" posts create urgency and FOMO; every drop is a content event.
- **Detection:** captions with drop/launch/waitlist/sold out; cadence spikes before launch dates; new ads at launch; website "new arrivals" frequency.
- **Typical:** fashion, sneakers, merch, jewellery, limited food editions. Examples to verify: drop-led fashion brands (e.g. The Souled Store fandom drops, Snitch new arrivals).
- **Replicate:** (1) monthly or bi-monthly drop calendar; (2) 7-day teaser sequence (BTS, sneak peeks, countdown sticker); (3) WhatsApp/email waitlist; (4) launch day creator posts + ads; (5) "sold out" and restock posts.
- **Resources:** product pipeline, shoot per drop, ₹50k–₹2L/drop marketing.
- **30-day test:** 1 drop with waitlist; measure sign-ups and day-1 sell-through.
- **KPIs:** waitlist sign-ups, day-1 sales, followers in launch week.
- **Risks:** inventory risk, fatigue from too many drops.
- **Levers:** L07, L12, L08, L04.

### P11 Community / WhatsApp-led
- **Mechanics:** brand builds a group (WhatsApp community/channel, Telegram, clubs, run clubs, fandoms); members create content and invite friends; Instagram becomes the public face of the community.
- **Detection:** links to WhatsApp channel/community in bio or site; member features; event posts; `stack.chat` tools; repeated member faces.
- **Typical:** fitness, edtech, parenting, food, fandom merch, beauty. Examples to verify: community-led brands and creators with paid communities.
- **Replicate:** (1) a WhatsApp channel + community with a clear value (early drops, tips, member prices); (2) weekly ritual (live, challenge); (3) feature members on IG; (4) referral rewards.
- **Resources:** community manager, WhatsApp BSP; ₹20k–₹60k/month.
- **30-day test:** launch channel, target 1,000 members from existing customers/followers.
- **KPIs:** members, weekly active %, referral orders, UGC from members.
- **Risks:** spam perception, moderation load.
- **Levers:** L12, L13, L03.

### P12 Educational Carousel Engine
- **Mechanics:** saveable, shareable education (ingredients, how-to, myths, comparisons) as carousels/reels; saves and shares push distribution; authority builds trust.
- **Detection:** `educational` theme dominant; carousel share high and carousel breakout rate high; captions with "save this", "how to", "myth".
- **Typical:** skincare, supplements, finance, edtech, B2B, home. Examples to verify: ingredient-led skincare brands (e.g. Minimalist, The Derma Co).
- **Replicate:** (1) 30-question bank from reviews, DMs, search queries; (2) 3 carousels + 2 educational reels/week; (3) expert on camera; (4) cross-post to LinkedIn/Pinterest.
- **Resources:** subject expert, designer; ₹40k–₹1L/month.
- **30-day test:** 12 carousels; measure saves/shares per post.
- **KPIs:** saves + shares per post, follows per post, profile visits.
- **Risks:** claims compliance (health), dry content.
- **Levers:** L07, L06, L10.

### P13 AI-visual Differentiation
- **Mechanics:** striking AI visuals (surreal scenes, impossible product moments, stylised worlds) stand out in feed and earn shares, especially early when few competitors use them.
- **Detection:** `ai-generated` theme share; AI labels; breakouts with surreal visuals.
- **Typical:** jewellery (scene only), beverages, fashion campaigns, tech; international examples more common (aspirational).
- **Replicate:** (1) 3 AI concepts/month around real product (ai-content-strategy.md); (2) one surreal opener + real product close-up; (3) disclose; (4) test vs real.
- **Resources:** AI artist/editor; ₹20k–₹60k/month incl. tools.
- **30-day test:** 6 AI reels vs 6 real; compare breakout rate, comments sentiment.
- **KPIs:** breakout rate, shares, "is this AI?" negative share, CTR when boosted.
- **Risks:** product misrepresentation, trust loss, novelty wears off.
- **Levers:** L05, L07.

### P14 Offline-to-online Events / Pop-ups
- **Mechanics:** pop-ups, flea markets, college fests, store launches create in-person content and capture followers/WhatsApp contacts on the spot ("follow us for 10% off").
- **Detection:** event posts, store openings in the hike window; city tags; press on store launches; store locator growth.
- **Typical:** jewellery, fashion, cafés, beauty, home décor. Examples to verify: D2C brands opening experience stores or doing festival stalls.
- **Replicate:** (1) 1 event/month in the top city by orders; (2) instant offer for follow + WhatsApp join; (3) creators invited to the event; (4) content day at the event.
- **Resources:** stall fee, stock, staff; ₹20k–₹1.5L per event.
- **30-day test:** 1 pop-up; measure follows and WhatsApp sign-ups per ₹1k.
- **KPIs:** follows and sign-ups per event, event sales, post-event online orders from that city.
- **Risks:** high cost per follow, weather/footfall risk.
- **Levers:** L14, L13, L01.

### P15 Customer Transformation / Before-after
- **Mechanics:** real results (skin, hair, fitness, room makeover, student scores, business results) are highly shareable and persuasive.
- **Detection:** `before-after` theme breakouts; testimonial ads among long runners; results-led captions.
- **Typical:** clinics, fitness, home décor, edtech, haircare (with care). Examples to verify: aligner and clinic brands, home makeover creators.
- **Replicate:** (1) consent-based customer stories; (2) consistent capture (same light/angle) for honest comparisons; (3) one story per week; (4) use in ads with typical-result disclaimers.
- **Resources:** case-story producer, consent forms; ₹20k–₹60k/month.
- **30-day test:** 4 transformation stories; compare saves, DMs, leads.
- **KPIs:** DMs/leads per post, saves, lead-to-sale rate.
- **Risks:** misleading claims (ASCI, medical advertising rules), consent, atypical results. Never AI-generated before/after.
- **Levers:** L03, L06, L08.

### Pattern-detection cheat sheet

| Signal in data | Points to |
|---|---|
| Collab share ↑ and collab breakout rate high | P01 |
| Reels ≥ 70%, cadence ↑, trending audio | P02 |
| `founder-bts` breakouts | P03 |
| `ugc-repost` frequent, review app with media | P04 |
| Repeated caption prefixes among breakouts | P05 |
| `trend-meme` breakouts on dated events | P06 |
| Giveaway captions, comment spikes | P07 |
| One sharp hike + press same week | P08 |
| `launch_months` burst + partnership ads + feed-style long runners | P09 |
| Drop/sold-out captions before hike | P10 |
| WhatsApp/community links, member features | P11 |
| Carousels/educational with high saves | P12 |
| `ai-generated` breakouts | P13 |
| Event/store posts in hike window | P14 |
| `before-after` breakouts, testimonial long runners | P15 |

---

## Part C. Output templates

### C1. `research/<slug>/growth-story.md` (one per deep-dive brand)

```markdown
# Growth story: <Brand>
Collected: YYYY-MM-DD · Agent: growth-pattern-analyst · Sources checked: <n>

## Snapshot
- Category / price band / audience: … (Verified: <site url>)
- Instagram: <followers now> (Verified: <profile url>); history from <start> (Verified: <socialblade url>)
- Growth: <followers then> → <now> over <period>; hike months: <YYYY-MM, …> (Verified: research/<slug>/social-growth.json)
- Main patterns: P0x <name> (strength), P0y <name> (strength)
- Data limits: <e.g. posts cover Oct–Dec 2026 only; Ad Library shows active ads only>

## Timeline
| Period | Followers | What changed | Evidence |
|---|---|---|---|
| 2025-01 | 120k | Baseline: 8 posts/month, mostly images | (Verified: <socialblade>, <post urls>) |
| 2025-03 (hike) | 165k (+31%) | 11 creator collab reels; 4 of 5 breakouts collabs; 14 ads started | (Verified: <post urls>, <ad library url>) |
| … | … | … | … |

## The playbook (5–8 steps, as reconstructed)
1. <Step> — evidence: … (Verified/Reported/Inferred)
2. …
Attribution: <Reported | Strong | Moderate | Weak> — <one line why; counter-check result>

## What it cost / needed (estimate)
- People: …  · Production: …  · Creators: … (₹… /month, estimate)  · Media: … (estimate; spend not public)
- Time to effect: …

## Fit for the client: High | Medium | Low
- Why: same/different price band, audience, category; client resources (founder on camera? budget? product range for drops?)
- What to change when copying: …
```

Fit rules: **High** = same category or audience and price band within ±50%, and the client can afford the resources at its budget scenario. **Medium** = one mismatch (price band, audience or resources) that can be adapted. **Low** = two or more mismatches, or depends on an unrepeatable moment (celebrity, TV).

### C2. `07-social-growth-playbooks.md` (audit level)

```markdown
# How comparable brands got their social growth
Collected: YYYY-MM-DD · Agent: growth-pattern-analyst · Deep-dive brands: <n>

## TL;DR
3–5 lines: the patterns that recur, the best 3 for the client, confidence.

## Deep-dive brands
| Brand | Followers then → now | Hike months | Main patterns | Attribution | Fit | Story |
|---|---|---|---|---|---|---|
| <Brand> | 120k → 410k (2025-01 → 2026-11) | 2025-03, 2025-10 | P01, P09 | Strong | High | research/<slug>/growth-story.md |

## Patterns × brands
| Pattern | Brand A | Brand B | Brand C | Brand D | Seen in |
|---|---|---|---|---|---|
| P01 Creator Collab Wave | ● strong | ◐ moderate | | ● strong | 3/4 |
| P02 Trend-jacking Reels | ◐ | ● | ◐ | | 3/4 |
(● strong or Reported · ◐ moderate · ○ weak · blank = not seen)

## What the spikes have in common
Bullets with evidence: formats, timing (festive?), creator tiers, ads alignment.

## Replicable playbooks for <client>, ranked
### 1. <Pattern name> — Fit: High
- Why it fits the client: …
- Evidence it works in this category: <brands + URLs>
- Steps: 1… 5…
- Resources and monthly cost (estimate): …
- 30-day test plan: W1 … W2 … W3 … W4 …
- KPIs and targets (estimate): …
- Scale if: … · Stop if: …
- Levers: L0x, L0y
### 2. …
### 3. …

## Patterns seen but not recommended
| Pattern | Seen at | Why not for the client |

## Open questions / gaps
```

Ranking rule for the 3 playbooks: (1) seen at ≥ 2 deep-dive brands with Moderate+ attribution, (2) Fit High for the client, (3) affordable at the client's budget (or the ₹3L middle scenario), (4) measurable within 30 days. Give the growth-director the URLs: playbook evidence can serve as `extra_evidence` in `09-strategy-scores.json`.

## Part D. Done checklist (growth-pattern-analyst)

- [ ] One `growth-story.md` per `deep_dive` slug (or a note why not).
- [ ] `instagram.json` extended (merge, never delete) and `$AG social-growth` rerun for each deep-dive brand; `$AG validate` clean.
- [ ] Every timeline row has a URL; every attribution has a strength; "coincided with" language throughout.
- [ ] Counter-check and season check written for each hike.
- [ ] `07-social-growth-playbooks.md` has the patterns × brands table and 3 ranked playbooks with 30-day tests and KPIs (estimates labelled).
- [ ] Max 24 posts per brand viewed in Chrome, public pages only, human speed.
