# How to read and present the competitor matrix

The matrix itself is generated: `$AG matrix "$AUDIT_DIR"` → `08-competitor-matrix.md` / `.json`, from the analysts'
`research/<slug>/levers-<dimension>.json` files. Never edit the generated file by hand; fix the lever files and rerun.

## Symbols
● heavy (a core, visible, repeated part of their marketing) · ◐ some (present but not central) · ○ none (looked, not
found) · ? unknown (not researched / file missing).

## Reading it (write these bullets in section 5 of the final report)
1. **Table stakes**: levers that ≥ 70% of comparables use (● or ◐). Missing one is a gap to close, not a differentiator.
2. **Growth separators**: levers the fastest-growing brands (strongest growth signal in competitors.json / 07) use
   heavily but the rest don't. These are the candidates for HIGH.
3. **White space**: levers nobody uses. Interesting only with a clear reason it fits the client; scoring caps them at
   "Medium (Test)".
4. **Client gap**: compare the "Client today" row with rows 1–2.

## Summary table format (for the final report)
| Lever | Comparables using (heavy+some / researched) | Fastest growers using it | Client today | Read |
|---|---|---|---|---|
| L08 Meta ads | 11/12 | 4/4 | ◐ | Table stakes; client under-invests |
