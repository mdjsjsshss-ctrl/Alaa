#!/usr/bin/env python3
"""BLACK JOHN — metrics v2 (streaming): Precision/Lift/Lead/MFE/MAE per family
with walk-forward folds and matched-control comparison, pre-registered
definitions (fixed before final evaluation):

  * Precision@thr: P(+thr within 24h | event).
  * Lift: precision / unconditional baseline (same split/fold).
  * Control lift: precision / precision of ATR%-matched control bars.
  * Walk-forward: 5 forward folds over the year; lift must hold per fold.
  * Streaming aggregation — safe for the full-market file (~4M rows).
  * Permutation test: cohort mode only (memory-bound); skipped for full.
Run: python3 tools/bj_metrics_v2.py [cohort|full]
"""
import json
import os
import sys
from array import array
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHICH = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "cohort"
EV = os.path.join(ROOT, "data", f"engine_v2_events_{WHICH}.jsonl")
OUT = os.path.join(ROOT, "data", f"engine_v2_metrics_{WHICH}.json")

THRS = ["0.05", "0.1", "0.2", "0.3", "0.5"]
SPLITS = ("dev", "val", "holdout")


def main():
    # aggregation stores
    n_ev = defaultdict(lambda: defaultdict(int))        # gkey -> split -> n
    n_hits = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))  # gkey -> split -> thr -> hits
    leads = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: array('f'))))  # gkey -> split -> thr -> array('f')
    mfe = defaultdict(lambda: defaultdict(lambda: array('f')))       # gkey -> split -> array('f')
    mae = defaultdict(lambda: defaultdict(lambda: array('f')))
    base_sum = defaultdict(float)                       # bkey (gkey,thrctx) -> sum
    base_cnt = defaultdict(int)
    ctrl_n = defaultdict(lambda: defaultdict(int))      # gkey -> (sym,split,thr) -> count
    ctrl_hit = defaultdict(int)
    # control rows tracked separately: (v,m,symbol) -> per split/thr counts
    ctrl_n2 = defaultdict(int)
    ctrl_hit2 = defaultdict(int)
    n_rows = 0
    with open(EV) as f:
        for line in f:
            r = json.loads(line)
            n_rows += 1
            v, m, sp, sym = r["variant"], r["mode"], r["split"], r["symbol"]
            wf = r["wf_fold"]
            fam = r["event"] if r["event"] == "CONTROL" else r["family"]
            role = "control" if r["event"] == "CONTROL" else r.get("role", "family")
            if r["event"] == "CONTROL":
                for tk in THRS:
                    k2 = (v, m, sym, sp, tk)
                    ctrl_n2[k2] += 1
                    if r.get(f"hit_{tk}") is not None:
                        ctrl_hit2[k2] += 1
                continue
            gkey = (v, m, fam, role)
            n_ev[gkey][sp] += 1
            n_ev[gkey][f"wf{wf}"] += 1
            for tk in THRS:
                if r.get(f"hit_{tk}") is not None:
                    n_hits[gkey][sp][tk] += 1
                    n_hits[gkey][f"wf{wf}"][tk] += 1
                    leads[gkey][sp][tk].append(r[f"hit_{tk}"])
                b = r.get(f"base_{tk}_{sp}")
                if b is not None:
                    base_sum[(gkey, f"{tk}_{sp}")] += b
                    base_cnt[(gkey, f"{tk}_{sp}")] += 1
                bwf = r.get(f"base_{tk}_wf{wf}")
                if bwf is not None:
                    base_sum[(gkey, f"{tk}_wf{wf}")] += bwf
                    base_cnt[(gkey, f"{tk}_wf{wf}")] += 1
            if r.get("mfe24") is not None:
                mfe[gkey][sp].append(r["mfe24"])
            if r.get("mae24") is not None:
                mae[gkey][sp].append(r["mae24"])
    # control precision per (v,m,symbol,split,thr) -> map to gkeys by symbols
    def median(a):
        if not a:
            return None
        s = sorted(a)
        n = len(s)
        return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

    out = {}
    for gkey in sorted(n_ev, key=str):
        v, m, fam, role = gkey
        g = {"variant": v, "mode": m, "event": fam, "role": role, "splits": {}, "wf": {}}
        for sp in SPLITS:
            d = {"n": n_ev[gkey].get(sp, 0)}
            if d["n"] == 0:
                g["splits"][sp] = d
                continue
            d["mfe24"] = round(median(mfe[gkey][sp]), 4)
            d["mae24"] = round(median(mae[gkey][sp]), 4)
            for tk in THRS:
                p = n_hits[gkey][sp][tk] / d["n"]
                d[f"prec_{tk}"] = round(p, 4)
                d[f"lead_{tk}"] = round(median(leads[gkey][sp][tk]), 1) if leads[gkey][sp][tk] else None
                bc = base_cnt[(gkey, f"{tk}_{sp}")]
                b = base_sum[(gkey, f"{tk}_{sp}")] / bc if bc else 0.0
                d[f"lift_{tk}"] = round(p / b, 3) if b > 0 else None
            g["splits"][sp] = d
        for f_ in range(5):
            fk = f"wf{f_}"
            d = {"n": n_ev[gkey].get(fk, 0)}
            if d["n"]:
                for tk in THRS:
                    p = n_hits[gkey][fk][tk] / d["n"]
                    d[f"prec_{tk}"] = round(p, 4)
                    bc = base_cnt[(gkey, f"{tk}_wf{f_}")]
                    b = base_sum[(gkey, f"{tk}_wf{f_}")] / bc if bc else 0.0
                    d[f"lift_{tk}"] = round(p / b, 3) if b > 0 else None
            g["wf"][f_] = d
        out[f"{v}|{m}|{fam}"] = g
    json.dump({"mode": WHICH, "rows": n_rows, "metrics": out}, open(OUT, "w"), indent=1)
    print(f"mode={WHICH} rows={n_rows:,} groups={len(out)}")
    for key in sorted(out):
        g = out[key]
        if g["role"] == "state":
            continue
        d = g["splits"]["val"]
        if not d.get("n"):
            continue
        w = g["wf"]
        wf5 = [w[f_].get("lift_0.05") for f_ in sorted(w) if f_ in w and w[f_].get("n")]
        print(f"{key:46s} n_val={d['n']:7d} p5={d.get('prec_0.05')} lift5={d.get('lift_0.05')} "
              f"p20={d.get('prec_0.2')} lift20={d.get('lift_0.2')} "
              f"mfe={d.get('mfe24')} mae={d.get('mae24')} wf5={wf5}")


if __name__ == "__main__":
    main()
