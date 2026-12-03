#!/usr/bin/env python3
"""BLACK JOHN — metrics v2: Precision/Lift/Lead/MFE/MAE per family with
walk-forward folds, matched-control comparison, and pre-registered
definitions (fixed before final evaluation):

  * Precision@thr: P(+thr within 24h | event).
  * Lift: precision / unconditional baseline (same split/fold).
  * Control lift: precision / precision of ATR%-matched control bars.
  * Walk-forward: 5 forward folds over the year; lift must hold per fold.
"""
import json
import os
from collections import defaultdict

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
WHICH = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "cohort"
EV = os.path.join(ROOT, "data", f"engine_v2_events_{WHICH}.jsonl")
OUT = os.path.join(ROOT, "data", f"engine_v2_metrics_{WHICH}.json")

THRS = ["0.05", "0.1", "0.2", "0.3", "0.5"]
SPLITS = ("dev", "val", "holdout")


def load_rows():
    rows = []
    with open(EV) as f:
        for line in f:
            rows.append(json.loads(line))
    return rows


def prec(sub, thr):
    hits = [r[f"hit_{thr}"] for r in sub if r[f"hit_{thr}"] is not None]
    return len(hits) / len(sub) if sub else None, hits


def base_of(sub, thr, sp):
    return float(np.mean([r[f"base_{thr}_{sp}"] for r in sub])) if sub else 0.0


def summarize(rows):
    fams = defaultdict(list)
    ctrls = defaultdict(list)
    for r in rows:
        if r["event"] == "CONTROL":
            ctrls[(r["variant"], r["mode"], r["symbol"])].append(r)
        else:
            fams[(r["variant"], r["mode"], r["event"], r.get("role", "family"))].append(r)

    out = {}
    for (v, m, fam, role), rs in fams.items():
        g = {"variant": v, "mode": m, "event": fam, "role": role, "splits": {}, "wf": {}}
        for sp in SPLITS:
            sub = [r for r in rs if r["split"] == sp]
            d = {"n": len(sub)}
            if sub:
                d["mfe24"] = round(float(np.median([r["mfe24"] for r in sub if r["mfe24"] is not None])), 4)
                d["mae24"] = round(float(np.median([r["mae24"] for r in sub if r["mae24"] is not None])), 4)
            for thr in THRS:
                p, hits = prec(sub, thr)
                b = base_of(sub, thr, sp)
                d[f"prec_{thr}"] = round(p, 4) if p is not None else None
                d[f"lift_{thr}"] = round(p / b, 3) if (p is not None and b > 0) else None
                d[f"lead_{thr}"] = round(float(np.median(hits)), 1) if hits else None
                # matched-control precision for same symbol set
                csyms = defaultdict(list)
                for r in sub:
                    csyms[r["symbol"]].append(r)
                cn = cp = 0
                for s, srows in csyms.items():
                    csub = ctrls.get((v, m, s), [])
                    csub = [r for r in csub if r["split"] == sp]
                    pcc, _ = prec(csub, thr)
                    if pcc is not None:
                        cn += 1
                        cp += pcc
                d[f"ctrl_prec_{thr}"] = round(cp / cn, 4) if cn else None
                p_ = d[f"prec_{thr}"]
                d[f"ctrl_lift_{thr}"] = round(p_ / (cp / cn), 3) if (cn and p_ is not None and cp / cn > 0) else None
            g["splits"][sp] = d
        for f in range(5):
            sub = [r for r in rs if r["wf_fold"] == f]
            if not sub:
                continue
            d = {"n": len(sub)}
            for thr in THRS:
                p, _ = prec(sub, thr)
                # fold baselines live in base_{thr}_wf{f}
                b = float(np.mean([r[f"base_{thr}_wf{f}"] for r in sub]))
                d[f"prec_{thr}"] = round(p, 4) if p is not None else None
                d[f"lift_{thr}"] = round(p / b, 3) if (p is not None and b > 0) else None
            g["wf"][f] = d
        out[f"{v}|{m}|{fam}"] = g
    return out


def permutation_lift(rows, key_fields=("variant", "mode", "event"), thr="0.05", n_perm=500):
    """Permutation test: shuffle event labels among event+control bars (same symbols),
    p = fraction of permuted precision >= observed."""
    rng = np.random.default_rng(7)
    groups = defaultdict(list)
    for r in rows:
        if r["split"] != "val":
            continue
        groups[(r["variant"], r["mode"], r["symbol"])].append(r)
    pvals = {}
    for (v, m, fam), _ in []:
        pass
    fam_groups = defaultdict(list)
    for r in rows:
        if r["split"] == "val" and r["event"] != "CONTROL":
            fam_groups[(r["variant"], r["mode"], r["event"])].append(r)
    # build pooled event+control bar sets per (variant, mode, symbol)
    pools = defaultdict(list)
    for r in rows:
        if r["split"] == "val":
            pools[(r["variant"], r["mode"], r["symbol"])].append(r)
    for key, evrows in fam_groups.items():
        obs, hits = prec(evrows, thr)
        if obs is None:
            continue
        count_ge = 0
        trials = 0
        for _ in range(n_perm):
            samp = []
            for s in {r["symbol"] for r in evrows}:
                pool = pools.get((key[0], key[1], s))
                if not pool:
                    continue
                k = len([r for r in evrows if r["symbol"] == s])
                idx = rng.integers(0, len(pool), size=k)
                samp.extend(pool[i] for i in idx)
            if not samp:
                continue
            p2, _ = prec(samp, thr)
            trials += 1
            if p2 is not None and p2 >= obs:
                count_ge += 1
        pvals["|".join(key)] = {"obs_prec": round(obs, 4), "p": round(count_ge / trials, 4) if trials else None}
    return pvals


def main():
    rows = load_rows()
    metrics = summarize(rows)
    pvals = permutation_lift(rows)
    json.dump({"metrics": metrics, "permutation_p_val": pvals}, open(OUT, "w"), indent=1)
    print(f"groups={len(metrics)} perm_tests={len(pvals)}")
    for key in sorted(metrics):
        g = metrics[key]
        if g["role"] == "state":
            continue
        d = g["splits"]["val"]
        w = g["wf"]
        wf5 = [w[f].get("lift_0.05") for f in sorted(w) if f in w]
        pv = pvals.get(key, {}).get("p")
        print(f"{key:46s} n_val={d['n']:5d} p5={d.get('prec_0.05')} lift5={d.get('lift_0.05')} "
              f"ctrl5={d.get('ctrl_lift_0.05')} p20={d.get('prec_0.2')} lift20={d.get('lift_0.2')} "
              f"mfe={d.get('mfe24')} mae={d.get('mae24')} p={pv} wf5={wf5}")


if __name__ == "__main__":
    main()
