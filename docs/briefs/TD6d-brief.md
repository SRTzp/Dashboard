# TD6d · Today: section order + iPhone Today layout (LOCKED)

SRTp 3 Dec 2026. Mockup: `~/Documents/Dashboard/mockups/td6d-mockup.html` (+ `td6d-orig-390.jpg`), copy into `docs/mockups/`. Branch `claude/td6d` from fresh origin/main. All TD6/TD6c rules stay unless changed here.

## 1 · Section order in every port card (desktop + phone): **Planned → Holding → Ordered → Ideas**
SRTp: a plan is already thought through and must be executed first; holdings must be managed; an order is already at the market (only needs `Filled? ›`); ideas are future plans. **Do now is unchanged** (protect-money actions such as `Near stop` / `Exit 50%` still rank first there).

**Section look (calm but distinct, desktop + phone):** each section starts with a label row = small coloured dot + name + count, 14px space above, one hairline above the label (not between rows of the same section):
`● PLANNED · 1` amber dot (to do) · `● HOLDING · 2` green dot (in the market) · `● ORDERED · 1` blue dot (waiting) · `● IDEAS · 3` grey dot. Rows inside a section: no extra borders; label text stays small grey caps — only the dot carries the colour. No tinted backgrounds.

**Row content (SRTp 3 Dec):**
- **Ideas rows:** line 1 = ticker + the idea's short title in sub-grey, same weight as detail text (`NVDA  Key Zone`); if it does not fit, the title starts line 2. Line 2 = key number (port rule) · status (`homework 0/3`, `3 d late`). Title max ~24 chars on line 1, never "…" (moves down instead).
- **Planned + Ordered rows = an order ticket**, so SRTp can place the order straight from the row: line 2 `#0.31 @ 59,350 · SL 59,720 · TP 58,610 (2R) · −฿3.9k` (R in grey, computed from entry/SL; empty Sat TP already prefilled 2R by MT1) — no word "entry"; labels `SL` / `TP` small grey caps, numbers normal ink; Momentum uses `3R 176` (MT1: no TP), Compounder `5R 97.5`; risk last, red. No emoji. Order: size @ entry → SL → target → risk. On phone (< 600px) — and on desktop only if the card is too narrow — always break after SL: line A `size @ entry · SL x`, line B `TP/3R/5R x · risk` (measured: Sat ticket 353px > phone ~340px). Max 2 lines, never cut. Ordered rows add `· waiting 2 d` after the ticket.
- Same ticket text in the Place order sheet header (no new numbers — all from the saved plan).

## 2 · iPhone (< 600px) Today only — mockup right side
- Header = 3 short lines: (a) logo · M/F · + Plan · ⋯ (b) `Today` + `Thu 3 · US 21:30` + Daily/Weekend segmented (short label `Wknd 1/8`) (c) one status line `Risk M 0.15% · F 0% / 3% · placed 2/3 · Goal 0%` — nowrap, no goal bar on phone.
- Do now rows: time chip · port bar · ticker · short detail (`#14,000 @ 78.75`, `check today`, `idea 8 d late`) · action; detail never cut (shorter detail text on phone, no "…"); only row 1 dark button (`Place`), others text links.
- Market: folded to one line `▸ Market · SPY −5% · SET −8% · Credit/Equity red`; tap = expand (macro, general ideas, Playbook ›).
- Port cards **folded by default** on phone: name · stance pill · amber count badge when something is due (`1 plan`, `2 due`) · ▾; line 2 = the short data line (`40wk · SCC +1% · GOOGL −13%`, `strongest RS · Comm · …`, `Focus BTC · XAU · TP 2–3R · no big move`). **Whole card head is the toggle** (name, pill, badge, summary line and ▾ — any tap opens/closes; min height 56px; ▾ shown as a 44×44 target on the right; `aria-expanded`). Buttons inside the head (e.g. ✎) stop the tap from toggling. Open = line 1 sentence, note, sections. Open/closed remembered per card (localStorage, try/catch).
- Desktop unchanged except the section order.

## Tests (`phaseTD6d`)
- Ideas rows show the title; Planned/Ordered rows show size · entry · SL · target · risk in that order for Sat, Mom, Comp fixtures (values = saved plan)
- Section label rows have the right dot colour + count; one hairline per section, none between rows
- Section order Planned → Holding → Ordered → Ideas in all cards (desktop + phone); Do now order unchanged.
- 390 + 375: header ≤ 3 lines, no element past the edge, no "…" / clipped text (`scrollWidth ≤ clientWidth`), cards folded by default, badge shown when due, tapping anywhere on the head (incl. the summary line) opens/closes, head ≥ 56px, ✎ does not toggle, tap ≥ 44px.
- Screenshots `docs/screenshots/td6d-{today-390,today-390-open,today-1440}.png` side by side with the mockup in the report.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
