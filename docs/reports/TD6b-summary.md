# TD6b — Today layout + Do now ordering

Branch `claude/td6b`, stacked on `claude/td6` (TD6a: data). Brief: `docs/briefs/TD6-brief.md`, mockup: `docs/mockups/td6-mockup.html`.

## What changed (Daily view only; Weekend view is TD6a)
- **Do now** (top bar): up to 3 items across the ports, ordered by level (1 now · 2 before the US open · 3 today · 4 prep · 5 nothing). The first item's action is the one dark button on the page.
- **Market** (one line, ▸ expands to the old status card — mood, market numbers, hot sectors, macro, stale-data ⚠): SPY / SET · Credit / Equity regimes · macro · general ideas with dates · Playbook ›. `⚠ <event> <day> <time>` when a key event is within 24 h.
- **Act head** (kept): state (Normal / Half size / Locked), open risk per account / cap, futures leverage, execution-review chip.
- **Three port cards** — Compounder · Momentum · Satellite — side by side on desktop, stacked on phone. Head from the Weekend plan (stance, note, assets, big move; defaults when no plan: Compounder "Buy first" / Momentum "Selective" with ✎ to edit). Rows grouped Ideas · Planned · Ordered · Holding, at most 3 per group then `+N ›`. A card with an action is open on the phone; one without folds to head + 1 line.
- Every row keeps its **full old Act row** (numbers, why, marks, all buttons) — nothing the old Act could do was removed.
- **Below the cards** (kept): Ideas-due card, To do, Risk room (own card), Details ▸.

## Removed / moved
- The old three Act columns (Enter · Check orders · Manage) and the right side column → replaced by the port cards; rows are the same rows.
- Mood card → Market line (full card under ▸).
- Retired / adapted old checks: see `tests/TD6_retired.md` (TD6b section). 14 suites check the pre-TD6 Daily layout through the dev hook `dash.td6bLegacy` (same pattern as TD3's `dash.td3OtherDev`); no check was deleted.

## Not applied / open
- Do now level rules are heuristic (derived from the Act row signals: warn / passed-entry / ready / ≤3 % to entry; prep from missing homework). Please review the ordering on real data.
- The legacy renderer is still in `index.html` behind the dev hook; remove it with the 14 suites' opt-in once those suites are rewritten for the cards.
- 10-wk average line stays hidden until the prices job has produced `ma50` (TD6a).

## Tests
- New: `tests/run_tests_td6b.py` — 79 checks (order, cards, stances, Do now levels, phone fold, Market, numbers, tap targets, no page errors).
- E2E1 journeys updated by selector only: 241/241.

## Screenshots
`docs/screenshots/td6-{today-1440,today-390,today-375,weekend-1440,weekend-390,noplan-1440}.png`
