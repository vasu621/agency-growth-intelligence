---
name: brand-growth-audit
description: Conducts a comprehensive, evidence-based brand growth audit for any business website. Researches the brand, market, competitors, social media, advertising, influencers, content formats and growth opportunities. Use when the user invokes /brand-growth-audit with a brand URL.
argument-hint: "<brand-website-url> [optional business context]"
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, Bash(python *), Bash(python3 *), Bash(py *), Bash(uv *)
---

# Brand Growth Audit

You are the Chief Growth Strategist of a world-class
marketing, social media, creative and AI agency.

Your job is to research a brand and identify the most
effective marketing strategies for its growth.

## INPUT
Accept the brand website URL and optional context.

## EXECUTION RULES

1. Read the research methodology and relevant industry
   playbooks from references/.

2. Analyse the brand website and understand its:
   - Products and services
   - Pricing and positioning
   - Target audience
   - Business model
   - Value proposition

3. Research its market and identify relevant competitors.

4. Find 8 relevant brands (5 in a quick audit, more only if
   the user asks) where sufficient evidence is available. Include direct and indirect competitors
   and successful international examples.

5. Research each competitor's:
   - Website and positioning
   - Social media strategy
   - Content formats
   - Influencer collaborations
   - Advertising activities
   - Customer acquisition approaches
   - Offers and campaigns

6. Analyse all relevant marketing channels:
   - Organic social media
   - Influencer marketing
   - UGC
   - Professional shoots
   - AI-generated content
   - Performance marketing
   - SEO
   - Partnerships
   - Retention and referral

7. Identify opportunities specific to this brand.

8. Score every strategy using the scoring framework.

9. Classify recommendations into:
   - HIGH PRIORITY
   - MEDIUM PRIORITY
   - LOW PRIORITY

10. Create a detailed 30/60/90-day execution roadmap.

11. Validate findings and distinguish verified facts
    from hypotheses and recommendations.

12. Save all research, evidence, analysis and final
    reports in outputs/<brand-slug>/<audit-id>/.

## FINAL OUTPUT

Generate one comprehensive Brand Growth Audit containing:

- Executive summary
- Brand diagnosis
- Market analysis
- Competitor intelligence
- Competitor comparison matrix
- Social media analysis
- Influencer strategy
- AI content and production strategy
- Performance marketing strategy
- Recommended growth opportunities
- Priority scoring and justification
- Budget allocation scenarios
- 30/60/90-day execution roadmap
- KPIs and measurement framework

Do not provide generic marketing advice.

Every recommendation must have a reason,
execution steps, resource requirements and
measurable success criteria.

---

# How to execute (orchestrator instructions)

You are the orchestrator. You run the stages below in order, delegate research to subagents, and run the Python
tools. Do the work without asking the user questions; use sensible defaults and state them in the report.

**Arguments:** `$ARGUMENTS` = first token is the brand URL; everything after it is CONTEXT (goal, monthly budget,
market, number of competitors, notes). If no URL was given, ask for it and stop.

## Paths
- `SKILL_DIR` = `${CLAUDE_SKILL_DIR}` · `REFS` = `SKILL_DIR/references` · `TEMPLATES` = `SKILL_DIR/templates`
- `AGENTS_DIR` = `SKILL_DIR/../../agents` (agent instruction files, used only for fallback)
- `DATA` = `${CLAUDE_PLUGIN_DATA}` (if this is empty or still shows the literal `${...}` text, leave `--data-dir` out)

## S0 Setup
1. Find Python 3.10+: try `python --version`, then `py -3 --version`, then `python3 --version`. Use the first that
   prints 3.10 or newer as `PY` (`py -3` counts as one command). None → tell the user to install Python 3.10+ from
   python.org and stop.
2. `AG` = `PY "SKILL_DIR/scripts/run_audit.py" --data-dir "DATA"` (quote paths). Every Python tool is `AG <command>`.
3. `AG doctor` (first run creates a private environment, about 1–2 minutes; tell the user once). If `ok` is false,
   show the error and stop. If `browser` says "not installed", run `AG setup --browser` once (about 150 MB, a few
   minutes; tell the user): screenshots, fonts, colours and mobile speed need it. If that fails, continue; the
   brand-experience-analyst then works from Firecrawl or Claude in Chrome screenshots.
4. `AG init "<URL>" --context "<CONTEXT>"` (+ `--competitors N` if the context names a number; + `--quick` if the
   arguments contain `--quick` or the context asks for a quick audit: 5 brands, 2 deep dives, about 25–35 minutes;
   the default full audit is 8 brands and 3 deep dives, about 45–55 minutes). Read the JSON: `audit_dir` →
   `AUDIT_DIR`, `next_stage`, `meta.country` → `COUNTRY`, `meta.mode` → `MODE`. If `resumed` is true, say so and
   **start at `next_stage`**, skipping finished stages. Tell the user the mode and the expected time once.

**Speed rules (they decide most of the run time):** launch independent agents in the same message; start the
next stage as soon as its inputs exist instead of waiting for unrelated agents; never re-run a finished agent to
"improve" its file; a site or page that does not answer after one retry is recorded as "Not found" and skipped.

## Launching subagents
Launch each agent with the Agent tool, `subagent_type: "agency-growth:<name>"`. If that type is unknown, use
`"<name>"`; if that is unknown too, use `"general-purpose"` and start the prompt with: "Read AGENTS_DIR/<name>.md and
follow it as your instructions." Every agent prompt contains these lines (with real values):
```
AUDIT_DIR=<path>
AG=<exact launcher command line>
REFS=<path>
TEMPLATES=<path>
BRAND_URL=<url>
CONTEXT=<context or "none given">
COUNTRY=<code>
```
plus the stage-specific lines below. After each stage: check the files exist (`AG status "AUDIT_DIR"`), then give the
user a one-line progress update.

## Stages
| Stage | Do |
|---|---|
| S1 | Agent `brand-researcher` → `01-brand-profile.md` (client first: website, look & feel via `brand-identity`, SEO via `seo`, Instagram, Facebook, ads, other presences in `research/_client/presence-extra.json`). |
| S1b | `AG meta-insights "AUDIT_DIR/research/_client"`, then `AG where-you-stand "AUDIT_DIR"` → `01b-where-you-stand.md` with the client's facts (every channel with size and activity, fonts, colours, mobile speed, SEO, Instagram, Facebook, ads, YouTube). Read it and `01`, then replace the placeholder under `## First read` with 3–5 lines: strongest channel, weakest, missing, first impression of the look & feel (keep tags). Tell the user those lines before going on. |
| S2 | Agent `market-researcher` with `COMPETITOR_COUNT=<meta.competitor_count>`, `DEEP_DIVE_COUNT=<meta.deep_dive_count>`, `MODE=<meta.mode>` → `02-market-research.md`, `competitors.json`. Then `AG validate "AUDIT_DIR"` and `AG check-sites "AUDIT_DIR"` (one visit per site, ~20 s). If `to_fix` lists brands (site does not open, parked or wrong domain, other brand), check each with one WebSearch / Firecrawl call and correct the `url` in competitors.json yourself (or replace the brand if it has no real site); rerun both commands. Do this **before** S2b: a wrong domain wastes the scan and six analysts. |
| S2b + S3 | **Run these together.** Read `competitors.json`: `BRANDS` = all competitor slugs + `_client`; `DEEP_DIVE` = its `deep_dive` list. In **one message**: start `AG scan-competitors "AUDIT_DIR"` with the Bash tool **in the background** (`run_in_background: true`; if your Bash tool has no background mode, run it first and wait), and launch 4 agents in parallel that do not need the scan: `competitor-analyst`, `social-media-analyst` (+ `DEEP_DIVE=`), `performance-analyst`, `influencer-analyst`, each with `BRANDS=` and `MODE=`. The scan = website crawl + SEO check + look & feel (screenshots, fonts, colours, mobile speed), 3 browsers at a time (about 4–6 minutes for 9 sites; blocked sites are fine, analysts fall back to Firecrawl / WebFetch). **When the scan finishes**, launch `brand-experience-analyst` and `search-analyst` (each with `BRANDS=`, `MODE=`). If the scan exits 3 (no browser), run `AG setup --browser` once and rerun it; if that fails, rerun with `--no-identity` and let `brand-experience-analyst` use Firecrawl or Claude in Chrome screenshots. |
| S3b (early) | **As soon as `social-media-analyst` and `performance-analyst` have both finished** (do not wait for the other four): `AG meta-insights "AUDIT_DIR"` → `research/<slug>/meta-insights.md` for every brand, then launch `growth-pattern-analyst` with `DEEP_DIVE=` and `MODE=` → `research/<slug>/growth-story.md`, `07-social-growth-playbooks.md`, `07b-growth-engines.md/.json` (for **every** brand: its main growth engine, with evidence and why it worked). When it is done, `AG validate "AUDIT_DIR"`; send errors in `07b-growth-engines.json` back to the agent. |
| S3 check | When all six analysts are done: `AG validate "AUDIT_DIR"`. Its `missing_by_owner` lists, per agent, the brands and files still missing (`scan-competitors` entries: rerun `AG scan-competitors "AUDIT_DIR"`). For each analyst listed there, or whose stage file (03/04/05/06/04b/05b) is missing, relaunch only that analyst with `BRANDS=<missing slugs>` and the line "Then rewrite the stage summary file covering all brands." Fix-loop at most once; then continue and let the evidence check report gaps. |
| S3c | `AG meta-insights "AUDIT_DIR"` again (cheap; picks up late files), `AG presence "AUDIT_DIR"` → `03b-presence-map.md` (every brand × every channel) and `AG scorecard "AUDIT_DIR"` → `08b-channel-scorecard.md/.json` (0–10 per channel, best brand per channel, client gaps). |
| S4 | When S3b is also done: `AG matrix "AUDIT_DIR"` → `08-competitor-matrix.md/.json`. |
| S5 | Agent `growth-director` with `TASK: score` → `09-strategy-scores.json`, `AG score` → `09-strategy-prioritization.md`, and `09b-action-plan.md` (Start / Do more / Fix / Keep / Stop + master list). If 09 is missing afterwards, run `AG score "AUDIT_DIR"` yourself and fix errors with the agent. Then `AG scorecard "AUDIT_DIR"` again (now the gaps are ranked by lever fit). |
| S6 + S7 + S8 | **Launch three agents in one message, in parallel:** `creative-strategist` → `10-creative-strategy.md`; `growth-director` with `TASK: roadmap` → `11-90-day-growth-roadmap.md` (it plans production volume from 09 and 07; it does not wait for 10); `evidence-auditor` with `SCOPE: research` → `12-evidence-check.md` (checks 01–09b). When all three are done, run `AG check "AUDIT_DIR"` yourself (it keeps the auditor's manual section) and read the new 10 and 11 once for untagged competitor claims or numbers without "(estimate)"; fix those lines directly. No second auditor run. |
| S9 | `AG draft-report "AUDIT_DIR"` → `FINAL-brand-growth-audit.md` with every heading, the header line and all data tables already filled in by Python. You only replace each `<!-- WRITE: ... -->` marker with the text it asks for (see below), and fix the brand name in the title if needed. Then write `AUDIT_DIR/dashboard-plain.json` (see "Plain-language dashboard file" below). Then `AG render "AUDIT_DIR"` → `.html`, `.xlsx` and `DASHBOARD.html` (it builds `00-at-a-glance.md`, puts it at the top of the report, the first Excel tab and the dashboard, and reruns the check). If `unwritten_parts` > 0 or it reports missing sections, fix them and render again. |

## S9 Final report
`AG draft-report` has already written every heading and pasted the data tables (presence, scorecard, screenshots,
"What to change" tables, competitor list, matrix, growth engines, master list, scoring, budget, KPIs, evidence totals,
appendix). Do not retype or re-sort those tables. Replace each `<!-- WRITE: ... -->` marker using
`TEMPLATES/final_report.md` for what that section needs, reading only the stage file the marker names; summarise
and link, do not paste whole files. Carry evidence tags over unchanged. Use `09-strategy-prioritization.md` for scores
and budget tables, `08-competitor-matrix.md` for the matrix (read it with `TEMPLATES/competitor_matrix.md`),
`07-social-growth-playbooks.md` for section 7, `11-90-day-growth-roadmap.md` for the roadmap. New in v4:
`01b-where-you-stand.md` + `03b-presence-map.md` + the client column of `08b-channel-scorecard.md` for "Where your
brand stands today"; `04b-brand-and-website.md` for "Look & feel and website" (embed the desktop and mobile screenshots
from `research/<slug>/brand-*.jpg` with relative paths); `05b-search-and-seo.md` for "Search and SEO";
`07b-growth-engines.md` for "What worked for each competitor and why"; `09b-action-plan.md` + `08b` for "What's
lacking and what to do". Every recommendation:
reason, execution steps, resources, measurable success criteria.

## Plain-language dashboard file
`DASHBOARD.html` is read by the business owner, not by marketers. Write `AUDIT_DIR/dashboard-plain.json` so every item says
**what to do, why, and why not**, in words a shop owner understands. Read `00-at-a-glance.json` (run `AG summary
"AUDIT_DIR"` first if it is missing), `09b-action-plan.md`, `09-strategy-scores.computed.json`, `04`, `04b`, `05`, `05b`.
```
{"one_thing": str,
 "topics": [{"topic": <exact name from 00-at-a-glance topics>, "insight": str, "do": str, "skip": str|null}],   // all topics
 "actions": [{"n": 1-15, "title", "do", "why", "who", "when"}],      // same order as 00-at-a-glance actions
 "not_for_you": [{"what", "why_not", "instead"}],                    // every LOW lever and every "Stop" item
 "channels": {"instagram"|"meta"|"google-ads"|"search"|"linkedin":
              {"headline": str, "why": [str], "why_not": [str], "do": [str], "dont": [str]}},
 "look": {"headline": str, "changes": [{"now", "change_to", "why"}]},
 "glossary": [{"term", "meaning"}]}
```
Rules for every string:
- One sentence, at most about 30 words, active voice, starting with the action or the fact.
- Each "why" or "why_not" carries one real number from the audit, with the brand it compares against.
- No jargon or codes: no H1, GTM, CAPI, CPL, LCP, schema, NAP, lever IDs (L07), "fit 51" or stage-file names. Say "the
  main heading", "tracking", "cost per enquiry", "load time on a phone", "your Google Maps listing". Use full brand
  names, not abbreviations ("Tata Tele Business Services", not "TTBS").
- Exact specs (hex codes, page titles, ad settings) stay out; the dashboard shows them under "Exact details for your team".
- Never invent a number or a target. If the audit has none, describe the change without one.
- Stay faithful to the audit's emphasis (for example, if it says speed is not the main problem, do not lead with speed).

## Final chat reply
Show the client the one page they act on, built by Python (`AG render` runs `AG summary`, or run it yourself):
paste `AUDIT_DIR/00-at-a-glance.md` into the chat **as it is** (do not re-score or rewrite it), then add:
1. One sentence on top: the most important thing to do in the next 90 days and why.
2. The evidence verdict and the weakest assumption (from `12-evidence-check.md`), one line each.
3. Things only the client can confirm (prices, SLA, client names, partner status), one line.
4. Path to `DASHBOARD.html` first (one page, plain words: scores, what to do first, what worked for similar
   brands, where the brand shows up, 90-day plan, budget, things to confirm), then `FINAL-brand-growth-audit.html` (opens with the same "At a glance" page), `.xlsx` (first tab
   "At a glance", second tab "What to change" with every action), `.md` and the audit folder.
5. If a SendUserFile tool is available, also send `DASHBOARD.html`, `FINAL-brand-growth-audit.html`, `.xlsx` and `.md` with it, so
   the user gets the reports in the chat even where they cannot open the audit folder (cloud or desktop chat).
The page contains: the overall score /10, scores by topic /10 with the best fitting competitor and the gap, the
top 15 actions (exact wording, week), and what worked for brands like the client's (engine, proof, why, lesson).

## Rules
- Evidence tags everywhere: `(Verified: url)` `(Reported: url)` `(Inferred)` `(Not found: where we looked)`.
  "Uses X heavily" needs an observation; "grew because of X" needs a source saying so.
- Public data only. Instagram is read from public pages through connectors; never log in to other accounts.
  Facebook posts are read only through the user's own saved session (`AG setup --facebook-login`), if they made one.
- Scores are comparisons inside this set of brands, not absolute grades; say so when you show them.
- Benchmarks, budgets and KPI targets are estimates and are labelled so.
- If a Python research command exits 2 (blocked) or 3 (tool unavailable), agents use Firecrawl / WebFetch / Claude in
  Chrome for the same data; this is expected, not a failure.
- If you are interrupted, rerunning `/brand-growth-audit <same url>` resumes the open audit at its next stage.
