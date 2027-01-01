#!/bin/bash
# TS1 — one regression run. Exit code 0 only if EVERYTHING passes. One summary line per suite.
#   bash tests/run_regression.sh            full run (node + every browser suite, 4 in parallel)
#   bash tests/run_regression.sh --quick    node + the core browser suites (Today · Plan board · plan forms ×3 strategies · Cancel · Journal · Port risk · Settings · snapshot)
#   bash tests/run_regression.sh --preflight /path/to/summary.tsv   rerun only previously failed browser suites
#   JOBS=2 bash tests/run_regression.sh     fewer parallel browsers
# Logs: $REG_OUT (default: a temp folder, path printed at the end). Suites that need Playwright/Chromium: pip install playwright && python3 -m playwright install chromium
PREFLIGHT=0
case "${1:-}" in
  --preflight)
    [ "$#" = 2 ] && [ -s "$2" ] || { echo "Provide a previous summary.tsv" >&2; exit 2; }
    PREFLIGHT=1
    # Read before changing directories. Only names in the existing suite list can run.
    PRIOR=$(awk -F '\t' 'NF!=3 || $2 !~ /^[0-9]+$/ || $3 !~ /^[0-9]+$/ || seen[$1]++ {exit 2} $2!=0 {print $1}' "$2") || { echo "Invalid summary" >&2; exit 2; }
    [ -n "$PRIOR" ] || { echo "No failing suites to recheck" >&2; exit 2; }
    unset REG_OUT
    ;;
  --quick|"") ;;
  *) echo "Unknown option: $1" >&2; exit 2 ;;
esac
cd "$(dirname "$0")" || exit 1
ROOT="$(cd .. && pwd)"
QUICK=0; [ "$1" = "--quick" ] && QUICK=1
# Direct suite invocations may be filtered. Regression must always use their full defaults.
unset E2E1_ONLY HW2_ONLY HF3_PARTS HF5_PARTS LR3_PARTS PV1_PARTS UX3_PARTS
unset FS3_SIZES WL1W TW1W IPH1_NOAUDIT ENGINES INDEX_HTML_V3ON
JOBS="${JOBS:-4}"
OUT="${REG_OUT:-$(mktemp -d "${TMPDIR:-/tmp}/regression.XXXXXX")}"; [ -n "$OUT" ] || exit 1
mkdir -p "$OUT/logs" || exit 1
OUT="$(cd "$OUT" && pwd)" || exit 1
: > "$OUT/summary.tsv" || exit 1
START=$(date +%s)

# ---- fast checks (sequential): name | command
FAST=(
  "check_syntax|python3 tests/check_syntax.py"
  "sync_re1|python3 tools/sync_re1.py --check"
  "sync_ps1|python3 tools/sync_ps1.py --check"
  "sync_core_size|python3 tools/sync_core_size.py --check"
  "sync_pv1|python3 tools/sync_pv1.py --check"
  "rrg_verify (app rrgCompute == pandas)|python3 tests/rrg_verify_test.py"
  "rrg_close_cut (ET 16:15 fake clock)|node tests/rrg_close_cut_test.js"
  "rrg_hold (RRG hold rule)|python3 tests/rrg_hold_test.py"
  "rrg_data_check selftest (offline)|python3 scripts/rrg_data_check.py --selftest"
  "node risk_engine|node tests/risk_engine_test.js"
  "node re1_adapter|node tests/re1_adapter_test.js"
  "node re1c_live|node tests/re1c_live_test.js"
  "node mp2|node tests/mp2_test.cjs"
  "node book_sync|node tests/book_sync.js"
  "node execution|node tests/execution_test.cjs"
  "node mp2_qa3|node --test tests/mp2-qa3-regression.cjs"
  "node cp1_engine (market state + Compounder size rule)|node tests/cp1_engine_test.js"
  "node core_size|node tests/core_size_test.js"
  "node pc2_engine (PC2 selftest)|node tests/pc2_engine_test.js"
  "node ps1_size|node tests/ps1_size_test.js"
  "node ps1b_size|node tests/ps1b_size_test.js"
  "node pv1_posview|node tests/pv1_posview_test.js"
  "rs2 selftest (offline)|python3 tests/rs2_selftest.py"
  "rr4 selftest (offline · RRG bars doc + US calendar)|python3 tests/rr4_selftest.py"
  "node rr4_job (job bars == Twelve Data rows · JS calendar)|node tests/rr4_job_test.js"
  "hooks superset (LR1 A0)|python3 tests/hooks_test.py"
  "node aw1 (wrapper → run_tests_aw1.py)|node tests/aw1_test.js"
  "node tva1_relay (Apps Script relay, mocked UrlFetch)|node tests/tva1_relay_test.js"
)
# ---- browser suites (python): the core set, then the rest
CORE="run_tests_pv1 run_tests_re1d run_tests_re1c run_tests_re1c2 run_tests_re1b run_tests_ts1 run_tests_ts1b run_tests_phase364 run_tests_phase374 run_tests_phase375 run_tests_phase372 run_tests_phase370"
REST="run_tests run_tests_phase1 run_tests_phase2 run_tests_phase10 run_tests_phase19 run_tests_phase20 run_tests_phase35 run_tests_phase49 run_tests_phase50 run_tests_phase57 run_tests_phase363 run_tests_phase_sw2 run_tests_phase122 run_tests_phase365 run_tests_phase366 run_tests_phase367 run_tests_phase373 run_tests_phase_cg1 run_tests_phase_ht1 run_tests_sh1 run_tests_sh2 run_tests_lr1 run_tests_lr2 run_tests_lr3 run_tests_lrf run_tests_lrf2 run_tests_ef1b run_tests_lr4 run_tests_lr5a run_tests_lr5b run_tests_wl2 run_tests_lr5c run_tests_clean1 run_tests_en1 run_tests_sd1 run_tests_au2 run_tests_rs2a run_tests_rs2a2 run_tests_lt2 run_tests_hw1 run_tests_rs2a3 run_tests_td5 run_tests_rs2b run_tests_hw1c run_tests_hw1b run_tests_hw1d run_tests_rk1 run_tests_fs2 run_tests_nt1 run_tests_pc2 run_tests_nt1b run_tests_nt1c run_tests_nt1d run_tests_nt2 run_tests_rs2d run_tests_nt2c run_tests_hf1 run_tests_ph1 run_tests_ux3 run_tests_mv1 run_tests_hf3 run_tests_hf4 run_tests_hf5 run_tests_hf5_risk run_tests_hf6 run_tests_e2e1 run_tests_cl2 run_tests_rx1 run_tests_cp1 run_tests_mt1 run_tests_md1 run_tests_wc1 run_tests_ic1 run_tests_fs3 run_tests_hf8 run_tests_wc2 run_tests_hf9 run_tests_rk2 run_tests_wc3 run_tests_hf10 run_tests_vs1 run_tests_td6a run_tests_td6b run_tests_td6c run_tests_td6d run_tests_ex2 run_tests_ng1 run_tests_tva1 run_tests_ex2b run_tests_phaseIPH1 run_tests_sx1 run_tests_jd1 run_tests_xs1 run_tests_phaseIN1 run_tests_phaseIN2 run_tests_phaseWK2 run_tests_phaseTG1 run_tests_rm1 run_tests_hw2 run_tests_up1 run_tests_light run_tests_olddata run_tests_phaseVS2a run_tests_phaseWK2b run_tests_phaseMP1 run_tests_phaseMP3 run_tests_phaseMP1b run_tests_phaseSX2 run_tests_mp2_r2 run_tests_qa3f1 run_tests_phaseMP2R3"
if [ $QUICK = 1 ]; then BROWSER="$CORE"; else BROWSER="$CORE $REST"; fi

LABEL=regression
if [ "$PREFLIGHT" = 1 ]; then
  SELECTED=""
  while IFS= read -r suite; do
    case " $BROWSER " in
      *" $suite "*) [[ "$suite" =~ ^[a-zA-Z0-9_]+$ ]] && [ -f "$ROOT/tests/$suite.py" ] || exit 2 ;;
      *) echo "Cannot preflight non-browser or unknown suite: $suite" >&2; exit 2 ;;
    esac
    SELECTED="${SELECTED:+$SELECTED }$suite"
  done <<< "$PRIOR"
  BROWSER="$SELECTED"
  FAST=()
  LABEL=preflight
  echo "Preflight only · logs: $OUT/logs"
  python3 - <<'PYTHON' || exit 2
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    for engine in (p.chromium, p.webkit):
        try:
            browser = engine.launch()
            try:
                page = browser.new_page()
                page.set_content("<h1>Ready</h1>")
                if page.locator("h1").text_content() != "Ready":
                    raise RuntimeError("Page check failed")
            finally:
                browser.close()
        except Exception as exc:
            raise SystemExit(f"{engine.name} unavailable. No suites started. {str(exc).splitlines()[0]}")
PYTHON
fi

line() { # name rc seconds log
  local st=PASS; [ "$2" != 0 ] && st=FAIL
  local extra; extra=$(grep -E '^(SUMMARY|PASS [0-9]+/|FAIL [0-9]+/|TS1 settings|=+ .*(pass|fail))' "$4" 2>/dev/null | tail -1 | cut -c1-90)
  [ -z "$extra" ] && extra="$(grep -c '^PASS' "$4" 2>/dev/null) checks pass · $(grep -c '^FAIL' "$4" 2>/dev/null) fail"
  printf '%-4s %-48s %4ss  %s\n' "$st" "$1" "$3" "$extra"
  printf '%s\t%s\t%s\n' "$1" "$2" "$3" >> "$OUT/summary.tsv"
}
for item in "${FAST[@]}"; do
  name="${item%%|*}"; cmd="${item#*|}"; s=$(date +%s)
  ( cd "$ROOT" && eval "$cmd" ) > "$OUT/logs/$(echo "$name" | tr ' /()→' '_____').log" 2>&1; rc=$?
  line "$name" $rc $(( $(date +%s)-s )) "$OUT/logs/$(echo "$name" | tr ' /()→' '_____').log"
done

run_one() { # suite
  local n="$1" s limit=900; s=$(date +%s)
  # Both viewport crawls plus all journeys can exceed 15 minutes under parallel load.
  if [ "$n" = run_tests_e2e1 ]; then limit=1800; fi
  ( cd "$ROOT/tests" && perl -e 'alarm shift; exec @ARGV' "$limit" python3 -u "$n.py" ) > "$OUT/logs/$n.log" 2>&1; rc=$?
  nf=$(grep -c '^FAIL' "$OUT/logs/$n.log"); [ "$rc" = 0 ] && [ "$nf" != 0 ] && rc=1
  echo "$n $rc $(( $(date +%s)-s ))" > "$OUT/logs/$n.res"
}
export -f run_one; export OUT ROOT
# A reused output directory must never supply a previous worker's result.
for n in $BROWSER; do : > "$OUT/logs/$n.res" || exit 1; done
workers_rc=0
echo "$BROWSER" | tr ' ' '\n' | xargs -P "$JOBS" -I{} bash -c 'run_one {}' || workers_rc=$?
for n in $BROWSER; do
  if ! read -r a rc t < "$OUT/logs/$n.res" || [ "$a" != "$n" ] ||
     ! [[ "$rc" =~ ^[0-9]+$ && "$t" =~ ^[0-9]+$ ]]; then
    echo "Missing or invalid result for $n" >&2
    rc=1; t=0
  fi
  line "$n" "$rc" "$t" "$OUT/logs/$n.log"
done

FAILS=$(awk -F'\t' '$2!=0' "$OUT/summary.tsv" | wc -l | tr -d ' '); TOTAL=$(wc -l < "$OUT/summary.tsv" | tr -d ' ')
set -- $BROWSER
if [ "$workers_rc" != 0 ] || [ "$TOTAL" -ne "$(( ${#FAST[@]} + $# ))" ]; then
  echo "Incomplete regression: worker exit $workers_rc, $TOTAL recorded results · logs: $OUT/logs" >&2
  exit 1
fi
echo "----"
echo "$LABEL: $((TOTAL-FAILS))/$TOTAL ok · $FAILS failing · $(( $(date +%s)-START ))s · logs: $OUT/logs"
[ "$FAILS" = 0 ] && exit 0 || exit 1
