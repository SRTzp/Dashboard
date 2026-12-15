"""RE-C1 shared fixtures: two accounts (main / fam), confirmed snapshots, costs. Clock of the harness = 2026-10-02 (Friday)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ln3fix_common as C
import lib_phase38 as P38
import lib_phase39 as P39
js = C.js
def tr(**o):
    t = {"port": "core", "bias": "Long", "mult": 1, "cur": "THB", "status": "open", "date": "2026-09-29", "qty": 100, "entry": 100, "sl": 95, "tp": None}
    t.update(o); return t


def doc():
    d = P38.doc38(clean=True)
    for b in d["books"].values(): b["settings"].pop("satWeekPick", None)
    m = d["books"]["main"]; f = d["books"]["fam"]
    m["trades"] = [
        tr(id="m1", sym="AAPL", cur="USD", qty=6, entry=200, sl=195, posGroup="m1", sl0=190),
        tr(id="m1x", sym="AAPL", cur="USD", qty=4, entry=200, sl=190, status="closed", exitPrice=210, exitDate="2026-10-01", closedAt="2026-10-01T04:00:00.000Z", posGroup="m1", sl0=190),
        tr(id="m2", sym="PTT.BK", qty=1000, entry=36, sl=35, status="closed", exitPrice=35, exitDate="2026-09-30"),
        tr(id="b1", sym="ZZZ.BK", qty=3, entry=10, sl=9, status="closed", exitPrice=10.1, exitDate="2026-09-22", closedAt="2026-09-22T03:00:00.000Z"),
        tr(id="l1", sym="MSFT", cur="USD", qty=5, entry=400, sl=380, posGroup="l1", sl0=380),
        tr(id="l1a", sym="MSFT", cur="USD", qty=5, entry=390, sl=380, posGroup="l1", acc=True, accOf="l1", sl0=380),
        tr(id="l1b", sym="MSFT", cur="USD", qty=5, entry=380, sl=380, posGroup="l1", sl0=380),
    ]
    f["trades"] = [tr(id="f2", sym="PTT.BK", qty=200, entry=36, sl=35)]
    return d


def cards():
    return {
        "cA": {"acct": "main", "ticker": "AAPL", "market": "US", "strategy": "W", "status": "open", "trade_id": "m1", "stopHistory": [{"date": "2026-09-30", "from": 190, "to": 195}], "lots": [{"n": 1, "px": 200, "qty": 10}], "plan": {"entry": 200, "stop": 190}},
        "cL": {"acct": "main", "ticker": "MSFT", "market": "US", "strategy": "L", "status": "open", "trade_id": "l1", "acc_trade_id": "l1a", "stopHistory": [], "lots": [{"n": 1, "px": 400, "qty": 5}, {"n": 2, "px": 390, "qty": 5, "layer": "acc"}, {"n": 3, "px": 380, "qty": 5}]},
        "cP": {"acct": "main", "ticker": "NVDA", "market": "US", "strategy": "W", "status": "plan", "plan": {"entry": 120, "stop": 110, "ps1": {"rows": [{"px": 120, "qty": 50}]}}, "ln4": {"placedLv": {"0": "2026-10-01T02:00:00.000Z"}}},
    }



def doc_c(snap=True, costs=True, equity=5000000, fam_equity=10000000, mp_loose=True, mp_week=None):
    d = doc()
    for k, a in d["books"].items():
        st = a["settings"]
        if snap: st["equitySnapshots"] = [{"id": "s1", "bkkDate": "2026-09-28", "equity": equity if k == "main" else fam_equity, "confirmed": True, "kind": "weekly", "fx": 33}]
        else: st["equitySnapshots"] = []   # IN1 — explicit "no snapshot" (the launcher adds a fixture snapshot only when the key is missing)
        if costs: st["costSettings"] = {"winner": {"perUnit": 0.005, "min": 1}, "ladder": {"perUnit": 0.005, "min": 1}, "sat": {"perUnit": 7, "swapDay": 3}}
        st["fx"] = 33
    # MP1 — these RE-C fixtures hold 4 open ideas + same-day losses (the old engine's world). The NEW shared Momentum limits (3 open · 0.6% a day · 2 entries a day) would
    # block them before the thing each suite tests is reached → give the fixture generous Momentum limits (phaseMP1 tests the real defaults with its own fixtures).
    if mp_loose: d["books"]["main"]["settings"].setdefault("shared", {})["mp1"] = {"version": 2, "byAcct": {"main": {"risk": 0.4, "levRisk": 0.4, "weekPct": 5}, "fam": {"risk": 0.3, "levRisk": 0.3, "weekPct": 5}}, "maxOpen": 10, "maxLev": 10, "perDay": 10, "perWeek": 30}
    # BL1 — MP2 gates new entries only by the shared Momentum ledger (the legacy 'ammunition 4' rule no longer applies while Momentum limits are active). A fixture that tests 'the weekly limit is reached'
    # sets it here: perWeek = mp_week, so the 4 ideas these fixtures hold fill it exactly ('Entries this week 4/4').
    if mp_loose and mp_week: d["books"]["main"]["settings"]["shared"]["mp1"].update(perWeek=mp_week, perDay=min(10, mp_week))   # perDay must not exceed perWeek, else Settings validation falls back to defaults
    return d
