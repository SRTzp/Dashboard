# V4.9.1 handoff

- Branch `v491` in `/tmp/dashboard-v491`. Current commit `632bc78`. The visual work is uncommitted.
- Pages with implementation and captured comparisons: Today Daily and Weekend, Plan, Flow, Watch, Journal, Port. Approved and committed pages: none.
- Latest 1440×900 and 390×844 review images and report are in `/tmp/v491-v49-visual-review`.
- The exact visual gate is open. The review identifies residual card, row and responsive layout differences, especially Flow and Watch on mobile.
- Forty-eight features are recorded in `parked.md` and `parked.csv`. Restore flags are local to the browser.
- CL2 now allows the approved Thai/English copy and checks exact labels on the existing journeys. Suites are pending.
- Open questions: none. No new owner decisions are needed to continue closing visual gaps.
- Next: finish the visible layout gaps from the review, recapture, and obtain one approval. Run only page suites, fix failures without dropping checks, and commit each page after green.
- After owner approval, store both viewport screenshots for each page as fixture-based baselines. Add a visual regression suite with a small explicit tolerance. Baseline updates require owner approval.
- At the final gate, provide one pinned `caffeinate` command for the full 150-suite regression. Wait for 150/150 and exit 0 before pushing the feature branch. No push to main or merge.
