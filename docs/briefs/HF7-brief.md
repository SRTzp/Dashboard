# HF7 — CP1 fix: both regime signals red must also be a pullback (Compounder 75%) · Mood wording

Branch from fresh origin/main: `cd ~/Dashboard-rg2b && git fetch origin && git worktree add ../Dashboard-hf7 -b claude/hf7 origin/main`. First commit = this brief. Small. Keep e2e1 + cp1 green.

## Live (SRTp 26 Nov)
Mood shows `Risk-off · new entries at 60% size` and MARKET `SPY — from high · SET — · HYG/IEI red · ACWI/BIL red · normal`; no COMPOUNDER FIRST group. My CP1 brief said pullback = SPY/SET ≥ 7% **or exactly one** red signal — wrong: with **both** red it falls to "normal".

## Fix
1. `pullback` = SPY or SET ≥ 7% below 52-wk high **OR one or both** regime signals red. Both red = pullback too (Compounder size 75% per `COMP_REGIME_FACTOR.bothRed`), wording `Compounder size 75% · buy in steps`.
2. Mood line in a pullback shows both sizes, opportunity first: `Pullback · good time for Compounder · Compounder 75% · Momentum 60%` (no "Risk-off" pill while in pullback; the pill reads `Pullback`). Normal market unchanged.
3. MARKET line: when SPY/SET data is missing show `SPY — (no data yet)` once, not `— from high`; keep the regime part.
4. COMPOUNDER FIRST + To do nudge then appear on regime alone (even without SPY/SET data).
Tests: both red → pullback, 75%, group shown; one red → 100%; none red + SPY −6.9% → normal; missing market doc → regime still decides. Wording check (no "Risk-off" in Mood while pullback).

## Rules
Full `JOBS=2 bash tests/run_regression.sh` + hooks. When green, push and give the PR link. If anything fails or needs a decision, stop and ask.
