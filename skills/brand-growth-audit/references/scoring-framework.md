# Scoring framework

Read by: growth-director (S5: writes `09-strategy-scores.json`, runs `$AG score <audit-dir>`, which writes `09-strategy-prioritization.md` and the computed scores; S7 uses the result for the roadmap).

Numbers here mirror `config/scoring_config.yaml`. If they ever differ, the config wins (Python reads the config).

---

## 1. The formula

```
fit = (0.25 × audience_fit + 0.25 × industry_evidence + 0.20 × objective_fit
       + 0.15 × budget_feasibility + 0.15 × expected_impact) / 5 × 100
```

| Fit | Priority |
|---|---|
| ≥ 75 | HIGH |
| 55–74 | MEDIUM |
| < 55 | LOW |
| capped lever (see §3) with fit ≥ 55 | Medium (Test), never HIGH |

Quick reference: all factors 3 → fit 60 (MEDIUM). All 4 → 80 (HIGH). (5,4,5,4,4) → 89. (3,2,3,4,3) → 58.

You choose the five factors (integers 1–5). Python computes fit, priority, cap, confidence and budget.

## 2. Factor anchors

### audience_fit (weight 0.25): does the client's audience live here and respond to this?
| Score | Anchor |
|---|---|
| 5 | Client's core audience is clearly on this channel/format AND responds: client or close comparables show breakouts/engagement here (cite `social-growth.json`, ads long runners) |
| 4 | Audience present; comparables with the same audience get results; client not yet tested |
| 3 | Partly present or mixed signals (e.g. 25–40 audience for trend reels) |
| 2 | Weak presence (e.g. 45+ buyers for meme reels; B2B buyers on Instagram) |
| 1 | Audience not there (e.g. LinkedIn for teen fashion) |

### industry_evidence (weight 0.25): how many comparables use it (from `08-competitor-matrix.json`)
Let n = comparables with a known value for this lever (heavy / some / none; exclude `unknown`).

| Score | Anchor |
|---|---|
| 5 | ≥ 50% of n are **heavy** |
| 4 | 25–49% heavy, or ≥ 60% heavy + some |
| 3 | ≥ 30% heavy + some (and at least 2 brands) |
| 2 | 1 brand heavy/some, or < 30% use it; or only `extra_evidence` (e.g. an international case study) |
| 1 | No comparable uses it and no extra evidence |

Weight deep-dive brands and `direct` brands more when two anchors are borderline; say so in `reason`.

### objective_fit (weight 0.20): does it serve the stated objective (sales / leads / awareness / launch)?
| Score | Anchor |
|---|---|
| 5 | Directly moves the objective within 90 days (e.g. Meta ads for sales; lead ads for leads) |
| 4 | Strong support (e.g. UGC feeding sales ads; micro wave for a launch) |
| 3 | Indirect (e.g. organic reels for sales) |
| 2 | Mostly serves another objective (e.g. PR for a sales goal) |
| 1 | Unrelated in this period (e.g. SEO for a 30-day launch) |

### budget_feasibility (weight 0.15): can the budget run it at a meaningful level?
Judge against `monthly_budget_inr`; if null, against the middle scenario (₹3L/month) and say so.

| Score | Anchor |
|---|---|
| 5 | Runs at a meaningful level with < 20% of the monthly budget |
| 4 | Needs 20–35% |
| 3 | Needs 35–50%, or only at test scale |
| 2 | Only a token test is possible |
| 1 | Cannot run meaningfully (e.g. celebrity on ₹1L/month) |

Minimum meaningful monthly cost (estimate): L01 ₹40k–₹1L · L02 ₹5L+ · L03 ₹20k–₹60k · L04 ₹50k–₹1.5L · L05 ₹10k–₹30k · L06 ₹0–₹20k (founder time + editor) · L07 ₹30k–₹80k · L08 ₹75k+ media · L09 ₹30k+ media · L10 ₹30k–₹60k · L11 ₹30k–₹1L incl. marketplace ads · L12 ₹10k–₹30k · L13 ₹30k–₹1L · L14 ₹20k–₹1.5L per event · L15 ₹10k–₹40k · L16 ₹20k–₹80k · L17 ₹30k–₹1.5L one-off.

### expected_impact (weight 0.15): size of the 90-day upside
| Score | Anchor |
|---|---|
| 5 | Could move the primary KPI ≥ 20% in 90 days (estimate); comparables show big results (long runners, hike months) |
| 4 | 10–20% |
| 3 | 5–10%, or large but slow |
| 2 | Small, or pays off after 6+ months |
| 1 | Negligible in 90 days |

## 3. Evidence cap rule

From `scoring_config.yaml → evidence_rule.cap_without_evidence: 2`:
- If **no comparable** is heavy or some for a lever in the matrix **and** you give no `extra_evidence`, Python caps `industry_evidence` at **2** and the lever can be at most **Medium (Test)**.
- To lift the cap, add `extra_evidence` entries with real URLs (e.g. an international case study, a press article on the tactic in the category). Do not add weak or unrelated links just to lift the cap; the evidence-auditor checks them.
- Do not score industry_evidence above 2 for such a lever in the first place.

## 4. Confidence (computed)

| Brands with sourced evidence (heavy/some with URL, plus extra_evidence sources) | Confidence |
|---|---|
| ≥ 3 | high |
| 1–2 | medium |
| 0 | low |

Low-confidence HIGH levers should not appear: if one does, re-check the inputs.

## 5. Budget split (computed by `$AG score`)

Scenarios: ₹1,00,000 · ₹3,00,000 · ₹10,00,000 per month, plus the client's budget if given.

| Case | HIGH pool | MEDIUM pool | Reserve |
|---|---|---|---|
| HIGH and MEDIUM levers exist | 75% | 20% | 5% |
| Only HIGH | 95% | – | 5% |
| Only MEDIUM | – | 90% | 10% |

- LOW levers get no budget.
- Inside a pool, money follows **fit × spend intensity** (L01 1.5 · L02 3.0 · L03 1.0 · L04 1.5 · L05 0.5 · L06 0.5 · L07 0.5 · L08 3.0 · L09 2.0 · L10 1.0 · L11 2.0 · L12 0.5 · L13 1.0 · L14 0.5 · L15 1.0 · L16 1.0 · L17 1.0).
- Medium (Test) levers are test budgets in the medium pool; confirm in the computed output.

Illustration (hypothetical: ₹3L, HIGH = L08 fit 86, L01 fit 80, L07 fit 82): weights 258, 120, 41 (total 419); HIGH pool ₹2,25,000 → L08 ≈ ₹1,38,500, L01 ≈ ₹64,400, L07 ≈ ₹22,000. Check the split makes sense (e.g. L02 at ₹30k is pointless; if so, lower its budget_feasibility and rerun).

## 6. `09-strategy-scores.json` format

Rules:
- `brand`: client slug. `objective`: one of `sales`, `leads`, `awareness`, `launch`. `monthly_budget_inr`: number or `null`.
- `strategies`: **all 17 IDs L01–L17, each exactly once.**
- `scores`: five integers 1–5.
- `reason`: 1–3 sentences naming the brands/counts behind the scores (the matrix evidence is attached automatically).
- `first_actions`: **2–4** concrete steps (verb first, who/when).
- `kpis`: **2–3**, with targets labelled estimate.
- `extra_evidence`: optional list of `{"observation": "...", "source": "https://..."}`.

Example (fictional brand, shortened text):

```json
{
  "brand": "example-jewels",
  "objective": "sales",
  "monthly_budget_inr": 300000,
  "strategies": [
    {"id": "L01", "scores": {"audience_fit": 5, "industry_evidence": 4, "objective_fit": 4, "budget_feasibility": 4, "expected_impact": 4},
     "reason": "6 of 12 comparables heavy; 3 of 4 deep-dive hikes coincided with micro collab waves.",
     "first_actions": ["Shortlist 30 creators from 06 file and seed 20 by week 2", "Whitelist top 3 posts as partnership ads by week 4"],
     "kpis": ["20 collab posts/month (estimate)", "Partnership-ad CPA ≤ brand-ad CPA (estimate)"]},
    {"id": "L02", "scores": {"audience_fit": 4, "industry_evidence": 2, "objective_fit": 2, "budget_feasibility": 1, "expected_impact": 2},
     "reason": "Only the 2 largest aspirational comparables use celebrities; ₹3L budget cannot fund it.",
     "first_actions": ["Revisit at ₹10L+/month", "Track mid-tier creators who may grow into macro"],
     "kpis": ["n/a this quarter", "Shortlist of 3 macro options ready"]},
    {"id": "L03", "scores": {"audience_fit": 5, "industry_evidence": 4, "objective_fit": 4, "budget_feasibility": 5, "expected_impact": 4},
     "reason": "UGC try-on ads are 4 of the 9 long runners across direct competitors.",
     "first_actions": ["Add WhatsApp photo-review request on day 5 after delivery", "Commission 8 UGC try-on videos"],
     "kpis": ["150 photo reviews in 90 days (estimate)", "UGC ad CTR ≥ 1.2% (estimate)"]},
    {"id": "L04", "scores": {"audience_fit": 4, "industry_evidence": 3, "objective_fit": 3, "budget_feasibility": 3, "expected_impact": 3},
     "reason": "Premium competitors run quarterly campaign shoots; client PDP images are weak.",
     "first_actions": ["One festive shoot day in month 1", "Shot list covering PDP, 9:16 and 4:5 ads"],
     "kpis": ["40 usable assets per shoot (estimate)", "PDP conversion +10% (estimate)"]},
    {"id": "L05", "scores": {"audience_fit": 3, "industry_evidence": 2, "objective_fit": 3, "budget_feasibility": 5, "expected_impact": 3},
     "reason": "One comparable uses AI scenes; accuracy risk for plating colour.",
     "first_actions": ["Test 3 AI festive scenes with real product composited", "A/B vs real creative in one ad set"],
     "kpis": ["Hook rate vs control", "Cost per usable asset ≤ ₹2k (estimate)"]},
    {"id": "L06", "scores": {"audience_fit": 3, "industry_evidence": 2, "objective_fit": 2, "budget_feasibility": 5, "expected_impact": 2},
     "reason": "Founder-led content seen at 1 of 12 comparables.",
     "first_actions": ["Founder story reel pilot (2 posts)", "Measure vs brand reels"],
     "kpis": ["Reach per founder reel vs median", "Saves and shares"]},
    {"id": "L07", "scores": {"audience_fit": 5, "industry_evidence": 5, "objective_fit": 3, "budget_feasibility": 5, "expected_impact": 4},
     "reason": "8 of 12 comparables heavy on reels; reels are 80% of breakouts across deep dives.",
     "first_actions": ["Move to 16 reels/month with 2 named series", "Weekly trend review"],
     "kpis": ["Breakout rate ≥ 10% (estimate)", "Followers +8%/month (estimate)"]},
    {"id": "L08", "scores": {"audience_fit": 5, "industry_evidence": 5, "objective_fit": 5, "budget_feasibility": 4, "expected_impact": 4},
     "reason": "9 of 12 comparables heavy (≥20 active ads); long runners are creator/UGC try-ons.",
     "first_actions": ["Fix CAPI + purchase event", "Launch Advantage+ sales with 15 creatives", "Catalogue retargeting 1–14 days"],
     "kpis": ["Blended ROAS ≥ 2.0 (estimate)", "CPA ≤ ₹600 (estimate)"]},
    {"id": "L09", "scores": {"audience_fit": 3, "industry_evidence": 3, "objective_fit": 4, "budget_feasibility": 4, "expected_impact": 3},
     "reason": "4 of 12 run Search/Shopping; category search volume is moderate.",
     "first_actions": ["Brand search campaign", "Shopping/PMax on 30 bestsellers after feed fix"],
     "kpis": ["Shopping ROAS ≥ 3 (estimate)", "Brand impression share ≥ 90%"]},
    {"id": "L10", "scores": {"audience_fit": 3, "industry_evidence": 2, "objective_fit": 2, "budget_feasibility": 4, "expected_impact": 2},
     "reason": "Most comparables have thin blogs; slow payoff.",
     "first_actions": ["Rewrite top 10 collection page descriptions", "4 styling guides/month"],
     "kpis": ["Organic sessions +20% in 90 days (estimate)", "10 keywords in top 10"]},
    {"id": "L11", "scores": {"audience_fit": 4, "industry_evidence": 4, "objective_fit": 4, "budget_feasibility": 3, "expected_impact": 4},
     "reason": "7 of 12 sell on Myntra/Nykaa Fashion; client is D2C only.",
     "first_actions": ["List 40 SKUs on Myntra", "Marketplace ads ₹20k/month test"],
     "kpis": ["Marketplace GMV share 15% by day 90 (estimate)", "Rating ≥ 4.2"]},
    {"id": "L12", "scores": {"audience_fit": 4, "industry_evidence": 4, "objective_fit": 4, "budget_feasibility": 5, "expected_impact": 3},
     "reason": "6 of 12 run Klaviyo/WhatsApp tools; client has no flows.",
     "first_actions": ["WhatsApp opt-in at checkout", "Abandoned cart + post-purchase flows"],
     "kpis": ["Repeat rate 90-day +3 pts (estimate)", "Owned-channel revenue 15% (estimate)"]},
    {"id": "L13", "scores": {"audience_fit": 3, "industry_evidence": 3, "objective_fit": 2, "budget_feasibility": 3, "expected_impact": 2},
     "reason": "4 comparables did co-branded drops; PR for sales is indirect.",
     "first_actions": ["Pitch founder story to 5 D2C publications", "Plan one co-branded festive drop"],
     "kpis": ["3 press features (estimate)", "Collab drop sell-through"]},
    {"id": "L14", "scores": {"audience_fit": 4, "industry_evidence": 3, "objective_fit": 3, "budget_feasibility": 4, "expected_impact": 3},
     "reason": "4 comparables do pop-ups; jewellery benefits from touch-and-feel.",
     "first_actions": ["One Mumbai pop-up in month 2", "QR to WhatsApp community at the stall"],
     "kpis": ["Sales per event ≥ 3× cost (estimate)", "300 WhatsApp sign-ups per event (estimate)"]},
    {"id": "L15", "scores": {"audience_fit": 3, "industry_evidence": 3, "objective_fit": 3, "budget_feasibility": 4, "expected_impact": 3},
     "reason": "3 comparables have corporate gifting pages; festive window is open.",
     "first_actions": ["Launch corporate gifting page + PDF catalogue", "LinkedIn outreach to 100 HR leads"],
     "kpis": ["20 B2B leads (estimate)", "B2B AOV ≥ ₹25k (estimate)"]}
  ]
}
```

(Fictional numbers. In a real file every brand count comes from the matrix.)

## 7. Procedure

1. Read `08-competitor-matrix.json/.md`, `03`–`07` files, `01`/`02` files and the audit context (objective, budget).
2. For each of L01–L17, decide the five factors with the anchors above; write `reason` with brand counts.
3. Write `09-strategy-scores.json` in the audit dir.
4. Run `$AG validate <audit-dir>` → fix errors (missing IDs, 1 first_action, 4 KPIs, non-URL sources).
5. Run `$AG score <audit-dir>` → read `09-strategy-prioritization.md` and the computed output.
6. Sanity check: usually 3–6 HIGH levers (focus; more means the anchors were applied loosely); no HIGH with low confidence; budget lines feasible at each scenario; Medium (Test) levers have a test design. Adjust factors with a reason and rerun if needed (do not tune factors to force a wanted result).
7. Report to the orchestrator: HIGH list, Medium list, capped levers, budget lines at the client budget.
