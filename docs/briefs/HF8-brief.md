# HF8 · Sat plan comes back as "Ordered · Filled" after reload (trade already closed in Journal)

Bug from SRTp, 30 Nov 2026. git fetch, branch `claude/hf8` from fresh origin/main. No UI change.

## What SRTp sees
- BTC Sat Short (Main account): Place order → Filled → closed (stop) → Journal row 29 Nov BTCUSD −1.2R −$138, planned #0.31 @ 59,350 (so the fill WAS linked to the plan).
- After a page reload, Plan › Ordered shows the same plan again: "BTC SAT Short · #0.31 · limit 59,350 → target 58,610 · stop 59,720 · placed today · Waiting at the broker · [Filled]". Today's check list can show the same "Ordered" row (`check.push … chip:'Ordered'`, ~line 30531).
- Danger: pressing Filled now goes through `pb2Filled` → slot has no `trade_id` → `satV3SaveSlot` makes a **second** trade (duplicate Journal entry).

## Where it comes from (code read, not yet proven on real data)
Board row for Sat (`~28797`): `rs = satV3PlanRowState(i)`; `ord = rs !== 'open' && i.ln4.placedAt`. `satV3PlanRowState` returns `'draft'` when `satV3EffectiveTrades(i)` finds no linked trade, so a plan with `ln4.placedAt` and no visible trade link = "Ordered" again. Sat `ln4.placedAt`/`snap` is cleared only on Cancel (`~30771`, `~30777`), never on fill/close.
Check which of these happens with SRTp's real data (read-only; do not write to his Firebase) and the fixture:
1. **Load race:** board/Today render before the account books are loaded → no trade found → `'draft'` → Ordered; nothing re-renders when books arrive.
2. **Link not saved:** `pb2Filled` sets `i.accts[acc].trade_id` on the local object only; check `satV3SaveSlot`/`cl2FillOpen` persist it (and it survives fsSafe).
3. **HF6 dangling-slot drop:** `hf6BookHasTrade` false during the load race → `trade_id` removed locally → later write saves the removal.
4. **Account filter:** the trade's account is not in `sat7dAccts()` (`ports` lacks `'satB'`) → `satV3EffectiveTrades` ignores it.

## Fix (all of these)
- Fix the real cause(s) found above; report which one it was.
- When a Sat fill is recorded (CL2 fill sheet confirm) clear `ln4.placedAt` and `ln4.snap` on the idea (same as core at `~29492`).
- Guard: a Sat plan whose linked trade (any account in `acctList`, not only satB ports) is `open`/`closed`/`cancelled` is never shown as Ordered (board, Today check list, Today Act); if books are not loaded yet, show nothing for that plan until they are, then re-render.
- `pb2Filled`: if a trade in any book already carries this idea's id/orderSnap match (same asset, side, entry, date ≥ placedAt), re-link it instead of creating a new trade; never create a duplicate.
- One-time repair on load: plans with `ln4.placedAt` whose matching trade exists and is closed → set the link + clear `placedAt` (log it in console, idempotent). SRTp's BTC 29 Nov plan must disappear from Ordered.

## Tests — new suite `phaseHF8`
- Fixture: Sat Short plan → Place order → Filled → close at stop in Journal → reload page with books delivered 1–2 s AFTER the ideas → Plan › Ordered empty, Today has no Ordered/Filled row, at 1440 and 390.
- Same with the trade on an account without `satB` in `ports`.
- Press Filled twice / Filled on a plan whose trade exists → still exactly 1 trade in the book.
- Repair: stale fixture (placedAt set, closed trade, no link) → repaired once, second load changes nothing.
- E2E1 journeys still green. Screenshots `tests/screenshots/hf8-{plan-1440,plan-390,today-390}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me.
