# Competitor analysis

Read by: market-researcher (S2: choosing comparables, `competitors.json`, `02-market-research.md`), competitor-analyst (S3: `research/<slug>/profile.md`, `levers-business.json`, `03-competitor-intelligence.md`).

Also read: research-methodology.md (tags, budgets), industry-playbooks.md (seed brands).

---

## 1. Picking the comparables (8 by default, 5 quick; market-researcher)

Default 12 (min 4, max 20; the user's context may set the number). Target mix from `research_config.yaml`:

| Group | Share | Definition | Example for a ₹1,500 demi-fine jewellery D2C brand |
|---|---|---|---|
| `direct` | ~50% | Same category, same price band (±50%), same market (India), similar audience | Salty, Palmonas (seed names, verify fit) |
| `aspirational` | ~30% | Bigger brand in the category that grew fast, incl. international | GIVA, CaratLane; Mejuri (international) |
| `adjacent` | ~20% | Different category, same audience or same growth model | A women's western-wear D2C brand built on creator collabs |

Selection rules:
1. **Evidence availability beats fame.** Each brand needs at least: a working website, a public Instagram handle, and one of (Ad Library presence, press, Social Blade history). Drop brands you cannot research.
2. **At least 3 brands with a documented growth signal.** Growth signals to look for:

| Signal | Where | Query examples |
|---|---|---|
| Funding round | Entrackr, Inc42, YourStory, Tracxn, VCCircle, Economic Times | `"<brand>" raises`, `"<brand>" Series A` |
| Revenue / FY numbers | Entrackr (RoC filings), Inc42, Tofler, Tracxn | `"<brand>" FY24 revenue`, `"<brand>" operating revenue` |
| Shark Tank India | sonyliv.com, press, brand site "As seen on" | `"<brand>" Shark Tank India` |
| Follower growth | Social Blade public page | socialblade.com/instagram/user/<handle> |
| Store expansion | Brand site store locator, press | `"<brand>" opens store`, `"<brand>" 50th store` |
| Marketplace rank | Amazon/Flipkart/Nykaa bestseller badges | category bestseller pages |
| Awards / lists | ET, Forbes India, LinkedIn Top Startups | `"<brand>" fastest growing D2C` |

3. Put the signal in `growth_signal` as one line **with source**: `"FY24 revenue up 2.1x to ₹X Cr (Reported: https://entrackr.com/...)"`. If none: leave `null`.
4. No duplicates of the same parent group unless they market separately (e.g. Mia by Tanishq vs Tanishq).
5. International aspirational brands: max 2–3; mark them in `why` as "aspirational, not India-comparable on price/channels".
6. Do not include the client. The client's data lives in `research/_client/`.

### `competitors.json` (CompetitorList)

```json
{
  "competitors": [
    {
      "name": "Example Jewels",
      "slug": "example-jewels",
      "url": "https://examplejewels.in",
      "instagram": "https://www.instagram.com/examplejewels/",
      "youtube": null,
      "facebook_page": "Example Jewels",
      "group": "direct",
      "why": "Demi-fine jewellery, ₹500–2,500, women 18–30, India D2C + marketplaces",
      "growth_signal": "Seed round of ₹X Cr in 2025 (Reported: https://inc42.com/...)"
    }
  ],
  "deep_dive": ["example-jewels"]
}
```

(Fictional example showing one entry; the real file needs 4–20 entries and 3–5 `deep_dive` slugs, with real, checked URLs.)

Rules: 4–20 entries, unique slugs, `group` ∈ direct/aspirational/adjacent, `deep_dive` slugs must exist in the list (or be `_client`). `facebook_page` = the exact page name in the Ad Library (helps `$AG ads meta`). Run `$AG validate <audit-dir>` after writing.

## 2. Choosing 3–5 `deep_dive` brands (default 4)

These are reverse-engineered by the growth-pattern-analyst (S3b). Pick by this order:

1. **Strongest documented social growth spike**: a visible hike on Social Blade, or press about their Instagram growth, or a public follower jump (e.g. 50k → 500k in 18 months).
2. **Similar** to the client in category, price band and audience. A spike in a ₹50k-ticket brand teaches little to a ₹999 brand.
3. **Evidence-rich**: active Instagram with visible engagement, Ad Library presence, founder interviews.
4. **Diversity of playbooks**: avoid picking 4 brands that all grew the same way, if a 4th with a different route exists.
5. At most 1 international aspirational brand among the deep dives.

Write the reason per deep-dive pick in `02-market-research.md` ("Deep-dive picks" table: brand | spike evidence | similarity | why chosen).

## 3. Website, offer and funnel checklist (competitor-analyst)

Start from `research/<slug>/website.json` (written by the orchestrator's `$AG scan-competitors <audit-dir>` in S2b, together with `seo.json` and `brand-identity.json`; free to read). If it is missing, run `$AG crawl <url> --out research/<slug>/website.json`; if `"blocked": true` or exit 2, use Firecrawl on the home page + 1 product page. Then 1–2 Firecrawl scrapes for gaps.

| Area | Check | Where |
|---|---|---|
| Positioning | Headline promise, USP, who it is for | `title`, `description`, `headlines`, home page |
| Price | Min / median / max, entry SKU, hero SKU price | `price_stats`, `products` |
| Discounting | Share of SKUs discounted, depth, always-on sale? | `price_stats.discounted_share`, `offers` |
| Offers | Free shipping threshold, first-order code, BOGO, bundles, COD, prepaid discount | `offers`, PDP, cart |
| Trust | Reviews count + rating, review photos, certifications (BIS hallmark, dermatologically tested, FSSAI), return policy, warranty | `rating`, `review_count`, `stack.reviews`, PDP |
| Funnel entry | Pop-up (email / WhatsApp / spin wheel), quiz, lead magnet | home page |
| PDP quality | Video, model shots, size guide, UGC gallery, "complete the look" | product pages |
| Checkout | COD, UPI, EMI, one-click (GoKwik, Shiprocket Checkout, Simpl, Razorpay Magic Checkout) | `stack.payments`, cart |
| Retention | Loyalty, referral, subscription, WhatsApp opt-in, email capture | `stack.marketing`, `stack.chat`, footer |
| Channels | Marketplaces linked, store locator, app download, corporate gifting page | footer, nav, `pages` |
| Content | Blog / guides / lookbook, FAQ depth | `pages`, `/blogs/` |

### Reading `website.json`

| Field | What it tells you |
|---|---|
| `blocked: true` | Crawl failed. Use Firecrawl on the home page + 1 PDP. Note it |
| `price_stats.median` | Price band. Compare with client median (± 50% = direct) |
| `price_stats.discounted_share` | > 0.5 = discount-led brand; < 0.1 = full-price / premium positioning |
| `offers[]` | Banners: "Flat 20% off", "Free shipping above ₹999", "Buy 2 get 1" |
| `stack.platform` | shopify / woocommerce / custom. Shopify = fast D2C testing, app ecosystem |
| `stack.analytics` | `meta-pixel` = runs or plans Meta ads; `gtm`/`ga4` = measurement maturity; `clarity`/`hotjar` = CRO work |
| `stack.marketing` | `klaviyo` / `moengage` / `webengage` / `wigzo` / `netcore` = email/push/SMS retention programme (L12) |
| `stack.chat` | `whatsapp`, `interakt`, `gallabox`, `wati`, `limechat` = WhatsApp commerce / support (L12) |
| `stack.payments` | `cod` = COD offered (India mass market); `razorpay`/`cashfree`/`payu` = gateway; `gokwik`/`simpl` = checkout optimisation |
| `stack.reviews` | `judgeme`/`yotpo`/`okendo`/`loox` = review collection = UGC/testimonial engine (L03) |
| `stack.other` | Loyalty (`smile`, `nector`, `growave`), referral, subscription (`recharge`), quiz apps |
| `socials` | Official handles; confirms the right Instagram/YouTube for other analysts |
| `rating`, `review_count` | Social proof scale. ≥1,000 reviews = strong review engine |
| `categories` | Range breadth; launch cadence when compared with older snapshots |

What the stack implies is `(Inferred)` unless you see the feature on the page ("Klaviyo script present (Verified: url), suggesting an email flow programme (Inferred)").

## 4. Business levers L10–L15: heavy / some / none

The competitor-analyst owns these six and writes `research/<slug>/levers-business.json`.

| Lever | heavy | some | none |
|---|---|---|---|
| **L10 SEO and content marketing** | Blog/guide hub with ≥20 articles and posts in last 90 days, or category pages with real copy + FAQ schema, or Semrush shows meaningful organic traffic | Blog exists but thin/stale (<20 posts or nothing in 6 months) | No blog, no content pages |
| **L11 Marketplaces** | Listed on ≥3 of Amazon, Flipkart, Myntra, Nykaa, Ajio, Meesho, Tata CLiQ, FirstCry, or brand store with ≥50 SKUs, or bestseller badges; quick commerce (Blinkit/Zepto/Instamart) listing also counts | 1–2 marketplaces or a handful of SKUs | D2C only |
| **L12 Retention, WhatsApp, email, loyalty, referral** | ≥3 of: email/SMS tool, WhatsApp marketing tool, loyalty programme, referral programme, subscription, membership | 1–2 of these | None visible |
| **L13 Community, PR and brand partnerships** | ≥3 press features in 12 months, or co-branded collections/collabs, or an owned community (club, app community, WhatsApp community, events series) | 1–2 press pieces or one collab | Nothing found |
| **L14 Local / offline** | ≥5 stores, or shop-in-shops, or recurring pop-ups/exhibitions | 1–4 stores, occasional pop-ups, flea markets | Online only |
| **L15 B2B, corporate gifting and wholesale** | Dedicated corporate-gifting / bulk page with form or catalogue, wholesale/distributor programme, named B2B clients | Mention/contact for bulk orders only | Nothing |

### `levers-business.json` example

```json
{
  "brand": "example-jewels",
  "dimension": "business",
  "researched": "2026-12-18",
  "levers": {
    "L10": {"use": "some", "evidence": [{"observation": "Blog with ~12 styling posts, last post Aug 2026", "source": "https://examplejewels.in/blogs/news"}]},
    "L11": {"use": "heavy", "evidence": [{"observation": "Brand store on Myntra and Nykaa Fashion with 100+ SKUs", "source": "https://www.myntra.com/example-jewels"}]},
    "L12": {"use": "some", "evidence": [{"observation": "Klaviyo script and WhatsApp widget on site", "source": "https://examplejewels.in"}]},
    "L13": {"use": "none", "evidence": []},
    "L14": {"use": "unknown", "evidence": []},
    "L15": {"use": "none", "evidence": []}
  }
}
```

(Fictional example. Exactly L10–L15, no more, no less; heavy/some need ≥1 URL.)

## 5. Writing `03-competitor-intelligence.md`

1. TL;DR (3–5 lines): what the category does, what nobody does, where the client stands.
2. Price-band table: brand | median ₹ | discounted share | free-shipping threshold | COD | marketplaces.
3. Offer patterns (what ≥3 brands do) and outliers.
4. Funnel/trust gaps of the client vs the best 3 competitors.
5. L10–L15 table: brand × lever with heavy/some/none/unknown.
6. Growth signals table: brand | signal | source.
7. Open questions / gaps.
