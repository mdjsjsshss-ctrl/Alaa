#!/usr/bin/env python3
"""BLACK JOHN — Recall / F1 evaluation (pre-registered definitions).

Ground-truth move start (per symbol, per threshold thr):
  bar i starts a move when high[i+1 .. i+96] >= close[i] * (1 + thr) and bar i
  is the FIRST qualifying bar of the episode (no qualifying bar in
  [i-96, i-1]). Episode anchoring prevents one long rally from producing
  hundreds of overlapping "starts".

Detection (amendment v2, fixed after val-split inspection, BEFORE any holdout
look):
  a family 'run-start' event of the same variant/mode with
  0 <= start_bar - event_bar <= 288 (72h lead window). A run-start is the
  first event of a contiguous activity run: no same-family event in
  [e-96, e-1]. High-frequency families fire on most bars, so counting any
  event inside the window is degenerate (recall=1 for every family); only
  family ONSET near a move start is evidence of detection. Family duty cycle
  (share of bars within 24h after an event) is reported for context.

Memory-safe for the full-market file (~4M rows): events are stored as compact
tuples grouped per symbol; prices are loaded symbol-by-symbol and released.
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
THR_KEYS = [str(t) for t in THRS]
HZ24 = eng.HZ["24h"]
LEAD = eng.HZ["72h"]
SPLITS = ("dev", "val", "holdout")


def load_events_by_symbol():
    bysym = defaultdict(list)
    with open(EV) as f:
        for line in f:
            r = json.loads(line)
            if r["role"] != "family":
                continue
            hits = tuple(r.get(f"hit_{k}") for k in THR_KEYS)
            bysym[r["symbol"]].append((r["variant"], r["mode"], r["family"],
                                       int(r["bar"]), r["split"], hits))
    return bysym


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
    manifest = json.load(open(os.path.join(ROOT, "data", "manifest.json")))
    cohort = set(manifest["symbols"])
    evs_by = load_events_by_symbol()
    print(f"events: {sum(len(v) for v in evs_by.values()):,} across {len(evs_by)} symbols", flush=True)

    rec = defaultdict(lambda: [0, 0, []])   # (variant,mode,family,thrkey,split) -> [n_starts, detected, leads]
    prc = defaultdict(lambda: [0, 0])       # -> [n_events, n_hits]
    duty = defaultdict(lambda: [0, 0])      # (v,m,fam) -> [covered_bars, total_bars]
    rs_acc = defaultdict(lambda: [0, 0])    # (v,m,fam,thrkey,split) -> [n_runstarts, hits]
    base_acc = defaultdict(lambda: [0.0, 0])  # (thrkey,split) -> [sum, count]

    syms = sorted(evs_by.keys() | (cohort if WHICH == "cohort" else set()))
    for si, sym in enumerate(syms):
        bars = eng.load_cohort_15m(sym) if sym in cohort else eng.load_15m_dir(sym, eng.FULL)
        if len(bars) < 3000:
            continue
        c = np.array([b[1][3] for b in bars])
        h = np.array([b[1][1] for b in bars])
        n = len(bars)
        splits = np.where(np.arange(n) < n * 0.6, "dev",
                          np.where(np.arange(n) < n * 0.8, "val", "holdout")).astype(object)
        sym_evs = evs_by.get(sym, [])
        # run-starts per (variant, mode, family): first event after a >=96-bar gap
        per_fam = defaultdict(list)
        for e in sym_evs:
            per_fam[(e[0], e[1], e[2])].append(e)
        # per-(thr,split) unconditional baseline for this symbol
        base_frac = {}
        rs_prec = defaultdict(lambda: [0, 0])   # (v,m,fam,thrkey,split) -> [n, hits]
        for fk, evs in per_fam.items():
            evs_sorted = sorted(evs, key=lambda e: e[3])
            last = -10**9
            rs_bars = set()
            for e in evs_sorted:
                if e[3] - last > HZ24:
                    rs_bars.add(e[3])
                last = e[3]
            duty[fk][1] += n
            covered = np.zeros(n, dtype=bool)
            for e in evs_sorted:
                covered[e[3]:min(n, e[3] + HZ24 + 1)] = True
            duty[fk][0] += int(covered.sum())
            for e in evs_sorted:
                if e[3] not in rs_bars:
                    continue
                sp = e[4]
                for ti, tk in enumerate(THR_KEYS):
                    key = fk + (tk, sp)
                    rs_prec[key][0] += 1
                    if e[5][ti] is not None:
                        rs_prec[key][1] += 1
        for thr in THRS:
            hits_arr = None
            for k in range(1, HZ24 + 1):
                seg = np.zeros(n, dtype=bool)
                seg[: n - k] = h[k:] >= c[: n - k] * (1 + thr)
                hits_arr = seg if hits_arr is None else (hits_arr | seg)
            for sp in SPLITS:
                m_ = splits == sp
                if m_.sum():
                    base_frac[(str(thr), sp)] = float(hits_arr[m_].mean())
        # precision side (all events)
        for v, m, fam, bar, sp, hits in sym_evs:
            for ti, tk in enumerate(THR_KEYS):
                key = (v, m, fam, tk, sp)
                prc[key][0] += 1
                if hits[ti] is not None:
                    prc[key][1] += 1
        # recall side
        for ti, thr in enumerate(THRS):
            tk = THR_KEYS[ti]
            for start in move_starts(c, h, thr):
                sp = str(splits[start])
                lo, hi = start - LEAD, start
                for fk, evs in per_fam.items():
                    v, m, fam = fk
                    best = None
                    for e in evs:
                        b = e[3]
                        if lo <= b <= hi and (best is None or start - b < best):
                            best = start - b
                    if best is not None:
                        key = (v, m, fam, tk, sp)
                        rec[key][0] += 1
                        rec[key][1] += 1
                        rec[key][2].append(best)
        # run-start precision aggregation with this symbol's baselines
        for key, (nn, hh) in rs_prec.items():
            rs_acc[key][0] += nn
            rs_acc[key][1] += hh
        for (tk, sp), bf in base_frac.items():
            base_acc[(tk, sp)][0] += bf
            base_acc[(tk, sp)][1] += 1
        if (si + 1) % 100 == 0:
            print(f"eval {si+1}/{len(syms)}", flush=True)

    duty_out = {f"{v}|{m}|{fam}": round(cv / tv, 4) if tv else None
                for (v, m, fam), (cv, tv) in sorted(duty.items(), key=str)}
    rs_out = {}
    for key in sorted(rs_acc, key=str):
        v, m, fam, tk, sp = key
        nn, hh = rs_acc[key]
        bsum, bcnt = base_acc[(tk, sp)]
        base = bsum / bcnt if bcnt else 0.0
        p = hh / nn if nn else None
        rs_out["|".join(key)] = {"n": nn, "prec_rs": round(p, 4) if p is not None else None,
                                 "base": round(base, 4),
                                 "lift_rs": round(p / base, 3) if (p is not None and base > 0) else None}
    out = []
    for key in sorted(rec):
        v, m, fam, tk, sp = key
        ns, det, leads = rec[key]
        recall = det / ns if ns else None
        p0, hit = prc.get(key, [0, 0])
        prec = hit / p0 if p0 else None
        f1 = (2 * prec * recall / (prec + recall)) if (prec and recall) else 0.0
        out.append({"variant": v, "mode": m, "family": fam, "thr": tk, "split": sp,
                    "n_starts": ns, "detected": det,
                    "recall": round(recall, 4) if recall is not None else None,
                    "precision": round(prec, 4) if prec is not None else None,
                    "f1": round(f1, 4),
                    "median_lead_bars": round(float(np.median(leads)), 1) if leads else None})
    json.dump({"mode": WHICH, "duty_cycle": duty_out, "runstart_precision": rs_out,
               "rows": out}, open(OUT, "w"), indent=1)
    print(f"WROTE {OUT} rows={len(out)}")
    for r in out:
        if r["split"] == "val" and r["thr"] in ("0.05", "0.2") and r["n_starts"] >= 50:
            print(f"{r['variant']}|{r['mode']}|{r['family']:32s} thr={r['thr']} "
                  f"starts={r['n_starts']:6d} recall={r['recall']} prec={r['precision']} f1={r['f1']} lead={r['median_lead_bars']}")


if __name__ == "__main__":
    main()
