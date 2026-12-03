#!/usr/bin/env python3
"""BLACK JOHN — Recall / F1 evaluation (pre-registered definitions).

Ground-truth move start (per symbol, per threshold thr):
  bar i starts a move when high[i+1 .. i+96] >= close[i] * (1 + thr) and bar i
  is the FIRST qualifying bar of the episode (no qualifying bar in
  [i-96, i-1]). Episode anchoring prevents one long rally from producing
  hundreds of overlapping "starts".

Detection:
  a family event (role=family) of the same variant/mode with
  0 <= start_bar - event_bar <= 288 (72h lead window).

Outputs per (variant, mode, family, thr, split):
  n_starts, detected, recall, precision (same definition as bj_metrics_v2),
  f1, median_lead (bars before start).
Run: python3 tools/bj_recall.py [cohort|full]
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bj_engine_v2 as eng

ROOT = eng.ROOT
WHICH = sys.argv[1] if len(sys.argv) > 1 else "cohort"
EV = os.path.join(ROOT, "data", f"engine_v2_events_{WHICH}.jsonl")
OUT = os.path.join(ROOT, "data", f"engine_v2_recall_{WHICH}.json")

THRS = [0.05, 0.10, 0.20, 0.30, 0.50]
HZ24 = eng.HZ["24h"]
LEAD = eng.HZ["72h"]
SPLITS = ("dev", "val", "holdout")


def load_events():
    rows = defaultdict(list)
    with open(EV) as f:
        for line in f:
            r = json.loads(line)
            if r["role"] == "family":
                rows[r["symbol"]].append(r)
    return rows


def move_starts(c, h, thr):
    n = len(c)
    hits = np.zeros(n, dtype=bool)
    for k in range(1, HZ24 + 1):
        hits[: n - k] |= h[k:] >= c[: n - k] * (1 + thr)
    starts = []
    last = -10**9
    for i in np.where(hits)[0]:
        if i - last > HZ24:
            starts.append(int(i))
            last = i
    return starts


def main():
    events = load_events()
    manifest = json.load(open(os.path.join(ROOT, "data", "manifest.json")))
    cohort = set(manifest["symbols"])
    syms = sorted({r["symbol"] for r in [x for v in events.values() for x in v]} |
                  (cohort if WHICH == "cohort" else set()))
    # ground truth per (symbol, thr)
    truth = {}
    prices = {}
    for si, sym in enumerate(syms):
        bars = eng.load_cohort_15m(sym) if sym in cohort else eng.load_15m_dir(sym, eng.FULL)
        if len(bars) < 3000:
            continue
        arr = (np.array([b[0] for b in bars]), np.array([b[1][0] for b in bars]),
               np.array([b[1][1] for b in bars]), np.array([b[1][2] for b in bars]),
               np.array([b[1][3] for b in bars]))
        n = len(bars)
        splits = np.where(np.arange(n) < n * 0.6, "dev",
                          np.where(np.arange(n) < n * 0.8, "val", "holdout")).astype(object)
        prices[sym] = (arr, splits)
        for thr in THRS:
            truth[(sym, thr)] = move_starts(arr[4], arr[2], thr)
        if (si + 1) % 100 == 0:
            print(f"truth {si+1}/{len(syms)}", flush=True)

    stats = defaultdict(lambda: {"n_starts": 0, "detected": 0, "lead": []})
    ev_by = defaultdict(list)
    for sym, evs in events.items():
        for e in evs:
            ev_by[(sym, e["variant"], e["mode"], e["family"])].append(e)

    for sym, arr_splits in prices.items():
        arr, splits = arr_splits
        for thr in THRS:
            for start in truth[(sym, thr)]:
                sp = str(splits[start])
                for (s2, v, m, fam), evs in ev_by.items():
                    if s2 != sym:
                        continue
                    best = None
                    for e in evs:
                        d = start - e["bar"]
                        if 0 <= d <= LEAD and (best is None or d < best):
                            best = d
                    key = (v, m, fam, str(thr), sp)
                    stats[key]["n_starts"] += 1
                    if best is not None:
                        stats[key]["detected"] += 1
                        stats[key]["lead"].append(best)

    # precision side from events themselves (same pre-registered def)
    prec = defaultdict(lambda: [0, 0])
    with open(EV) as f:
        for line in f:
            r = json.loads(line)
            if r["role"] != "family":
                continue
            for thr in THRS:
                t = str(thr)
                if r[f"hit_{t}"] is not None:
                    prec[(r["variant"], r["mode"], r["family"], t, r["split"])][1] += 1
                prec[(r["variant"], r["mode"], r["family"], t, r["split"])][0] += 1

    out = []
    for key in sorted(stats):
        v, m, fam, t, sp = key
        s = stats[key]
        rec = s["detected"] / s["n_starts"] if s["n_starts"] else None
        p0, hit = prec.get(key, [0, 0])
        prc = hit / p0 if p0 else None
        f1 = (2 * prc * rec / (prc + rec)) if (prc and rec) else 0.0
        lead = float(np.median(s["lead"])) if s["lead"] else None
        out.append({"variant": v, "mode": m, "family": fam, "thr": t, "split": sp,
                    "n_starts": s["n_starts"], "detected": s["detected"],
                    "recall": round(rec, 4) if rec is not None else None,
                    "precision": round(prc, 4) if prc is not None else None,
                    "f1": round(f1, 4), "median_lead_bars": lead})
    json.dump(out, open(OUT, "w"), indent=1)
    print(f"WROTE {OUT} rows={len(out)}")
    for r in out:
        if r["split"] == "val" and r["thr"] in ("0.05", "0.2") and r["n_starts"] >= 20:
            print(f"{r['variant']}|{r['mode']}|{r['family']:32s} thr={r['thr']} "
                  f"starts={r['n_starts']:5d} recall={r['recall']} prec={r['precision']} f1={r['f1']} lead={r['median_lead_bars']}")


if __name__ == "__main__":
    main()
