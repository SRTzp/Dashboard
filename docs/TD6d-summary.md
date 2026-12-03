# TD6d · Today: section order + iPhone layout + order tickets
Branch `claude/td6d` · brief `docs/briefs/TD6d-brief.md` · mockup `docs/mockups/td6d-mockup.html` · tests `tests/run_tests_td6d.py` (phaseTD6d) · screenshots `docs/screenshots/td6d-{today-390,today-390-open,today-1440}.png`.

- Section order in every card: Planned → Holding → Ordered → Ideas (Do now unchanged). Labels = coloured dot (amber/green/blue/grey) + name + count, one hairline above, no row borders.
- Planned / Ordered rows = order ticket `#0.31 @ 59,350 · SL 59,720 · TP 58,610 (2R) · −฿3.9k` (Sat TP + grey R; Mom `3R 176`; Comp `5R 97.5`; risk last in red; Ordered adds `· waiting n d`). Same line under the Place order sheet header.
- Ideas rows: title in sub-grey on line 1 (moves to line 2 when it does not fit); line 2 = key number · status.
- iPhone (<600px): 3-line header, Do now rows on one line, Market folded, port cards folded by default (whole head toggles, remembered per card in localStorage).

## Deviations / decisions
- "Weekly limit · Fix ›" chip is a bare ⚠ on the phone; "n not taken" shows only n. 
- Idea title for Watch ideas = the linked idea's name (`tv1IdeaFor`); none shown when no idea is linked.
- Badge: `n plan` when every due row is Planned, else `n due`.
- TD6c tests updated for the new order and ticket text.
