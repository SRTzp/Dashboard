# NG1 · Nudge pop-up on open (overlay only) (LOCKED)

SRTp 3 Dec 2026. Mockup `~/Documents/Dashboard/mockups/ng1-mockup.html` (copy into `docs/mockups/`). Run AFTER EX2 (uses its Decide sheet). Branch `claude/ng1` from fresh origin/main. **Today layout unchanged** — this is an overlay only.

## When it shows
- Only if ≥ 1 item is due, from the same list/order as Do now (level 1 protect money: near stop / TP hit / move stop; then plans needing a decision (EX2 triggers); then orders waiting ≥ 1 trading day). Nothing due → never shows.
- On the **first app open of a session** or when a **new due item** appears that was not shown before; at least **2 h** between pop-ups (store `nudge.lastAt` + shown item ids in localStorage, try/catch). Never while a sheet is open; not on Weekend view.

## What it shows
- Centered card (desktop 440px, phone 350px, dimmed backdrop): title `n things need you`, small hint `tap an item to act · tap anywhere or press any key to close`, **max 3 rows**: port-colour bar · ticker · short reason (`near stop 110 · 0.3R`, `not placed 2 d`, `order waiting 2 d`) · amber action link (`Manage ›` / `Decide ›` / `Filled? ›` / `Exit 50% ›` …). More than 3 → last row `+n more in Do now`.
- Thin bar at the bottom counts down **5 s**; then it closes by itself (fade 150 ms; no motion if prefers-reduced-motion).

## Closing
- Tap an action link → close + open that exact sheet (same handlers as the card rows).
- Tap anywhere else (card or backdrop) / any key / Esc on Mac → close only.
- Rows ≥ 44px tall; focus goes to the card for screen readers (`role="dialog"`, `aria-live="polite"`).

## Tests — `phaseNG1`
- Shows only when due; not again within 2 h; shows again for a new item; never when nothing due / sheet open / Weekend.
- Auto-close at 5 s; any key / Esc / tap backdrop / tap card closes without navigation; tap action opens the right sheet (Manage, Decide, Filled).
- Max 3 rows + `+n`; 390/375/1440 no overflow, no "…". Today screenshots unchanged (overlay closed).
- Screenshots `docs/screenshots/ng1-{1440,390}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
