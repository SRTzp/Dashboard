# MD1 — Today header: Mood card tidy (4 short rows, same facts) · goal in the title line · card close to the title · wider right column

Branch from fresh origin/main (after HF7 + MT1 are merged): `cd ~/Dashboard-rg2b && git fetch origin && git worktree add ../Dashboard-md1 -b claude/md1 origin/main`. First commit = this brief + `mood-mockup-v2.html` (~/Documents/Dashboard/mockups/). UI rules: `~/Documents/Dashboard/briefs/uiux-concept.md`. Locked brief. Keep e2e1 + cp1 green.

## Changes (mockup v2, SRTp 29 Nov)
1. **Title line** `Today · Sun 29 Nov · US opens 21:30` gets the goal on the right: `Goal ▬▬ 0% of ฿10M` (thin green progress bar ~90px + number; tap → Accounts). iPhone: `Goal ▬ 0%`. Remove the goal from the Mood card.
2. **Mood card = 4 short rows** (SRTp 29 Nov: per-strategy pills need their own row):
   - `MOOD` — each strategy with its own state: `[Pullback]` pill (BLUE, opportunity) `Compounder 75% · good time to buy`, then `[Risk-off]` pill (AMBER) `Momentum 60%` (Momentum's pill follows its own regime state: `Risk-on` green / `Risk-off` amber). Normal market: `[Normal] Compounder 100% · Momentum 100%`.
   - `MARKET` — numbers only: `SPY −7% · SET −11%` (amber when ≥ 7%) · two dots = the two regime signals (amber when red, green when green; tooltip/tap = `HYG/IEI red · 31d`, `ACWI/BIL red · 39d`). Missing data → `SPY — (no data yet)`.
   - `HOT` unchanged content: up to 3 rising sectors + `+n`, falling ones in grey on the same line.
   - `MACRO` unchanged + `Playbook ›`.
   - If the MARKET row is too long for the column, SPY/SET + dots wrap to a second line inside the same row (never "…").
   - Normal market: `[Normal] Compounder 100% · Momentum 100%` (grey pill), SPY/SET grey.
3. **Spacing**: the Mood card sits right under the title line (gap like the mockup, ~8px), not the current large gap.
4. **Wider right column** (Ideas / To do / Risk room): about +20% width at 1440 (left ≈ 760px), as long as every left-column row still fits on its line without "…"; keep the existing splitter (`td.rightW`) working and its default updated.
5. iPhone 390: MARKET wraps to 2 short lines, HOT shows 2 + `+n`, no "…".
6. Words: "Risk-off" may appear ONLY as Momentum's pill; never next to Compounder (update the HF7 wording tests accordingly).

## Tests (`tests/run_tests_md1.py`)
Mood has exactly 4 rows (MOOD · MARKET · HOT · MACRO); goal present in the title line with the right %; tap → Accounts; both sizes shown; dots colour + tooltip text; card top within 16px of the title baseline area; right column width +20% (±2%) at 1440 and left rows not clipped; 390 no "…"; e2e1 crawl still passes.

## Rules
Full `JOBS=2 bash tests/run_regression.sh` + hooks · only `md1-*.png` (today 1440 + 390) · when green, push and give the PR link. If anything fails or needs a decision, stop and ask.
