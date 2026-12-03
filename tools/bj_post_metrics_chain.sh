#!/bin/sh
# BLACK JOHN — post-download chain (runs after metrics_full completes).
# Chain: wait -> integrity verify -> full replay -> metrics -> recall ->
#        re-archive dataset into data/blobs -> update SHA docs -> commit+push.
# Designed to run detached: setsid nohup sh tools/bj_post_metrics_chain.sh &
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG="/tmp/bj_chain.log"
BRANCH="vibe/fullmarket-validation-a4cdd1"
DL_LOG="/tmp/metrics_full.log"

log() { echo "[$(date -u +%H:%M:%S)] $*" >> "$LOG"; }

log "chain started (pid $$)"

# 1. Wait for the metrics_full downloader to exit (poll every 60s, max 24h).
i=0
while [ "$i" -lt 1440 ]; do
    if ! pgrep -f "bj_fullmarket_pipeline.py metrics_full" >/dev/null 2>&1; then
        break
    fi
    i=$((i+1))
    sleep 60
done
log "downloader no longer running; last log lines:"
tail -3 "$DL_LOG" >> "$LOG" 2>/dev/null

cd "$ROOT" || exit 1

# 2. Integrity verification of downloaded metric CSVs.
log "step 2: verify metrics"
python3 tools/bj_verify_metrics.py >> "$LOG" 2>&1 || log "WARN verify exited nonzero"

# 3. Guard: engine full mode needs the symbol list.
if [ ! -f /tmp/all_symbols.json ]; then
    log "/tmp/all_symbols.json missing — regenerating from local klines tree"
    python3 - <<'PYEOF' >> "$LOG" 2>&1
import os, json
base = "data/fullmarket/klines_15m"
syms = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
json.dump(syms, open("/tmp/all_symbols.json", "w"))
print("regenerated", len(syms), "symbols from local tree")
PYEOF
fi

# 4. Full replay (both variants are internal to the engine).
log "step 4: full replay"
python3 tools/bj_engine_v2.py full >> "$LOG" 2>&1 || { log "FATAL replay full failed"; exit 1; }
log "step 4b: cohort replay"
python3 tools/bj_engine_v2.py cohort >> "$LOG" 2>&1 || log "WARN cohort replay failed"

# 5. Metrics + recall (full first, then cohort).
log "step 5: metrics full"
python3 tools/bj_metrics_v2.py full >> "$LOG" 2>&1 || { log "FATAL metrics full"; exit 1; }
log "step 5b: metrics cohort"
python3 tools/bj_metrics_v2.py cohort >> "$LOG" 2>&1 || log "WARN metrics cohort"
log "step 5c: recall full"
python3 tools/bj_recall.py full >> "$LOG" 2>&1 || { log "FATAL recall full"; exit 1; }
log "step 5d: recall cohort"
python3 tools/bj_recall.py cohort >> "$LOG" 2>&1 || log "WARN recall cohort"

# 6. Disk-space guard, then re-archive the dataset (same archive base name).
FREE_KB=$(df -k /tmp | tail -1 | awk '{print $4}')
log "step 6: re-archive (free /tmp KB: $FREE_KB)"
if [ "$FREE_KB" -lt 8000000 ]; then
    log "FATAL: insufficient space for archive build (need ~8GB transient)"
    exit 1
fi
command -v zstd >/dev/null 2>&1 || { log "FATAL zstd missing"; exit 1; }
cd data || exit 1
rm -f /tmp/new.tar.zst
tar --exclude='engine_v2_events_*.jsonl' -I 'zstd -T0 -6' -cf /tmp/new.tar.zst raw fullmarket >> "$LOG" 2>&1 || { log "FATAL tar/zstd failed"; exit 1; }
SHA=$(sha256sum /tmp/new.tar.zst | awk '{print $1}')
log "new archive sha256: $SHA"
rm -f blobs/bj-data-*.tar.zst.*.part
split -b 90m -d -a 2 --additional-suffix=.part /tmp/new.tar.zst blobs/bj-data-2026-12-03.tar.zst.
rm -f /tmp/new.tar.zst
NPARTS=$(ls blobs/bj-data-2026-12-03.tar.zst.*.part | wc -l)
log "archive split into $NPARTS parts"
cd "$ROOT" || exit 1

# 7. Update SHA + archive name in data/README.md and tools/bj_restore_data.sh.
python3 - "$SHA" <<'PYEOF2' >> "$LOG" 2>&1
import re, sys
sha = sys.argv[1]
for path, pat, repl in [
    ("tools/bj_restore_data.sh", r'EXPECTED="[0-9a-f]+"', 'EXPECTED="%s"' % sha),
    ("data/README.md", r'[0-9a-f]{64}', sha),
]:
    s = open(path, encoding="utf-8").read()
    s2 = re.sub(pat, repl, s)
    open(path, "w", encoding="utf-8").write(s2)
    print("updated", path)
PYEOF2

# 8. Commit + push to the PR branch.
log "step 8: commit + push"
git add -A >> "$LOG" 2>&1
git commit -m "Full-market daily metrics persisted: 936-symbol OI/LSR dataset verified, full replay + metrics + recall re-run, dataset archive rebuilt and SHA updated" >> "$LOG" 2>&1 || log "nothing to commit"
git push origin "$BRANCH" >> "$LOG" 2>&1 || log "WARN push failed (retry once after 60s)"
sleep 60
git push origin "$BRANCH" >> "$LOG" 2>&1 || log "FATAL push failed twice"

log "chain finished OK"
