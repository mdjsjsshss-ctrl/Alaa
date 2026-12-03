#!/usr/bin/env python3
"""BLACK JOHN — data quality audit over data/raw (klines, metrics, funding).

Checks: file counts, header rows, duplicate timestamps, monotonicity,
gap statistics vs expected cadence, per-symbol coverage windows.
Writes data/data_quality.json and prints a summary.
"""
import csv
import datetime as dt
import glob
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW5 = os.path.join(ROOT, "data", "raw", "csv_5m")
MET = os.path.join(ROOT, "data", "raw", "csv_metrics")
FUND = os.path.join(ROOT, "data", "raw", "funding")

TF5 = 300_000


def audit_klines():
    per_sym = defaultdict(lambda: {"files": 0, "bars": 0, "dupes": 0, "gaps": 0,
                                   "gap_minutes_total": 0, "bad_rows": 0, "header_rows": 0,
                                   "first": None, "last": None, "max_gap_min": 0})
    for p in sorted(glob.glob(os.path.join(RAW5, "*.csv"))):
        sym = os.path.basename(p).split("-5m-")[0]
        s = per_sym[sym]
        s["files"] += 1
        ts = []
        with open(p, newline="") as f:
            for r in csv.reader(f):
                if not r:
                    continue
                if not r[0].strip().isdigit():
                    s["header_rows"] += 1
                    continue
                try:
                    ts.append(int(r[0]))
                except ValueError:
                    s["bad_rows"] += 1
        s["bars"] += len(ts)
        for i in range(1, len(ts)):
            d = ts[i] - ts[i - 1]
            if d == 0:
                s["dupes"] += 1
            elif d > TF5:
                s["gaps"] += 1
                s["gap_minutes_total"] += d // 60_000
                s["max_gap_min"] = max(s["max_gap_min"], d // 60_000)
        if ts:
            if s["first"] is None or ts[0] < s["first"]:
                s["first"] = ts[0]
            if s["last"] is None or ts[-1] > s["last"]:
                s["last"] = ts[-1]
    return per_sym


def audit_metrics():
    per_sym = defaultdict(lambda: {"files": 0, "rows": 0, "dupes": 0, "first": None, "last": None})
    for p in sorted(glob.glob(os.path.join(MET, "*.csv"))):
        sym = os.path.basename(p).split("-metrics-")[0]
        s = per_sym[sym]
        s["files"] += 1
        ts = []
        with open(p, newline="") as f:
            for r in csv.reader(f):
                if len(r) < 3 or r[0] == "create_time":
                    continue
                try:
                    ts.append(int(dt.datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S")
                                 .replace(tzinfo=dt.timezone.utc).timestamp() * 1000))
                except ValueError:
                    continue
        s["rows"] += len(ts)
        s["dupes"] += len(ts) - len(set(ts))
        if ts:
            if s["first"] is None or min(ts) < s["first"]:
                s["first"] = min(ts)
            if s["last"] is None or max(ts) > s["last"]:
                s["last"] = max(ts)
    return per_sym


def main():
    k = audit_klines()
    m = audit_metrics()
    fund_syms = len(glob.glob(os.path.join(FUND, "*.json")))
    out = {"klines": dict(k), "metrics": dict(m), "funding_symbols": fund_syms}
    with open(os.path.join(ROOT, "data", "data_quality.json"), "w") as f:
        json.dump(out, f, indent=1)
    tot_bars = tot_dupes = tot_gaps = tot_gap_min = 0
    print(f"{'symbol':18s} {'files':>5s} {'bars':>7s} {'dupes':>5s} {'gaps':>5s} {'gap_min':>8s} {'max_gap':>8s} {'first':>12s} {'last':>12s} {'met_files':>9s} {'met_rows':>8s}")
    for sym in sorted(k):
        s = k[sym]
        mm = m.get(sym, {"files": 0, "rows": 0})
        tot_bars += s["bars"]; tot_dupes += s["dupes"]; tot_gaps += s["gaps"]; tot_gap_min += s["gap_minutes_total"]
        f1 = dt.datetime.fromtimestamp(s["first"] / 1000, dt.timezone.utc).strftime("%Y-%m-%d") if s["first"] else "-"
        l1 = dt.datetime.fromtimestamp(s["last"] / 1000, dt.timezone.utc).strftime("%Y-%m-%d") if s["last"] else "-"
        print(f"{sym:18s} {s['files']:5d} {s['bars']:7d} {s['dupes']:5d} {s['gaps']:5d} {s['gap_minutes_total']:8d} {s['max_gap_min']:8d} {f1:>12s} {l1:>12s} {mm['files']:9d} {mm['rows']:8d}")
    print(f"TOTAL bars={tot_bars} dupes={tot_dupes} gaps={tot_gaps} gap_minutes={tot_gap_min} funding_syms={fund_syms}")


if __name__ == "__main__":
    main()
