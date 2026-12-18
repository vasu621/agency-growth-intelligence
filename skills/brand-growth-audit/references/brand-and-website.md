# Brand identity and website experience (levers L16, L17)

Read by: brand-experience-analyst (owner), brand-researcher (client scan), creative-strategist, growth-director.

The tool measures; you judge. `$AG brand-identity <url> --brand <slug> --out research/<slug>/brand-identity.json`
saves three screenshots next to the JSON (`brand-desktop.jpg`, `brand-desktop-full.jpg`, `brand-mobile.jpg`) and
records what the rendered page really uses:

| Field | Meaning |
|---|---|
| `heading_font`, `body_font`, `button_font`, `fonts[]` | computed font families (most used first) |
| `font_sources` | Google Fonts / Adobe / Shopify fonts / self-hosted names actually loaded |
| `palette[]` | colours by share of painted screen area; `background`, `text_color`, `button_bg`, `button_text` |
| `logo_url`, `theme_color`, `og_image` | identity assets |
| `headlines`, `ctas` | tone of voice and calls to action as written |
| `popups_on_load` | dialogs/modals visible right after load (mobile popups hurt conversion) |

Open the screenshots with the Read tool (it shows images). Every judgement is `(Inferred)` with the screenshot path
as its evidence, e.g. `(Inferred: research/giva/brand-mobile.jpg)`.

## 1. Look and feel: what to judge (score each 0–10 in `ratings-brand.json`)
| Criterion | 5 looks like | 1 looks like |
|---|---|---|
| Distinctiveness | you would know the brand with the logo covered (own colour, type, photo style) | generic theme, stock look |
| Price-band fit | looks as premium as its prices (₹2–5k demi-fine needs editorial calm, real skin, macro detail) | discount-store feel at premium prices, or luxury look with "70% OFF" everywhere |
| Typography | 1–2 families, clear hierarchy, readable on mobile (≥ 14 px body) | 3+ families, all caps everywhere, tiny text |
| Photography | consistent lighting and styling; on-model + macro + lifestyle | mixed styles, low resolution, AI artefacts |
| Tone of voice | headlines and CTAs sound like one person; specific | "Shop now" only, or mixed tones |
| Consistency | website ↔ Instagram grid ↔ ads look like the same brand (compare with the 12 grid posts and long-running ads) | each channel looks like a different brand |

Write the brand in one line: *"Calm, editorial, gold-on-cream, Nunito Sans, celebrity-led"*.

## 2. Website experience (mobile first)
| Check | How | Good |
|---|---|---|
| Speed | `brand-identity.json` → `mobile_lcp_seconds`, `mobile_load_seconds`, `page_weight_kb`, `requests` (local Chromium, slow 4G + 4× CPU, so slower than Google's numbers; compare brands with each other); `seo.json` → `pagespeed_mobile` when Google answered | the fastest third of the set; page weight under 3 MB; LCP rarely below 5 s under this throttling |
| Popups | `popups_on_load`, mobile screenshot | 0–1, closable, not covering the product |
| First screen | mobile screenshot | value proposition + offer + one clear CTA visible without scrolling |
| Offer clarity | `website.json` → `offers` | one offer, with an end date and the condition stated |
| Trust | `website.json` stack + product page | COD, free returns / exchange, delivery date, reviews with count, payment badges, WhatsApp |
| Product page | open 1 best-seller (WebFetch) | ≥ 5 images incl. on-model and scale, material / plating facts, reviews, size, delivery estimate, sticky add-to-cart |
| Checkout | stack (GoKwik, Shopflo, Razorpay Magic) | one-click checkout and COD options shown |

Do not place orders or create accounts.

## 3. Levers
- **L16 Website experience and conversion**: heavy = fast-ish (≥ 50 or clearly better than category), clear
  offer, strong trust, good product pages; some = 2–3 of these; none = slow, cluttered, weak trust.
- **L17 Brand identity and creative consistency**: heavy = distinctive and consistent across site / Instagram / ads;
  some = consistent but generic, or distinctive but inconsistent; none = generic and inconsistent.
Evidence for heavy/some: the brand's URL plus what you saw (screenshots are local files; cite the page URL as
`source` and mention the screenshot in the observation).

## 4. What it means for the client
- A weak site with strong Instagram means ads and creators leak at the landing page: fix L16 before scaling L08.
- A strong identity is what makes AI content (L05) and UGC (L03) recognisable; with a weak identity, AI posts look
  generic.
- Recommend changes as **Fix** items with a measurable target (e.g. "mobile LCP on slow 4G 23 s → under 10 s; remove the second
  popup; add delivery date on product pages; conversion rate +15% in 60 days (estimate)").
