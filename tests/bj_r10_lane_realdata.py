#!/usr/bin/env python3
"""BLACK JOHN R10.m — behavioral run of the merged research lanes on REAL
Binance 15m data (local full-market archive).

This is an offline parity harness: it runs Python mirrors of the Pine lanes
(stat respect levels, frozen plan lifecycle, closed-break rejections, CSI
ladder) bar-by-bar with no lookahead on closed candles only. It measures how
the lanes behave on real data — distributions and rates — NOT predictive
performance. Full Pine parity still requires TradingView runtime (disclosed).

Usage: python3 tests/bj_r10_lane_realdata.py [SYMBOL ...]
Writes: data/r10_lane_realdata.json
"""
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KL = ROOT / "data" / "fullmarket" / "klines_15m"
OUT = ROOT / "data" / "r10_lane_realdata.json"

PIVOT = 5          # i_pivotL/R
BREAK_ATR = 0.10   # i_breakMarginAtr
ACCEPT_N = 2       # 30min acceptance on 15m
CEIL_MIN_TESTS = 2
WARMUP = 240
MAXBARS = 3500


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


def run_symbol(sym, rows):
    atr = atr_series(rows)
    # ---- lane 1: statistical respect levels (R7.2 S1, default OFF in Pine)
    levels = []
    for i in range(WARMUP + 2 * PIVOT, len(rows)):
        if i - WARMUP > MAXBARS:
            break
        a = atr[i]
        if not a:
            continue
        pi = i - PIVOT
        win = rows[pi - PIVOT: pi + PIVOT + 1]
        hi = max(r[2] for r in win)
        lo = min(r[3] for r in win)
        if rows[pi][2] == hi:
            if not any(not lv["broken"] and lv["side"] == -1 and abs(lv["price"] - hi) <= 0.5 * a for lv in levels):
                levels.append(dict(price=hi, side=-1, touches=0, bounces=0,
                                   broken=False, wait=False, last=None, bar=0))
        if rows[pi][3] == lo:
            if not any(not lv["broken"] and lv["side"] == 1 and abs(lv["price"] - lo) <= 0.5 * a for lv in levels):
                levels.append(dict(price=lo, side=1, touches=0, bounces=0,
                                   broken=False, wait=False, last=None, bar=0))
        for lv in levels:
            if lv["broken"]:
                continue
            p, s = lv["price"], lv["side"]
            if (s == 1 and rows[i][4] < p - 0.15 * a) or (s == -1 and rows[i][4] > p + 0.15 * a):
                lv["broken"] = True
                continue
            t = rows[i][3] <= p + 0.25 * a and rows[i][2] >= p - 0.25 * a
            if t and (lv["last"] is None or i - lv["last"] >= 6):
                lv["touches"] += 1
                lv["last"] = i
                lv["wait"] = True
            elif lv["last"] is not None and i - lv["last"] > 12:
                lv["wait"] = False
            b = rows[i][4] >= p + 1.0 * a if s == 1 else rows[i][4] <= p - 1.0 * a
            if b and lv["wait"] and lv["last"] is not None and i - lv["last"] <= 12:
                lv["bounces"] += 1
                lv["wait"] = False

    # ---- lane 2: closed-break rejections + CSI ladder vs rolling cap
    cap_win = 96
    rejects = tests = weak_run = 0
    pend = None
    csi_hist = {2: 0, 1: 0, 0: 0, -1: 0}
    in_zone = False
    zone_low = None
    for i in range(WARMUP + cap_win, len(rows)):
        if i - WARMUP > MAXBARS:
            break
        a = atr[i]
        if not a:
            continue
        cap = max(r[2] for r in rows[i - cap_win:i])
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
        weak = not in_zone and c < cap - 0.6 * a
        weak_run = weak_run + 1 if weak else 0
        if rejects >= 1:
            v = 0
        elif weak_run >= 2:
            v = 2
        elif tests >= CEIL_MIN_TESTS and weak_run == 0:
            v = -1
        else:
            v = 1
        csi_hist[v] += 1

    # ---- lane 3: frozen plan lifecycle entered at confirmed pivot lows
    plan = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for pi in range(WARMUP + PIVOT, len(rows) - PIVOT - 40):
        if pi - WARMUP > MAXBARS:
            break
        a = atr[pi]
        if not a:
            continue
        win = rows[pi - PIVOT: pi + PIVOT + 1]
        lo = min(r[3] for r in win)
        if rows[pi][3] != lo:
            continue
        entry = rows[pi][4]
        stop = entry - 0.25 * a
        risk = entry - stop
        r2 = entry + 2.0 * risk
        status, born = 1, pi
        for i in range(pi + 1, min(len(rows), pi + 97)):
            c, hl, hh = rows[i][4], rows[i][3], rows[i][2]
            if status == 1 and i - born > 72:
                status = 5
            if status == 1 and c > entry:
                status = 2
            if status == 2:
                if hl <= stop:
                    status = 3
                elif hh >= r2:
                    status = 4
            if status >= 3:
                break
        plan[status] += 1

    tot_lev = len(levels)
    touched = [lv for lv in levels if lv["touches"] >= 1]
    return {
        "levels": tot_lev,
        "levels_touched": len(touched),
        "avg_touches": round(sum(lv["touches"] for lv in levels) / tot_lev, 2) if tot_lev else 0,
        "touch_bounce_rate": round(
            sum(lv["bounces"] for lv in touched) / max(1, sum(lv["touches"] for lv in touched)), 3),
        "level_break_rate": round(sum(1 for lv in levels if lv["broken"]) / tot_lev, 3) if tot_lev else 0,
        "break_rejections": rejects,
        "pressure_tests": tests,
        "csi_distribution": csi_hist,
        "plan_outcomes": plan,
    }


def main():
    syms = sys.argv[1:]
    if not syms:
        syms = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT",
                "ALGOUSDT", "STRKUSDT", "FHEUSDT", "RIVERUSDT", "ALLOUSDT"]
    results, errors = {}, []
    for sym in syms:
        if not (KL / sym).exists():
            errors.append(f"{sym}: no local klines")
            continue
        rows = load_symbol(sym)
        if len(rows) < WARMUP + 500:
            errors.append(f"{sym}: only {len(rows)} rows")
            continue
        results[sym] = run_symbol(sym, rows)
        print(f"{sym}: bars={min(len(rows), MAXBARS+WARMUP)} "
              f"levels={results[sym]['levels']} bounce_rate={results[sym]['touch_bounce_rate']} "
              f"rejects={results[sym]['break_rejections']} plan={results[sym]['plan_outcomes']}",
              flush=True)
    agg_csi = {k: sum(r["csi_distribution"][k] for r in results.values()) for k in (2, 1, 0, -1)}
    agg_plan = {k: sum(r["plan_outcomes"].get(k, 0) for r in results.values()) for k in (1, 2, 3, 4, 5)}
    doc = {
        "disclosure": ("Offline Python mirror of the R10.m Pine research lanes on real "
                       "Binance 15m closed candles; NOT TradingView runtime parity and "
                       "NOT a predictive-performance claim."),
        "symbols": results,
        "aggregate": {"csi_distribution": agg_csi, "plan_outcomes": agg_plan},
        "errors": errors,
    }
    OUT.write_text(json.dumps(doc, indent=1))
    print(f"\nwrote {OUT}")
    print("aggregate CSI:", agg_csi)
    print("aggregate plan:", agg_plan)
    if errors:
        print("errors:", errors)


if __name__ == "__main__":
    main()
