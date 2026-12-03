#!/usr/bin/env bash
# BLACK JOHN R10 — full offline test suite runner.
# Usage: bash tests/run_tests.sh
# Exits non-zero on the first failing suite. Writes nothing outside data/.
set -uo pipefail
cd "$(dirname "$0")/.."

fail=0
run() {
    echo "=== $1 ==="
    if python3 "$1"; then
        echo "--- PASS: $1"
    else
        echo "--- FAIL: $1"
        fail=1
    fi
    echo
}

run tests/bj_r10_static_tests.py
run tests/bj_r10_lane_logic_tests.py
run tests/bj_r10_lane_realdata.py
run tools/bj_tv_limits_audit.py

if [ "$fail" -eq 0 ]; then
    echo "ALL SUITES PASSED"
else
    echo "SUITE FAILURES PRESENT"
fi
exit "$fail"
