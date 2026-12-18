# Social media analysis

Read by: social-media-analyst (S3: `research/<slug>/instagram.json`, `social.md`, `levers-social.json`, `04-social-media-analysis.md`), creative-strategist (S6). The growth-pattern-analyst uses sections 1–3 for deep-dive brands.

Also read: research-methodology.md, ai-content-strategy.md (L05), social-growth-patterns.md (what breakouts mean).

---

## 1. Instagram: what we may and may not do

Python does **not** fetch Instagram. Agents collect from **public pages only**:

| Source | Use for | Notes |
|---|---|---|
| Firecrawl scrape of `https://www.instagram.com/<handle>/` | Followers, following, post count, bio, link, recent post URLs | Often hits a login wall; take what is visible |
| Firecrawl scrape of individual public post/reel URLs (`/p/<id>/`, `/reel/<id>/`) | Date, caption, likes/comments/plays if shown, collab co-authors, "Paid partnership" label, audio | One call per post; use for the last 6–12 posts if the profile scrape gives URLs |
| Firecrawl/Web search `site:instagram.com/reel "<brand>"` | Finding top reels and collab posts | Search results often show view counts in snippets: Reported, not Verified |
| Social Blade `https://socialblade.com/instagram/user/<handle>` | Follower history (daily/monthly) | Third-party estimate; record what the page shows |
| Press / web search | Campaigns, viral moments, founder interviews | Reported |
| Claude in Chrome (user's browser, public profile view) | **Deep-dive brands only**, max 24 posts per brand, human speed | No likes/follows/DMs; no logged-in-only data beyond what a public visitor sees |

Never: private/undocumented APIs, third-party "Instagram scraper" services, logins to other accounts, fake accounts, invented numbers.

## 2. Instagram method (per brand)

1. Confirm the handle from `website.json → socials.instagram` (not a fan page or a reseller).
2. Profile: followers, following, posts, bio, link, verified badge.
3. Last **24 posts** (pinned posts noted but excluded from cadence): URL, date, type, likes, comments, views, collab_with, paid_partnership, hashtags, audio, hook, theme. Competitors outside the deep dive: aim for 12; 24 if cheap.
4. Social Blade history: monthly follower points (as many months as the page shows).
5. Save `research/<slug>/instagram.json`, then run `$AG social-growth research/<slug>/instagram.json --ads research/<slug>/ads-meta.json` (omit `--ads` if no ads file).
6. Write `research/<slug>/social.md` from the outputs.

Ownership of `instagram.json`: the social-media-analyst creates it for every brand (client + competitors). For `deep_dive` brands the growth-pattern-analyst may **extend** the same file (more posts up to 24, longer follower history) by merging: keep existing entries, add new ones, never delete or overwrite a non-null value with null. Then rerun `$AG social-growth`.

### Format taxonomy (`type`)

| `type` | Meaning |
|---|---|
| `reel` | Short vertical video posted as a reel (has plays/views) |
| `carousel` | Multi-image or mixed carousel |
| `image` | Single image |
| `video` | Non-reel feed video (older posts) |
| `unknown` | Could not tell |

### Theme taxonomy (`theme`, one per post, use these exact labels)

| `theme` | Looks like |
|---|---|
| `product-demo` | Product close-ups, features, how it works, packaging, unboxing by the brand |
| `styling-tryon` | Outfit/styling, try-on, "3 ways to wear", GRWM by brand/model |
| `ugc-repost` | Customer content reposted (credit in caption, phone-shot look) |
| `creator-collab` | Co-authored post or clearly a creator's content (collab_with filled) |
| `founder-bts` | Founder on camera, behind the scenes, studio, factory, team |
| `trend-meme` | Trending audio/format, meme, topical/moment marketing |
| `educational` | Tips, ingredient/material explainers, myths, how-to carousels |
| `offer-launch` | Sale, discount, new drop, launch, giveaway/contest |
| `ai-generated` | Visibly AI-made visuals or video (see section 7) |
| `before-after` | Transformation, results, testimonial with outcome |
| `other` | None of the above |

### `instagram.json` (InstagramData) example

```json
{
  "brand": "Example Jewels",
  "handle": "examplejewels",
  "url": "https://www.instagram.com/examplejewels/",
  "collected_on": "2026-12-18",
  "source": "firecrawl",
  "profile": {"followers": 412000, "following": 310, "posts": 2140, "bio": "Demi-fine jewellery | 18K gold plated", "external_url": "https://examplejewels.in", "verified": false},
  "posts": [
    {
      "url": "https://www.instagram.com/reel/AbC123/",
      "date": "2026-12-10",
      "type": "reel",
      "likes": 18400,
      "comments": 312,
      "views": 1250000,
      "caption": "POV: your stack, but make it festive ✨ #layering",
      "collab_with": ["creatorhandle"],
      "paid_partnership": true,
      "hashtags": ["layering", "demifine"],
      "audio": "trending: <song name>",
      "hook": "POV: your stack, but make it festive",
      "theme": "creator-collab"
    }
  ],
  "follower_history": [
    {"date": "2026-09-30", "followers": 351000},
    {"date": "2026-10-31", "followers": 377000},
    {"date": "2026-11-30", "followers": 405000}
  ],
  "follower_history_source": "https://socialblade.com/instagram/user/examplejewels",
  "notes": ["Likes hidden on 3 posts", "Profile scrape hit login wall; posts read individually"]
}
```

Fill rules: hidden likes → `null` (never 0); date unknown → `null`; `collab_with` only from the co-author header or explicit creator tag; `paid_partnership` only when the label is visible; `hook` = first on-screen line or caption line as observed; `source` = `firecrawl`, `chrome` or `manual`.

## 3. Reading `social-growth.json` / `social-growth.md`

| Metric | How to use it |
|---|---|
| Median engagement (likes + comments) | Baseline. Engagement rate = median ÷ followers. India rough norms (estimate): <1% weak, 1–3% normal, >3% strong for 50k–500k accounts |
| Breakout posts (≥3× median) | What the audience rewards. Read every breakout: format, theme, hook, audio, collab |
| Format mix overall vs among breakouts | If reels are 50% of posts but 90% of breakouts → reels are the growth format |
| Breakout rate by format | Best format = highest rate with ≥3 posts in that format |
| Posting cadence per month | Jumps in cadence often precede hikes; compare with hike months |
| Collab / paid-partnership share + their breakout rate | High collab breakout rate → creator-led growth (L01/L02) |
| Top caption words / hashtags of breakouts | Hook language, recurring series names, offer words |
| Hike months (growth ≥2× median monthly growth and ≥5%) | Months to explain. Each row lists posts, breakouts, collabs and Meta ads started in that window |

Write in `social.md`: "Breakouts: 6/24, 5 reels; 4 of 6 were creator collabs (Verified: research/<slug>/social-growth.json, post URLs)". Hike explanations use "coincided with" + (Inferred) unless a source states the cause.

## 4. YouTube method (`$AG youtube <channel-url> --out research/<slug>/youtube.json`)

Reads the last 30 videos. Exit 3 → read the channel's /videos and /shorts pages via Firecrawl and write the same shape with `"source": "firecrawl"`.

| Field | Read as |
|---|---|
| `subscribers` | Scale (rounded by YouTube) |
| `shorts_share` | >0.7 = Shorts-led (repurposed reels); <0.3 = long-form strategy |
| `median_views_shorts` vs `median_views_long` | Which format earns attention |
| `median_views` ÷ `subscribers` | <2% = dormant audience; >10% = healthy |
| `videos[].published` | Cadence; gaps; series |
| Titles of top 5 by views | Topics that work (tutorials, reviews, founder vlogs, ads uploaded as videos) |
| Many videos with ~0 organic views but huge counts on a few | Likely uploaded ad creatives with paid views (Inferred) |

YouTube matters most for: edtech/courses, electronics, beauty tutorials, home décor/DIY, B2B, real estate walkthroughs.

## 5. LinkedIn, Facebook and others

- **LinkedIn**: check the company page (followers, cadence) and the founder's profile (followers, posting frequency). Heavy founder posting → L06 evidence. Essential for B2B/SaaS, services, edtech; useful for D2C founder-led brands (hiring, funding, story).
- **Facebook**: mostly a Meta ads surface in India; check page followers and whether organic posts are just cross-posts. Facebook Groups matter for local services, real estate, parenting, hobby niches.
- **Pinterest**: home décor, fashion, jewellery, weddings (traffic driver; check `socials.pinterest`).
- **X/Twitter**: moment marketing brands (Zomato/Swiggy-style), tech, fintech.
- **TikTok**: unavailable in India; use only for international aspirational brands.
- **WhatsApp channels / communities**: note if linked from the site or bio (L12/L13 evidence for the competitor-analyst; mention in `social.md`).

## 6. Social levers L04–L07: heavy / some / none

Owner: social-media-analyst → `research/<slug>/levers-social.json` (exactly L04–L07).

| Lever | heavy | some | none |
|---|---|---|---|
| **L04 Professional shoots (photo / video)** | ≥60% of last 24 posts are studio/campaign quality (lighting, models, sets), plus campaign shoots for launches | Mix: some campaign imagery, rest phone/UGC/product shots | Almost all phone-shot, UGC or plain product images |
| **L05 AI-generated content** | ≥4 of last 24 posts AI-made, or AI visuals are a stated brand approach | 1–3 AI posts or AI backgrounds/edits visible | None detected |
| **L06 Founder / expert-led content** | Founder/expert on camera in ≥4 of last 24 posts, or founder has an active personal channel (IG/LinkedIn/YouTube) that clearly drives the brand | 1–3 appearances, or founder only in press | Faceless brand |
| **L07 Organic reels, trends and series formats** | Reels ≥50% of last 24 posts AND (≥12 posts/month, or a named recurring series, or regular trending audio) | Reels present but irregular, <50% or no series | <3 reels in last 24 posts |

Evidence entries name the count and the URLs, e.g. `{"observation": "14 of last 24 posts are reels; recurring 'Stack of the Week' series (4 episodes)", "source": "https://www.instagram.com/examplejewels/"}`.

## 7. Recognising AI-generated content (L05)

Signals (need ≥2 to call it AI, and tag (Inferred) unless disclosed):
- Instagram "AI info" / "Made with AI" label, or caption says AI / #aiart / tool name (Higgsfield, Midjourney, Runway, Kling, Sora, Veo).
- Hands, fingers, earrings, chains, text on packaging distorted or inconsistent between frames.
- Same model face across posts with no human credit; "too perfect" skin, glossy uniform lighting.
- Physics oddities: fabric or hair moving unnaturally, jewellery morphing, backgrounds warping in camera moves.
- Impossible scenes (product on the moon, giant product in a city) with photoreal finish.
- Logos and small print that change frame to frame.

Disclosed AI use → Verified (label or caption URL). Suspected → (Inferred) with the signals listed.

## 8. Writing `04-social-media-analysis.md`

1. TL;DR: what wins in this category on Instagram/YouTube, and the client's gap.
2. Table: brand | followers | posts/month | reels % | median engagement | ER % | breakout rate | top breakout format | collab share.
3. What breakouts have in common (formats, themes, hooks, audio) across brands.
4. Client vs best 3: cadence, formats, themes, quality, founder presence.
5. L04–L07 matrix with heavy/some/none/unknown.
6. YouTube/LinkedIn notes.
7. Open questions / gaps.

## 9. Instagram + Facebook together (`meta-insights`)

Tested collection routes (Dec 2026):
| Source | What you get without login | Tool |
|---|---|---|
| `instagram.com/<handle>/` | followers (rounded), following, bio, link, highlights, 12 latest grid posts (URL, date, type; collab posts by other accounts appear here) | WebFetch or Firecrawl |
| `instagram.com/<author>/reel/<id>/` | likes, comments, caption, hashtags, co-author ("creator and brand"), Paid partnership label, audio, **AI label** (views usually hidden) | WebFetch or Firecrawl |
| `socialblade.com/instagram/user/<handle>` | follower history | Firecrawl or Claude in Chrome (plain fetch gets 403) |
| `facebook.com/<page>/` | followers / following; **recent posts with reactions, comments, shares, views when a session is saved** (`setup --facebook-login`, once per computer) | `$AG facebook <url> --out facebook.json` |
| Meta Ad Library (brand-only view) | Facebook page likes, active ads, platforms per ad (Facebook / Instagram / Threads / WhatsApp), formats, creator partnership ads, AI/digital-media label | `$AG ads meta "<brand>" --page-url <fb url>` |

After S3 the orchestrator runs `$AG meta-insights "<AUDIT_DIR>"`, which writes `research/<slug>/meta-insights.md` per
brand: an Instagram-vs-Facebook table (followers, likes, cadence, engagement), the Meta ads block and plain-language
signals, e.g. "Instagram-first audience (13.7×)", "all ads run on Facebook + Instagram (Advantage+ placements,
Inferred)", "median likes on creator-collab posts 1,200 vs 68 on own posts". Quote these with the source files.

Reading the split:
- **Instagram ≥ 3× Facebook followers** → Instagram-first brand; Facebook matters mainly as ad inventory.
- **Facebook ≥ Instagram** → older / Tier-2-3 audience; Facebook organic and Facebook-only ads may be worth testing.
- **Collab posts far above own posts** (likes) → creator-led reach is what moves the account (L01/L03 evidence).
- **AI label on posts or ads** → the brand already uses AI-generated content (L05 evidence, with the post/ad URL).
