#!/usr/bin/env python3
"""BLACK JOHN — metrics aggregation over data/replay_events.jsonl.

Produces per (variant, event, family, split, symbol-aggregate) metrics:
  n, precision@thr (hit within 24h), lift vs unconditional baseline,
  median lead time (bars to +thr), median MFE/MAE (24h).
Also a walk-forward-style consistency check across the three time splits.
Writes data/metrics_summary.json.
"""
import json
import os
import statistics
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTS = os.path.join(ROOT, "data", "replay_events.jsonl")
OUT = os.path.join(ROOT, "data", "metrics_summary.json")

SPLITS = ("dev", "val", "holdout")
THR_LIST = ["0.05", "0.1", "0.2", "0.3", "0.5"]


def load():
    rows = []
    with open(EVENTS) as f:
        for line in f:
            rows.append(json.loads(line))
    return rows


def agg(rows):
    out = {}
    groups = defaultdict(list)
    for r in rows:
        if r.get("mfe24") is None:
            continue  # lifecycle row
        groups[(r["variant"], r["event"])].append(r)
    for (variant, event), rs in groups.items():
        fam = event.split("_")[0] if event.startswith(("N1", "N2")) else event
        g = {"variant": variant, "event": event, "family": fam, "splits": {}}
        for sp in SPLITS:
            sub = [r for r in rs if r["split"] == sp]
            d = {"n": len(sub)}
            if sub:
                d["mfe24_median"] = round(statistics.median(r["mfe24"] for r in sub), 4)
                d["mae24_median"] = round(statistics.median(r["mae24"] for r in sub), 4)
            for thr in THR_LIST:
                key = f"hit20_{thr}"
                hits = [r[key] for r in sub if r.get(key) is not None]
                base = statistics.mean(r.get(f"baseline_{thr}_{sp}", 0.0) for r in sub) if sub else 0.0
                prec = len(hits) / len(sub) if sub else 0.0
                d[f"precision_{thr}"] = round(prec, 4)
                d[f"lift_{thr}"] = round(prec / base, 3) if base > 0 else None
                d[f"lead_median_{thr}"] = round(statistics.median(hits), 1) if hits else None
            g["splits"][sp] = d
        out[f"{variant}|{event}"] = g
    return out


def consistency(out):
    """Flag families whose lift direction flips between dev and holdout (instability)."""
    flags = []
    for key, g in out.items():
        dev, hold = g["splits"]["dev"], g["splits"]["holdout"]
        for thr in THR_LIST:
            ld, lh = dev.get(f"lift_{thr}"), hold.get(f"lift_{thr}")
            if ld is not None and lh is not None and dev["n"] >= 20 and hold["n"] >= 20:
                if (ld > 1) != (lh > 1):
                    flags.append({"group": key, "thr": thr, "lift_dev": ld, "lift_holdout": lh})
    return flags


def main():
    rows = load()
    summary = {
        "total_rows": len(rows),
        "groups": agg(rows),
        "lift_flip_flags": None,
    }
    sig = {k: v for k, v in summary["groups"].items() if v["family"] not in
           ("LOSS", "RECLAIM", "LATE_RECLAIM", "RECLAIM_FAILED", "EXPIRED")}
    summary["groups"] = sig
    summary["lift_flip_flags"] = consistency(sig)
    with open(OUT, "w") as f:
        json.dump(summary, f, indent=1)

    print(f"rows={len(rows)} groups={len(sig)}")
    hdr = f"{'group':34s} {'split':8s} {'n':>5s} {'p@5%':>6s} {'lift5':>6s} {'p@20%':>6s} {'lift20':>7s} {'lead20':>7s} {'mfe':>7s} {'mae':>7s}"
    print(hdr)
    for key in sorted(sig):
        g = sig[key]
        for sp in SPLITS:
            d = g["splits"][sp]
            print(f"{key:34s} {sp:8s} {d['n']:5d} "
                  f"{d.get('precision_0.05', 0):6.3f} {str(d.get('lift_0.05')):>6s} "
                  f"{d.get('precision_0.2', 0):6.3f} {str(d.get('lift_0.2')):>7s} "
                  f"{str(d.get('lead_median_0.2')):>7s} "
                  f"{d.get('mfe24_median', 0):7.3f} {d.get('mae24_median', 0):7.3f}")
    print("lift flips dev↔holdout:", len(summary["lift_flip_flags"]))


if __name__ == "__main__":
    main()
