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

4. Find 10-20 relevant brands where sufficient evidence
   is available. Include direct and indirect competitors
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
4. `AG init "<URL>" --context "<CONTEXT>"` (+ `--competitors N` if the context names a number). Read the JSON:
   `audit_dir` → `AUDIT_DIR`, `next_stage`, `meta.country` → `COUNTRY`. If `resumed` is true, say so and **start at
   `next_stage`**, skipping finished stages.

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
| S2 | Agent `market-researcher` with `COMPETITOR_COUNT=<meta.competitor_count>` → `02-market-research.md`, `competitors.json`. Then `AG validate "AUDIT_DIR"`; if competitors.json has errors, send them back to the agent. |
| S2b | `AG scan-competitors "AUDIT_DIR"` = website crawl + SEO check + look & feel (screenshots, fonts, colours, mobile speed) for every brand (about 1–2 minutes per brand; blocked sites are fine, analysts fall back to Firecrawl / WebFetch). If it exits 3 (no browser), run `AG setup --browser` once and repeat; if that fails, continue (`--no-identity`) and let `brand-experience-analyst` use screenshots from Firecrawl or Claude in Chrome. |
| S3 | Read `competitors.json`. `BRANDS` = all competitor slugs + `_client`; `DEEP_DIVE` = its `deep_dive` list. Launch **in one message, in parallel** (6 agents): `competitor-analyst`, `social-media-analyst` (+ `DEEP_DIVE=`), `performance-analyst`, `influencer-analyst`, `brand-experience-analyst`, `search-analyst`, each with `BRANDS=`. |
| S3 check | `AG validate "AUDIT_DIR"`. Its `missing_by_owner` lists, per agent, the brands and files still missing (`scan-competitors` entries: rerun `AG scan-competitors "AUDIT_DIR"`). For each analyst listed there, or whose stage file (03/04/05/06/04b/05b) is missing, relaunch only that analyst with `BRANDS=<missing slugs>` and the line "Then rewrite the stage summary file covering all brands." Fix-loop at most twice; then continue and let the evidence check report gaps. |
| S3c | `AG meta-insights "AUDIT_DIR"` → `research/<slug>/meta-insights.md` for every brand (Instagram + Facebook audiences, organic cadence, Meta ads by platform, creator partnership ads). Then `AG presence "AUDIT_DIR"` → `03b-presence-map.md` (every brand × every channel) and `AG scorecard "AUDIT_DIR"` → `08b-channel-scorecard.md/.json` (0–10 per channel, best brand per channel, client gaps). |
| S3b | Agent `growth-pattern-analyst` with `DEEP_DIVE=` → `research/<slug>/growth-story.md`, `07-social-growth-playbooks.md`, and `07b-growth-engines.md/.json` (for **every** brand: its main growth engine, e.g. SEO-led, reels-led, creator-led, ads-led, marketplace-led, with evidence and why it worked). `AG validate "AUDIT_DIR"`; send errors in `07b-growth-engines.json` back to the agent. |
| S4 | `AG matrix "AUDIT_DIR"` → `08-competitor-matrix.md/.json`. |
| S5 | Agent `growth-director` with `TASK: score` → `09-strategy-scores.json`, then it runs `AG score` → `09-strategy-prioritization.md`. If the file is missing afterwards, run `AG score "AUDIT_DIR"` yourself and fix errors with the agent. Then `AG scorecard "AUDIT_DIR"` again (now the gaps are ranked by lever fit). |
| S6 | Agent `creative-strategist` → `10-creative-strategy.md`. |
| S7 | Agent `growth-director` with `TASK: roadmap` → `09b-action-plan.md` (Start / Do more / Fix / Keep / Stop) and `11-90-day-growth-roadmap.md`. |
| S8 | Agent `evidence-auditor` → `12-evidence-check.md` with a `## Manual verification` section. |
| S9 | You write `AUDIT_DIR/FINAL-brand-growth-audit.md` (below), then `AG render "AUDIT_DIR"` → `.html` + `.xlsx` (it builds `00-at-a-glance.md`, puts it at the top of the report and the first Excel tab, and reruns the check). If it reports missing sections, add them and render again. |

## S9 Final report
Follow `TEMPLATES/final_report.md` section by section (keep its headings). Build it from the stage files; summarise
and link, do not paste whole files. Carry evidence tags over unchanged. Use `09-strategy-prioritization.md` for scores
and budget tables, `08-competitor-matrix.md` for the matrix (read it with `TEMPLATES/competitor_matrix.md`),
`07-social-growth-playbooks.md` for section 7, `11-90-day-growth-roadmap.md` for the roadmap. New in v4:
`01b-where-you-stand.md` + `03b-presence-map.md` + the client column of `08b-channel-scorecard.md` for "Where your
brand stands today"; `04b-brand-and-website.md` for "Look & feel and website" (embed the desktop and mobile screenshots
from `research/<slug>/brand-*.jpg` with relative paths); `05b-search-and-seo.md` for "Search and SEO";
`07b-growth-engines.md` for "What worked for each competitor and why"; `09b-action-plan.md` + `08b` for "What's
lacking and what to do". Every recommendation:
reason, execution steps, resources, measurable success criteria.

## Final chat reply
Show the client the one page they act on, built by Python (`AG render` runs `AG summary`, or run it yourself):
paste `AUDIT_DIR/00-at-a-glance.md` into the chat **as it is** (do not re-score or rewrite it), then add:
1. One sentence on top: the most important thing to do in the next 90 days and why.
2. The evidence verdict and the weakest assumption (from `12-evidence-check.md`), one line each.
3. Things only the client can confirm (prices, SLA, client names, partner status), one line.
4. Paths to `FINAL-brand-growth-audit.html` (opens with the same "At a glance" page), `.xlsx` (first tab
   "At a glance", second tab "What to change" with every action), `.md` and the audit folder.
5. If a SendUserFile tool is available, also send `FINAL-brand-growth-audit.html`, `.xlsx` and `.md` with it, so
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
