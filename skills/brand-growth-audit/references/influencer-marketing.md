# Influencer marketing

Read by: influencer-analyst (S3: `research/<slug>/influencers.md`, `levers-influencer.json`, `06-influencer-opportunities.md` with a 20–30 creator shortlist), creative-strategist (S6: briefs, UGC plan).

Also read: research-methodology.md (creator data = public profile stats only), social-growth-patterns.md (Creator Collab Wave, Paid-amplified organic).

---

## 1. Tiers (Instagram followers)

| Tier | Followers | Best for | Typical India deal (estimate, per reel, 2025–26) |
|---|---|---|---|
| Nano | < 10k | Volume seeding, UGC, local reach, authentic reviews | Barter to ₹5k |
| Micro | 10k–100k | Niche trust, conversion, waves of 10–30 creators | ₹5k–₹40k |
| Mid | 100k–500k | Reach in a niche + conversion | ₹40k–₹2L |
| Macro | 500k–1M | Launches, awareness spikes | ₹2L–₹5L |
| Mega / celebrity | > 1M, film/TV/cricket | Credibility, mass reach, PR moment | ₹5L–₹50L+ per post; ambassador deals far higher |

All rates are **estimates** (vary 2–3× by niche, city, engagement, deliverables, usage rights). Finance, beauty and tech creators charge more per follower; regional-language creators often less.

## 2. Finding competitor collaborations

Check for each competitor (aim ~1.5 calls per brand, more for deep-dive brands):

| Where | What to look for | Tag |
|---|---|---|
| `instagram.json` posts | `collab_with` handles, `paid_partnership: true`, theme `creator-collab` | Verified (post URL) |
| Public profile "Tagged" tab (Chrome, deep-dive brands only) | Creators tagging the brand; frequency | Verified |
| Search `site:instagram.com "<brand>" "paid partnership"` / `"@<brandhandle>" reel` | Creator posts | Verified once opened |
| Meta Ad Library (`ads-meta.json`) | Partnership ads show "<Creator> with <Brand>" or a creator page as advertiser; `creative_note` mentions creator/UGC | Verified (Ad Library URL) |
| YouTube | Integrations ("sponsored by", "use code"), dedicated reviews | Verified (video URL) |
| Brand site | "As seen on", ambassador page, affiliate/creator programme page | Verified |
| Press | Ambassador announcements, campaign launches | Reported |
| Discount codes | Creator-named codes on coupon sites (e.g. "PRIYA10") | Reported |

Record per competitor in `influencers.md`: number of distinct creators seen in last 90 days, tier mix, niches, formats (GRWM, unboxing, try-on, review), whether ads reuse creator content, celebrity ties.

## 3. Vetting creators (for the client shortlist)

Use the last 12 public posts. All metrics are from public pages; tag Verified with the profile URL.

| Check | Healthy | Red flag |
|---|---|---|
| Engagement rate = (likes + comments) ÷ followers | Nano/micro 2–8%, mid 1–4%, macro 0.5–2% (estimate) | < 0.5%, or > 15% on a large account |
| Reel plays ÷ followers | 20–100%+ | < 5% consistently |
| Comment quality | Specific questions ("price?", "link?", "shade?"), conversations, Hinglish/regional replies | Generic "Nice 🔥🔥", emoji-only, same accounts every post |
| Follower growth (Social Blade) | Steady or tied to visible viral posts | Overnight +20k with no viral post; sawtooth drops |
| Audience geography signals | Comments in Hindi/Hinglish/regional languages, Indian city mentions, ₹ prices discussed | Mostly foreign-language comments for an India brand |
| Following ratio | Following < followers / 10 (for > 20k accounts) | Following ≈ followers (follow-for-follow) |
| Sponsored density | < 1 in 3 posts sponsored | Every post an ad (audience fatigue) |
| Brand safety | Consistent tone, no controversies | Hate, misinformation, unsafe health claims |
| Category fit | Already shows similar products, price band matches audience | Luxury creator for a ₹499 product (or reverse) |

Audience age/gender/geo splits are private (creator insights). Ask the creator for screenshots at outreach; never estimate them as facts.

## 4. Shortlist format (20–30 creators in `06-influencer-opportunities.md`)

Mix suggestion (adjust to budget): 10–15 nano/micro, 6–10 micro/mid, 2–4 mid/macro, 0–1 celebrity option.

| # | Handle | Tier | Followers | Niche | Why fit | Public engagement signal | Brands seen with | Evidence URL | Est. cost (estimate) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | @creator_handle | Micro | 48k | Everyday styling, Mumbai (per bio) | Stacks affordable jewellery; audience asks for links | Median 2.1k likes, reels ~60k plays (last 12) | Two fashion D2C labels | https://www.instagram.com/creator_handle/ | ₹10k–₹20k / reel |

Rules: only public profile data; city only if stated in bio; no personal phone numbers or private emails (a business email shown on the profile is fine); minors excluded. Group the list by role: **Wave creators** (conversion), **Hero creators** (reach), **UGC creators** (ad content only, no posting).

## 5. Brief template (creative-strategist fills per wave)

```
Campaign / wave:       <name>, <dates>
Objective:             sales | awareness | launch | UGC for ads
Product(s):            <SKU, price ₹, key benefit, proof point>
Audience:              <who, what they care about>
Core message:          <one sentence>
Must show:             product in hand/on body in first 3 s; close-up of <detail>; price or offer
Hook options:          1) "POV: …" 2) "I tried … for 7 days" 3) "₹999 vs ₹9,999 …"
Format:                Reel 20–40 s, 9:16, native audio or trending audio, captions on screen
Creator freedom:       script is a guide; their voice > our words
Do not:                claims we cannot prove ("cures", "100% gold"), competitor names, medical claims
Offer / tracking:      code <CREATOR10>, UTM link, link in story with sticker
Disclosure:            "Paid partnership" label ON + "#ad" or "#collab" in first line / on screen (ASCI)
Deliverables:          1 collab reel + 2 stories (link sticker) + raw footage
Usage rights:          organic repost + paid usage 60 days + partnership-ad access (whitelisting)
Timeline:              product dispatch <date>, draft <date>, go-live <date>
Payment:               barter | ₹X fixed | ₹X + commission % on code sales
```

## 6. Usage rights and whitelisting (Meta)

- **Repost rights**: brand may repost on its own channels (usually included; confirm in writing).
- **Paid usage**: brand runs the creator video as its own ad. Price +20–50% of the post fee for 30–90 days (estimate).
- **Partnership ads (whitelisting)**: the ad runs from the creator's handle + brand ("<Creator> with <Brand>"), using creator permission in Meta. Usually outperforms brand-handle ads for cold audiences (Inferred from industry practice; validate in the test). Fee +10–30% (estimate).
- Always get raw footage, a fixed window, and the right to edit/cut hooks.
- Signals of competitor whitelisting: Ad Library ads with creator names as page, long-running ads using creator faces (Verified via ad URL; "works for them" is Inferred).

## 7. Barter vs paid

| Use barter when | Use paid when |
|---|---|
| Nano creators, product ≥ ₹1,500 perceived value, gifting fits | You need guaranteed posting dates, scripts, usage rights |
| Seeding 30–100 boxes to get organic tags | Micro/mid with proven conversion |
| New product feedback / UGC | Launch waves, whitelisting, exclusivity |

Hybrid: fixed fee + commission (10–20% of code sales) aligns incentives. Barter is still a material connection under ASCI and must be disclosed (e.g. "#gifted" / "#freegift").

## 8. ASCI and legal (India)

- ASCI Guidelines for Influencer Advertising in Digital Media: any material connection (money, free product, discount, trip, employment) must be disclosed **upfront and prominently** with a label such as `#ad`, `#collab`, `#sponsored`, `#partnership`, `#gifted` / `#freegift`, in the language of the post. Not buried in hashtags or "see more".
- Video: label on screen (and spoken for audio-led content), visible long enough to read; stories: label on each frame. Use Instagram's "Paid partnership" tool in addition to the label.
- Virtual / AI influencers must disclose that they are not real people.
- Health, finance and similar claims: creators need relevant qualifications (ASCI 2023 update); avoid medical claims for supplements/skincare.
- Department of Consumer Affairs "Endorsement Know-hows!" (2023) also requires disclosure and that endorsers have used the product.
- Check the current ASCI text before final briefs; rules get updated.

## 9. Levers L01–L03: heavy / some / none

Owner: influencer-analyst → `research/<slug>/levers-influencer.json` (exactly L01–L03).

| Lever | heavy | some | none |
|---|---|---|---|
| **L01 Micro / nano influencers** | ≥5 distinct nano/micro creators in collab, tagged or partnership content in the last 90 days | 1–4 creators in 90 days | None seen (checked collabs, tags, Ad Library) |
| **L02 Macro / celebrity influencers** | Celebrity ambassador or face of a campaign in last 12 months, or ≥2 macro/mega collabs in 6 months | 1 macro/mega collab in 12 months | None |
| **L03 UGC and testimonials** | UGC reposts in ≥4 of last 24 posts, or ≥30% of active Meta ads are UGC/testimonial style, or media reviews at scale (≥1,000 reviews with photos/videos) | Occasional reposts, a review widget, a few UGC ads | None visible |

Example evidence: `{"observation": "7 distinct micro creators co-authored reels Sep–Nov 2026 (e.g. @a, @b)", "source": "https://www.instagram.com/reel/XyZ/"}`.

## 10. Writing `06-influencer-opportunities.md`

1. TL;DR: how the category uses creators; what the client should do first.
2. Competitor creator table: brand | creators in 90 days | tier mix | formats | partnership ads? | celebrity?
3. Patterns that repeat (niches, hooks, formats, codes).
4. Client plan: tier mix, wave size, barter/paid split, monthly cost range (estimate) per budget scenario (₹1L / ₹3L / ₹10L).
5. Shortlist of 20–30 creators (section 4 format).
6. Brief template filled for wave 1; ASCI checklist.
7. KPIs: cost per creator post, reel plays per ₹, code sales, CPA of partnership ads vs brand ads, UGC assets produced.
8. Open questions / gaps.
