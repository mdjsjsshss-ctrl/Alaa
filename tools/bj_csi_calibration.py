#!/usr/bin/env python3
"""BLACK JOHN R10.m — CSI ladder calibration study (research only).

The realdata harness showed REJECTED = 0 across all symbols. This tool
quantifies WHY and measures ladder sensitivity to its two thresholds
(CEIL_MIN_TESTS, weak threshold in ATR) without changing the indicator.

Key semantics being studied (mirrored from BLACK_JOHN_R10_MULTI_LANE.pine):
  - rejects are CUMULATIVE and never reset: one failed closed break hardens
    the level permanently (structural memory, by design).
  - weak_run counts consecutive closes > weakThr*ATR below the 96-bar cap.
  - REJECTED needs rejects==0 AND weak_run==0 AND tests>=min simultaneously.

Usage: python3 tools/bj_csi_calibration.py
Writes: data/csi_calibration.json
"""
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KL = ROOT / "data" / "fullmarket" / "klines_15m"
OUT = ROOT / "data" / "csi_calibration.json"

PIVOT = 5
BREAK_ATR = 0.10
CAP_WIN = 96
ACCEPT_N = 2
WARMUP = 240
MAXBARS = 3500
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT",
           "ALGOUSDT", "STRKUSDT", "FHEUSDT", "RIVERUSDT", "ALLOUSDT"]

# Sensitivity grid (research): weakThr in ATR units, minTests thresholds.
WEAK_THR_GRID = [0.6, 0.8, 1.0]
MIN_TESTS_GRID = [1, 2, 3]


def load_symbol(sym):
    rows = []
    for f in sorted(glob.glob(str(KL / sym / f"{sym}-15m-*.csv"))):
        with open(f) as fh:
            next(fh)
            for ln in fh:
                p = ln.split(",")
                if len(p) >= 6:
                    rows.append((int(p[0]), float(p[1]), float(p[2]),
                                 float(p[3]), float(p[4]), float(p[5])))
    rows.sort()
    return rows


def atr_series(rows, n=14):
    out = [None] * len(rows)
    trs = []
    for i in range(1, len(rows)):
        _, _, h, l, c, _ = rows[i]
        pc = rows[i - 1][4]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
        if len(trs) >= n:
            out[i] = sum(trs[-n:]) / n
    return out


def run_lane2(rows, atr, weak_thr, min_tests):
    """Returns (csi_hist, diagnostics)."""
    hist = {2: 0, 1: 0, 0: 0, -1: 0}
    rejects = tests = weak_run = 0
    pend = None
    in_zone = False
    zone_low = None
    wr_hist = {}
    near_cap_weak0 = 0
    for i in range(WARMUP + CAP_WIN, len(rows)):
        if i - WARMUP > MAXBARS:
            break
        a = atr[i]
        if not a:
            continue
        cap = max(r[2] for r in rows[i - CAP_WIN:i])
        o, h, l, c = rows[i][1], rows[i][2], rows[i][3], rows[i][4]
        touch = h >= cap - 0.6 * a and cap - 0.25 * a <= c <= cap + BREAK_ATR * a
        if touch and not in_zone:
            tests += 1
            in_zone = True
            zone_low = l
        elif in_zone:
            zone_low = min(zone_low, l)
            if c < cap - 0.6 * a and cap - zone_low >= 0.5 * a:
                in_zone = False
        if c > cap + BREAK_ATR * a:
            pend = i
        elif pend is not None:
            if i - pend <= ACCEPT_N and c < cap - 0.25 * a:
                rejects += 1
                pend = None
            elif i - pend > ACCEPT_N:
                pend = None
        weak = not in_zone and c < cap - weak_thr * a
        weak_run = weak_run + 1 if weak else 0
        wr_hist[weak_run] = wr_hist.get(weak_run, 0) + 1
        if weak_run == 0:
            near_cap_weak0 += 1
        if rejects >= 1:
            v = 0
        elif weak_run >= 2:
            v = 2
        elif tests >= min_tests and weak_run == 0:
            v = -1
        else:
            v = 1
        hist[v] += 1
    return hist, {"wr_hist_top": dict(sorted(wr_hist.items(), key=lambda kv: -kv[1])[:5]),
                  "weak_run0_frac": round(near_cap_weak0 / max(1, sum(wr_hist.values())), 4)}


def main():
    agg = {}
    details = {}
    for sym in SYMBOLS:
        rows = load_symbol(sym)
        atr = atr_series(rows)
        for wt in WEAK_THR_GRID:
            for mt in MIN_TESTS_GRID:
                hist, diag = run_lane2(rows, atr, wt, mt)
                key = f"wt{wt}_mt{mt}"
                a = agg.setdefault(key, {k: 0 for k in hist})
                for k, v in hist.items():
                    a[k] += v
                if wt == 0.6 and mt == 2:
                    details[sym] = diag
    out = {"params": {"weak_thr_grid": WEAK_THR_GRID, "min_tests_grid": MIN_TESTS_GRID,
                      "cap_win": CAP_WIN, "break_atr": BREAK_ATR, "accept_n": ACCEPT_N},
           "per_symbol_baseline_wt0.6_mt2": details,
           "aggregate": {}}
    for key, hist in sorted(agg.items()):
        tot = sum(hist.values())
        out["aggregate"][key] = {
            "bars": tot,
            "pct": {str(k): round(100.0 * v / tot, 2) for k, v in hist.items()},
        }
    OUT.write_text(json.dumps(out, indent=1))
    base = out["aggregate"]["wt0.6_mt2"]
    print(f"baseline wt0.6/mt2: {base['pct']} (n={base['bars']})")
    print(f"per-symbol weak_run==0 fraction: {details}")
    for key in ("wt0.8_mt2", "wt1.0_mt2", "wt0.6_mt1", "wt0.6_mt3"):
        print(f"{key}: {out['aggregate'][key]['pct']}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
