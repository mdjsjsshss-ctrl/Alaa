#!/usr/bin/env python3
"""BLACK JOHN — full-market data pipeline (15m klines, funding, cohort metrics).

Sources: data.binance.vision monthly archives (zip+CRC verified) and fapi REST
for the post-archive tail. Read-only market data. Resumable, parallel.
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "fullmarket")
BASE = "https://data.binance.vision/data/futures/um"
FAPI = "https://fapi.binance.com"
HDRS = {"User-Agent": "bj-research/1.0"}

MONTHS = ["2025-12", "2026-01", "2026-02", "2026-03", "2026-04", "2026-05",
          "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]


def http(url, timeout=60):
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def save_zip_verify(url, dest):
    """Download zip, CRC-verify, extract CSV. Returns True on success."""
    if os.path.exists(dest):
        return True
    try:
        raw = http(url, timeout=120)
    except Exception:
        return False
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if z.testzip() is not None:
                return False
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            for name in z.namelist():
                if name.endswith(".csv"):
                    with open(dest, "wb") as f:
                        f.write(z.read(name))
        return True
    except Exception:
        return False


def fetch_symbol_15m(sym):
    out = []
    for m in MONTHS:
        dest = os.path.join(DATA, "klines_15m", sym, f"{sym}-15m-{m}.csv")
        url = f"{BASE}/monthly/klines/{sym}/15m/{sym}-15m-{m}.zip"
        if not save_zip_verify(url, dest):
            out.append(("missing", sym, m))
    return out


def fetch_tail_rest(sym):
    """REST 15m klines for the post-archive window (last ~3 days of window)."""
    dest = os.path.join(DATA, "klines_15m", sym, f"{sym}-15m-2026-12-tail.csv")
    if os.path.exists(dest):
        return None
    start = int(dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    rows = []
    try:
        while True:
            url = f"{FAPI}/fapi/v1/klines?symbol={sym}&interval=15m&startTime={start}&limit=1500"
            batch = json.loads(http(url))
            if not batch:
                break
            rows.extend(batch)
            if len(batch) < 1500:
                break
            start = batch[-1][0] + 60_000
    except Exception as e:
        return ("rest_fail", sym, str(e)[:80])
    if not rows:
        return ("rest_empty", sym, "")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", newline="") as f:
        w = csv.writer(f)
        for r in rows:
            w.writerow(r[:12])
    return None


def fetch_funding(sym):
    out = []
    for m in MONTHS:
        dest = os.path.join(DATA, "funding", sym, f"{sym}-funding-{m}.csv")
        url = f"{BASE}/monthly/fundingRate/{sym}/{sym}-fundingRate-{m}.zip"
        if not save_zip_verify(url, dest):
            out.append(("missing", sym, m))
    return out


def fetch_metrics_day(args):
    sym, day = args
    dest = os.path.join(DATA, "metrics", sym, f"{sym}-metrics-{day}.csv")
    url = f"{BASE}/daily/metrics/{sym}/{sym}-metrics-{day}.zip"
    return (sym, day, save_zip_verify(url, dest))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "klines"
    syms = json.load(open("/tmp/all_symbols.json"))
    print(f"mode={mode} symbols={len(syms)}", flush=True)
    misses = []
    if mode in ("klines", "all"):
        with ThreadPoolExecutor(max_workers=8) as ex:
            futs = {ex.submit(fetch_symbol_15m, s): s for s in syms}
            done = 0
            for fu in as_completed(futs):
                misses.extend(fu.result())
                done += 1
                if done % 100 == 0:
                    print(f"klines: {done}/{len(syms)} symbols, misses={len(misses)}", flush=True)
        json.dump(misses, open(os.path.join(DATA, "klines_missing.json"), "w"))
        print(f"klines done. missing month-files: {len(misses)}", flush=True)
        with ThreadPoolExecutor(max_workers=8) as ex:
            tails = [r for r in (fu.result() for fu in [ex.submit(fetch_tail_rest, s) for s in syms]) if r]
        json.dump([t for t in tails if t], open(os.path.join(DATA, "tail_failures.json"), "w"))
        print(f"tail done. failures: {len([t for t in tails if t])}", flush=True)
    if mode in ("funding", "all"):
        with ThreadPoolExecutor(max_workers=8) as ex:
            fmiss = []
            for fu in as_completed([ex.submit(fetch_funding, s) for s in syms]):
                fmiss.extend(fu.result())
        json.dump(fmiss, open(os.path.join(DATA, "funding_missing.json"), "w"))
        print(f"funding done. missing: {len(fmiss)}", flush=True)
    if mode in ("metrics", "metrics_full"):
        if mode == "metrics":
            cohort = json.load(open(os.path.join(ROOT, "data", "manifest.json")))["symbols"]
        else:
            cohort = syms
        days = [(dt.date(2025, 12, 3) + dt.timedelta(d)).isoformat()
                for d in range((dt.date(2026, 11, 30) - dt.date(2025, 12, 3)).days + 1)]
        tasks = [(s, d) for s in cohort for d in days
                 if not os.path.exists(os.path.join(DATA, "metrics", s, f"{s}-metrics-{d}.csv"))]
        print(f"metrics tasks: {len(tasks)}", flush=True)
        with ThreadPoolExecutor(max_workers=8) as ex:
            for i, (s, d, good) in enumerate(ex.map(fetch_metrics_day, tasks)):
                if (i + 1) % 500 == 0:
                    print(f"metrics: {i+1}/{len(tasks)}", flush=True)
        total_ok = sum(1 for s in cohort for d in days if os.path.exists(
            os.path.join(DATA, "metrics", s, f"{s}-metrics-{d}.csv")))
        print(f"metrics done: {total_ok}/{len(cohort)*len(days)}", flush=True)


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    main()
