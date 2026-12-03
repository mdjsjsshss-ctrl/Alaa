#!/bin/sh
# BLACK JOHN — one-command dataset restore.
# Reassembles the tracked archive parts, verifies SHA-256, extracts under data/.
# Data currently covered: full-market 15m klines (936 symbols, 2025-12→2026-11
# + December tail), deterministic cohort raw 5m + daily metrics + funding.
# Usage: bash tools/bj_restore_data.sh [--force]
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ARCHIVE="bj-data-2026-12-03.tar.zst"
EXPECTED="422535223d3c40fc664304b92109086620a21ec445220225cac0c2b58f2dd109"
BLOBS="$ROOT/data/blobs"
DEST="$ROOT/data"

if [ -d "$DEST/fullmarket/klines_15m" ] && [ -d "$DEST/raw/csv_5m" ] && [ "$1" != "--force" ]; then
    echo "Data already present under data/. Use --force to re-extract."
    exit 0
fi

command -v zstd >/dev/null 2>&1 || { echo "zstd is required (apt install zstd / pip install zstandard)"; exit 1; }

echo "Verifying SHA-256 of reassembled archive..."
cat "$BLOBS/$ARCHIVE".*.part | sha256sum | grep -q "$EXPECTED" \
    || { echo "SHA-256 MISMATCH — parts are corrupt or incomplete"; exit 1; }

echo "Extracting..."
cat "$BLOBS/$ARCHIVE".*.part | zstd -T0 -d | tar -x -C "$DEST"
echo "Restored: $(find "$DEST/fullmarket/klines_15m" -name '*.csv' | wc -l) 15m kline files, $(find "$DEST/raw" -name '*.csv' | wc -l) cohort raw files"
