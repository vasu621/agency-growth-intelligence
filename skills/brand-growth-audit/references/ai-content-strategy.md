# AI content strategy

Read by: social-media-analyst (S3: judging L05 for competitors), creative-strategist (S6: AI section of `10-creative-strategy.md`).

Also read: social-media-analysis.md §7 (recognising AI content), influencer-marketing.md §8 (disclosure).

---

## 1. When AI content fits and when it fails

| Fits well | Fails or is risky |
|---|---|
| Scene/mood visuals around a real product photo (backgrounds, seasons, festive sets) | Close-ups where the product detail is the sale: jewellery stones, metal finish, fabric texture, print accuracy |
| Concept testing: 10 hooks/visual routes before a real shoot | Trust categories: skincare results, supplements, medical/clinic outcomes, real estate (render ≠ delivered flat), food taste/portion |
| Stylised / surreal reels, scroll-stopping openers (first 2 s) | "Before/after" or testimonials (misleading; ASCI and consumer-law risk) |
| Localisation: voice-overs in Hindi/Tamil/Telugu/Bengali/Marathi, subtitles, lip-sync | Faces of real people/celebrities without consent |
| Volume variations for Meta ads (backgrounds, aspect ratios, colourways) | Fit/size claims in fashion (drape, fit on body types) |
| Explainers, animated infographics for education/B2B | Premium brands whose equity is craft and "real" |
| Product-in-scene for home décor, electronics, packaged goods | Anything where a return happens if the product looks different |

Rule of thumb: **AI for the world around the product, real capture for the product itself.** When the product is AI-rendered, QA must prove it matches the real SKU.

Category notes:
- **Jewellery / demi-fine:** AI models and sets work for mood; stones, plating colour and scale must come from real photos (composited or reference-locked). Show a real on-hand shot in every ad set.
- **Fashion:** AI try-on/models OK for lookbook volume; fabric movement and fit often wrong; keep real try-on reels for conversion.
- **Beauty/skincare:** AI for packaging-in-scene and ingredient animations only; never AI skin results.
- **Food/beverage:** AI for set/mood; real food for hero shots (FSSAI/ASCI misleading-representation risk).
- **Edtech/B2B:** AI avatars, explainers and localisation are high value.

## 2. Use cases (with typical tools)

| Use case | What it is | Tools (examples) | Output |
|---|---|---|---|
| AI reels | 5–15 s cinematic clips, surreal openers, trend visuals | Higgsfield, Kling, Runway, Veo, Sora | Reel openers, full short reels |
| AI models / virtual try-on | Product worn by generated models, multiple skin tones/body types | Higgsfield, Photoroom, Botika-type tools | Catalogue and lookbook images |
| Product-in-scene | Real packshot placed in generated environments | Photoroom, Adobe Firefly, Midjourney + compositing | Feed images, ad variations |
| AI UGC-style ads | Avatar presenting the product talking-head style | Arcads/Creatify-type avatar tools, HeyGen | Ad variations (must be disclosed; never posed as a real customer) |
| Localisation / voice | Dubbing, voice clones (with consent), subtitles | ElevenLabs, HeyGen, CapCut | Regional-language versions |
| Static ad volume | Backgrounds, sizes, colourways from one master | Canva, Firefly, Photoroom | 20–50 variants per concept |

Tools change fast: name them as examples, not endorsements. Prices are estimates.

## 3. Higgsfield prompt structure

Write prompts in this order (one line each, then combine):

| Part | What to specify | Example |
|---|---|---|
| 1. Subject | Who/what, age range, look, action | "Indian woman, mid-20s, natural makeup, adjusting her earring, smiling slightly" |
| 2. Product details | Exact SKU features from the real photo; upload reference image | "18K gold-plated hoop earrings, 25 mm, thin twisted band, no stones, warm yellow-gold finish (reference image attached)" |
| 3. Setting | Place, props, time, season | "Mumbai apartment balcony at golden hour, diya and marigold in background (Diwali)" |
| 4. Camera move | Shot type and motion | "Slow push-in from medium to close-up on the ear, 35 mm look, shallow depth of field" |
| 5. Lighting | Source, mood | "Warm sunset backlight, soft fill on face, sparkle highlights on metal" |
| 6. Style | Look and references | "Editorial, Vogue India style, natural skin texture, film grain light" |
| 7. Duration | Seconds, beats | "5 s: 0–2 s face, 2–5 s close-up of earring" |
| 8. Aspect | Format | "9:16 vertical, safe zones for captions top and bottom" |
| 9. Negatives | What to avoid | "No extra earrings, no distorted fingers, no text, no logo changes" |

Combined example:
```
Indian woman, mid-20s, natural makeup, adjusting her earring and smiling slightly.
Product: 18K gold-plated twisted hoop earrings, 25 mm, warm yellow-gold, no stones (match reference image exactly).
Setting: Mumbai balcony at golden hour, diya and marigolds softly blurred behind.
Camera: slow push-in from medium shot to close-up on the ear, shallow depth of field.
Lighting: warm sunset backlight, soft fill, small sparkle highlights on the metal.
Style: editorial, natural skin texture, light film grain.
Duration: 5 s. Aspect: 9:16.
Avoid: extra jewellery, distorted hands, text, changes to the earring shape.
```

Generate 4–8 variants per prompt; keep a prompt log (prompt, seed/settings, tool, date, chosen output).

## 4. QA checklist (every AI asset, before posting or ads)

- [ ] Product matches the real SKU: shape, size/scale, colour, finish, stone count, print, logo, packaging text.
- [ ] Hands, fingers, ears, teeth, eyes correct in every frame.
- [ ] No morphing of product between frames; no flicker on logos/text.
- [ ] Skin tones and features natural; diverse and appropriate for the Indian audience.
- [ ] No real person's likeness or celebrity look-alike; no copyrighted characters, music or logos.
- [ ] Claims in captions/voice are true for the real product (no implied results).
- [ ] Cultural check: festivals, attire, religious symbols used respectfully.
- [ ] Disclosure applied (section 5).
- [ ] Side-by-side with real product photo approved by the brand.
- [ ] Final export: 9:16 1080×1920 for reels, 4:5 for feed, captions inside safe zones.

## 5. Disclosure

- Use Instagram/Facebook "AI info" labelling when the content is photorealistic AI (Meta applies labels and expects disclosure of realistic AI video/audio).
- Caption line such as "Visuals created with AI; product shown is real" when the product is real and the scene is AI.
- AI avatars/virtual influencers: disclose they are not real people (ASCI).
- AI "UGC" ads must not pretend to be real customers or testimonials.
- India rules on labelling synthetically generated content are evolving (MeitY IT Rules amendments); check the current position before scaling AI ads.

## 6. Cost and time vs shoots (estimates, India, 2025–26)

| Approach | Cost per finished asset (estimate) | Time | Best for |
|---|---|---|---|
| Studio/campaign shoot (team, model, location) | ₹50k–₹3L per shoot day; 20–60 assets/day | 1–3 weeks incl. planning | Hero campaigns, launches, product truth |
| In-house phone content | ₹1k–₹5k per asset (staff time) | Same day | Volume organic, BTS, founder |
| Creator UGC (no posting) | ₹3k–₹15k per video | 1–2 weeks | Ads, testimonials |
| AI images (product-in-scene) | ₹300–₹2k per usable image incl. QA | Hours | Ad variants, seasonal backgrounds |
| AI reel (5–15 s) | ₹2k–₹15k per usable clip incl. iterations, editing, QA | 1–3 days | Openers, trend visuals, concept tests |
| AI localisation (voice + subtitles) | ₹500–₹3k per language version | Hours | Regional reach |

Tool subscriptions (Higgsfield, Runway, etc.) roughly ₹1.5k–₹10k per seat per month plus credits (estimate; check current pricing).

Recommended blend for most D2C clients: 1 real shoot per month or quarter for product truth + AI for variations, seasonal sets and openers + creators for trust.

## 7. Writing the AI section (creative-strategist)

1. Fit verdict for the client (High / Medium / Low) and why (category accuracy risk, trust need, competitor use from L05 matrix).
2. 3–5 concrete AI concepts with a Higgsfield prompt each.
3. Where AI is not to be used for this brand.
4. Production cadence and cost per month per budget scenario (estimate).
5. QA owner and disclosure line.
6. Test design: AI vs real creative in the same ad set; KPIs: hook rate (3 s views ÷ impressions), CTR, CPA, comment sentiment ("is this AI?").
