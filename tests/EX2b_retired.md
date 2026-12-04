# EX2b — expectations changed in `run_tests_ex2.py` (Decide sheet = the Place order sheet body + Decide footer; Mark placed commits at once)
| Old expectation | New |
|---|---|
| Decide sheet text lists `Review later ▾` and `Drop…` in the footer | footer = Mark placed · Skip · not a valid setup · `Later ▾`; `Drop…` moved into the sheet's ⋯ menu (`[data-ex2b-menu]`) |
| Decide sheet is a 480px (desktop) / full-screen (phone) `.ex2-sheet` | it is the Place order sheet (`#bdPop`): phone full width, desktop sheet width 400–760 |
| Sat: Decide text contains "Alert hit" | top reason line reads `Alert HH:MM · Long/Short` |
| Decide › Mark placed closes the sheet and opens the normal Place order confirm | Mark placed commits immediately (plan Ordered + Undo toast), no second sheet; blocked / incomplete plans still open the Place order sheet |
| overflow loop looks for `.ex2-sheet .ui-sheet` for the Decide sheet | also accepts `#bdPop .ui-sheet` |
