# Owner decisions

- The 19 December 2026 all-pages decision sets Trading-V4.9.html as the source for layout, tokens, interactions shown, and fixed UI language. Thai and English labels follow the mockup. CL2 checks the exact mockup labels in place of its prior English-only check.
- Park extra interface features under one restore flag per feature. Keep underlying functions and data. See parked.md and parked.csv.
- Preserve actual engine data and only the four approved active safety signals. Keep the strip gradient.
- Collect all page screenshots for one visual approval before running suites and committing per page. Full regression runs on pinned HEAD. Push only after 150/150 and exit 0.
- Save the approved fixture captures for every page at 1440×900 and 390×844 as visual baselines at the end of V4.9.1. Add automated visual regression with a small explicit pixel tolerance. Baseline updates require owner approval.
