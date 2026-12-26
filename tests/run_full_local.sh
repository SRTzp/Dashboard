#!/bin/bash
# Run the existing full runner and the additional Node suites, with one result folder.
set -u
cd "$(dirname "$0")/.." || exit 2
expected=${1:-HEAD}
revision=$(git rev-parse --verify "$expected^{commit}") || exit 2
verify_revision(){
  [ "$(git rev-parse HEAD)" = "$revision" ] &&
    git diff --quiet HEAD -- index.html '*.js' '*.cjs' '*.py' '*.sh'
}
verify_revision || { echo "Checkpoint mismatch or local code changes. Check git status."; exit 2; }
python3 - <<'PY' || exit 2
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    for engine in (pw.chromium,pw.webkit):
        try:
            engine.launch().close()
        except Exception as exc:
            raise SystemExit(engine.name+' launch failed. Run from Mac Terminal. '+str(exc).splitlines()[0])
PY
export JOBS=2
REG_OUT=$(mktemp -d "${TMPDIR:-/tmp}/regression.XXXXXX") || exit 2
export REG_OUT
echo "$revision" > "$REG_OUT/commit.txt"
echo "Testing $revision · logs $REG_OUT"
rc=0
bash tests/run_regression.sh || rc=1
extra=0
passed=0
for f in tests/*.cjs; do
  grep -Fq "$f" tests/run_regression.sh && continue
  extra=$((extra+1))
  log="$REG_OUT/$(basename "$f").log"
  if node "$f" >"$log" 2>&1; then
    passed=$((passed+1))
    echo "PASS $f"
  else
    cat "$log"
    echo "FAIL $f"
    rc=1
  fi
done
[ -s "$REG_OUT/summary.tsv" ] || exit 2
read -r ok total < <(awk -F '\t' '$2==0{ok++} END{print ok+0, NR}' "$REG_OUT/summary.tsv")
verify_revision || { echo 'Code changed during the run. Recheck before release.'; rc=1; }
echo "Combined $((ok+passed))/$((total+extra)) · exit $rc · $REG_OUT"
exit "$rc"
