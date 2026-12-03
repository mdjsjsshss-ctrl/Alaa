#!/usr/bin/env python3
"""BLACK JOHN — Reference Engine v2 (canonical fidelity + full market).

Canonical corrections vs v1 (per Lean R3 / Canonical audit):
  * N1 QUIET_CROWDING_COMPRESSION requires positioning consensus (LSR long-heavy
    from daily metrics). Without positioning data N1 is NOT emitted as complete.
  * N2 requires real sell pressure (downPulse) whose price impact FAILED
    (pulse closes above the base) plus base retention + recovery.
  * CONT is recorded as a campaign VALIDITY state, not a predictive family.
  * F7 is never emitted (research-only, no independent rank authority).
  * No EXPIRED timeout (no methodological basis; not a Lean R3 state).
    Campaign end comes only from the failure package / reclaim rules.
  * Two evidence modes: FULL (taker-buy delta from klines, OI+LSR for the deep
    cohort) and PINE_COMPAT (only what TradingView Pine can compute: vol/range).
Evaluation: walk-forward folds, matched controls, per-threshold baselines,
Precision/Recall/F1/Lift/Lead/MFE/MAE. No lookahead anywhere.
"""
import csv
import datetime as dt
import glob
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, "data", "fullmarket", "klines_15m")
COH5 = os.path.join(ROOT, "data", "raw", "csv_5m")
MET = os.path.join(ROOT, "data", "raw", "csv_metrics")
MET2 = os.path.join(ROOT, "data", "fullmarket", "metrics")

TF15 = 900_000
BASE_N = 24
COOL_BARS = 10
CLUS_A, CLUS_B = 3, 12
SWING_AGE = 16
PIVOT_L = PIVOT_R = 5
BREAK_MARGIN_ATR = 0.10
RETAIN_TOL_ATR = 1.0
ACCEPT_N = 2
PREP_EXPIRY = 16
HZ = {"1h": 4, "24h": 96, "48h": 192, "72h": 288}
THRESHOLDS = [0.05, 0.10, 0.20, 0.30, 0.50]
LSR_WIN = 96
N2_REARM = 96  # R10.e: emit N2 only at family onset (sparse emission; 12-bar gap over-fired — 91% duty, lift ~baseline)


def load_15m_dir(sym, folder):
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, sym, f"{sym}-15m-*.csv"))):
        with open(p, newline="") as f:
            rdr = csv.reader(f)
            for r in rdr:
                if r and not r[0].strip().isdigit():
                    continue
                try:
                    rows.append((int(r[0]), (float(r[1]), float(r[2]), float(r[3]), float(r[4]),
                                             float(r[5]), float(r[7]), int(r[8]), float(r[9]))))
                except (ValueError, IndexError):
                    continue
    rows.sort(key=lambda x: x[0])
    out, seen = [], set()
    for r in rows:
        if r[0] in seen:
            continue
        seen.add(r[0])
        out.append(r)
    now_ms = dt.datetime.now(dt.timezone.utc).timestamp() * 1000
    if out and now_ms - out[-1][0] < TF15:
        out = out[:-1]
    return out


def load_cohort_15m(sym):
    rows = []
    for p in sorted(glob.glob(os.path.join(COH5, f"{sym}-5m-*.csv"))):
        with open(p, newline="") as f:
            for r in csv.reader(f):
                if r and not r[0].strip().isdigit():
                    continue
                try:
                    rows.append((int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]),
                                 float(r[5]), float(r[7]), int(r[8]), float(r[9])))
                except (ValueError, IndexError):
                    continue
    rows.sort(key=lambda x: x[0])
    agg = {}
    for t, o, h, l, c, v, q, n, tb in rows:
        b = t // TF15 * TF15
        d = agg.get(b)
        if d is None:
            agg[b] = [o, h, l, c, v, q, n, tb]
        else:
            d[1] = max(d[1], h)
            d[2] = min(d[2], l)
            d[3] = c
            d[4] += v
            d[5] += q
            d[6] += n
            d[7] += tb
    bars = sorted(agg.items())
    now_ms = dt.datetime.now(dt.timezone.utc).timestamp() * 1000
    if bars and now_ms - bars[-1][0] < TF15:
        bars = bars[:-1]
    return [(b, tuple(v)) for b, v in bars]


def _load_metric_series(symbols, col):
    out = {s: ([], []) for s in symbols}
    for folder in (MET, MET2):
        for sym in symbols:
            ts, vs = out[sym]
            for p in sorted(glob.glob(os.path.join(folder, f"{sym}-metrics-*.csv"))):
                try:
                    with open(p, newline="") as f:
                        for r in csv.reader(f):
                            if len(r) <= col or r[0] == "create_time":
                                continue
                            try:
                                t = int(dt.datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S")
                                        .replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
                                v = float(r[col])
                            except (ValueError, IndexError):
                                continue
                            ts.append(t)
                            vs.append(v)
                except Exception:
                    continue
            if len(ts) > 0:
                order = np.argsort(np.array(ts))
                out[sym] = (np.array(ts)[order], np.array(vs)[order])
    return out


def load_oi_daily(symbols):
    return _load_metric_series(symbols, 2)


def load_lsr_daily(symbols):
    return _load_metric_series(symbols, 6)


def rolling_median(a, n):
    if len(a) < n:
        return np.full(len(a), np.nan)
    from numpy.lib.stride_tricks import sliding_window_view
    w = sliding_window_view(a, n)[:-1]
    return np.concatenate([np.full(n, np.nan), np.median(w, axis=1)])


def atr14(h, l, c):
    n = len(c)
    tr = np.empty(n)
    tr[0] = h[0] - l[0]
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    out = np.empty(n)
    out[0] = tr[0]
    k = 1.0 / 14
    for i in range(1, n):
        out[i] = out[i - 1] + k * (tr[i] - out[i - 1])
    return out


def pivots(h, l):
    ph = np.full(len(h), np.nan)
    pl = np.full(len(l), np.nan)
    for i in range(PIVOT_L + PIVOT_R, len(h)):
        wh = h[i - PIVOT_R - PIVOT_L:i - PIVOT_R + PIVOT_R + 1]
        if h[i - PIVOT_R] == wh.max() and (wh == h[i - PIVOT_R]).sum() == 1:
            ph[i] = h[i - PIVOT_R]
        wl = l[i - PIVOT_R - PIVOT_L:i - PIVOT_R + PIVOT_R + 1]
        if l[i - PIVOT_R] == wl.min() and (wl == l[i - PIVOT_R]).sum() == 1:
            pl[i] = l[i - PIVOT_R]
    return ph, pl


def replay(sym, bars, oi, lsr, variant, mode="full"):
    """Causal replay. mode: 'full' | 'pine_compat'."""
    n = len(bars)
    t = np.array([b[0] for b in bars], dtype=np.int64)
    o = np.array([b[1][0] for b in bars])
    h = np.array([b[1][1] for b in bars])
    l = np.array([b[1][2] for b in bars])
    c = np.array([b[1][3] for b in bars])
    v = np.array([b[1][4] for b in bars])
    q = np.array([b[1][5] for b in bars])
    tr = np.array([b[1][6] for b in bars], dtype=float)
    tb = np.array([b[1][7] for b in bars])

    med_v = rolling_median(v, BASE_N)
    med_r = rolling_median(h - l, BASE_N)
    med_q = rolling_median(q, BASE_N)
    med_t = rolling_median(tr, BASE_N)
    a14 = atr14(h, l, c)
    ph, pl = pivots(h, l)
    rng = h - l
    with np.errstate(all="ignore"):
        volX = v / med_v
        rngX = rng / med_r
        quoteX = q / med_q
        tradesX = tr / med_t
        loc = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 0.5)

    valid = ~np.isnan(volX) & ~np.isnan(rngX) & (med_v > 0)
    if mode == "pine_compat":
        pulse = valid & (volX >= 2.0) & (rngX >= 1.5)
        upPulse = pulse & (c > o) & (loc >= 0.60) & (np.r_[False, c[1:] > c[:-1]])
        downPulse = pulse & (c < o) & (loc <= 0.40) & (np.r_[False, c[1:] < c[:-1]])
        buyDelta = sellDelta = np.zeros(n, dtype=bool)
    else:
        dims = (volX >= 2.0).astype(int) + (quoteX >= 2.0).astype(int) + (tradesX >= 2.0).astype(int)
        pulse = valid & ((volX >= 2.0) & (rngX >= 1.5) | ((volX >= 2.0) & (dims >= 2)))
        upPulse = pulse & (c > o) & (loc >= 0.60) & (np.r_[False, c[1:] > c[:-1]])
        downPulse = pulse & (c < o) & (loc <= 0.40) & (np.r_[False, c[1:] < c[:-1]])
        if tb.sum() > 0:
            delta = 2 * tb - v
            dmed = rolling_median(np.abs(delta), BASE_N)
            deltaStrong = ~np.isnan(dmed) & (np.abs(delta) > dmed)
            buyDelta = deltaStrong & (delta > 0)
            sellDelta = deltaStrong & (delta < 0)
        else:
            buyDelta = sellDelta = np.zeros(n, dtype=bool)

    oi_t = np.array(oi[0], dtype=np.int64) if oi and len(oi[0]) else np.zeros(0, dtype=np.int64)
    oi_v = np.array(oi[1]) if oi and len(oi[0]) else np.zeros(0)
    lsr_t = np.array(lsr[0], dtype=np.int64) if lsr and len(lsr[0]) else np.zeros(0, dtype=np.int64)
    lsr_v = np.array(lsr[1]) if lsr and len(lsr[0]) else np.zeros(0)

    from numpy.lib.stride_tricks import sliding_window_view
    w48 = sliding_window_view(h, 48).max(axis=1) - sliding_window_view(l, 48).min(axis=1)
    r48_hist = np.full(n, np.nan)
    for k in range(48, min(n, len(w48))):
        lo = max(0, k - 480)
        if k - lo >= 120:
            r48_hist[k + 47] = np.percentile(w48[lo:k], 35)

    events = []
    st = dict(episode=0, episodeStart=None, floor=None, cap=None, capMargin=None,
              original=None, firstTrigger=None, accepted=None, acceptedOnce=False,
              candCap=None, candFloor=None, candBar=None,
              burst=False, lastPulse=None, firstPulseBar=None, firstPulsePre=None, firstPulseLow=None,
              epochPre=None, epochLow=None, archPre=None, archLow=None, epoch=0,
              pendingBase=None, contCap=None, contKnown=None, contCrossed=None, contConsumed=None,
              contMargin=None, contState="NONE", secondary=0,
              lossBar=None, lossAnchor=None, lossAtr=None, failedReclaim=False, reclaimCount=0,
              acceptCount=0, cleanAccept=0, priceAccept=0, acceptConflicts=0,
              lastHigh=None, lastHighBar=None, lastLow=None, lastLowBar=None, prevLow=None,
              prevLowBar=None, lastRecovery=None, quietEpisode=False, n1_episode=None)

    def ev(bar, kind, level=None, family=None, evidence="PROXY", role="family"):
        events.append({"symbol": sym, "bar": int(bar), "t": int(t[bar]), "event": kind,
                       "family": family or kind, "level": level, "evidence": evidence,
                       "episode": st["episode"], "role": role})

    for i in range(BASE_N + 2, n - 1):
        ap = a14[i - 1]
        if not (ap > 0) or np.isnan(volX[i]):
            continue
        if not np.isnan(ph[i]) and (st["episodeStart"] is None or i - PIVOT_R >= st["episodeStart"]):
            st["lastHigh"], st["lastHighBar"] = ph[i], i - PIVOT_R
        if not np.isnan(pl[i]) and (st["episodeStart"] is None or i - PIVOT_R >= st["episodeStart"]):
            st["prevLow"], st["prevLowBar"] = st["lastLow"], st["lastLowBar"]
            st["lastLow"], st["lastLowBar"] = pl[i], i - PIVOT_R
        higherLow = (st["prevLow"] is not None and st["lastLow"] is not None and
                     st["prevLowBar"] is not None and st["lastLowBar"] > st["prevLowBar"] and
                     st["lastLow"] > st["prevLow"] + 0.1 * ap and i - st["lastLowBar"] <= SWING_AGE)
        live = st["firstTrigger"] is not None
        pu = bool(pulse[i])
        upu = bool(upPulse[i])
        dnu = bool(downPulse[i])

        if st["burst"] and st["lastPulse"] is not None and i - st["lastPulse"] >= COOL_BARS:
            st["burst"] = False
            if variant == "r10":
                st["archPre"], st["archLow"] = st["epochPre"], st["epochLow"]
                st["epochPre"] = st["epochLow"] = None
            st["firstPulseBar"] = st["firstPulsePre"] = st["firstPulseLow"] = None
        if not st["burst"] and st["firstPulseBar"] is not None and i - st["firstPulseBar"] >= CLUS_B:
            st["firstPulseBar"] = st["firstPulsePre"] = st["firstPulseLow"] = None
        if pu:
            st["lastPulse"] = i
            if not st["burst"] and st["firstPulseBar"] is None:
                st["firstPulseBar"], st["firstPulsePre"], st["firstPulseLow"] = i, c[i - 1], l[i]
        if not st["burst"] and st["firstPulseBar"] is not None:
            st["firstPulseLow"] = min(st["firstPulseLow"], l[i])
            ra = sum(1 for k in range(max(st["firstPulseBar"], i - CLUS_A + 1), i + 1) if pulse[k])
            rb = sum(1 for k in range(max(st["firstPulseBar"], i - CLUS_B + 1), i + 1) if pulse[k])
            if pu and (ra >= 2 or rb >= 3):
                st["epoch"] += 1
                st["epochPre"], st["epochLow"] = st["firstPulsePre"], st["firstPulseLow"]
                st["burst"] = True

        oiKnown = oiBuild = False
        oiRetain = False
        if mode == "full" and oi_v.size and oi_t[0] <= t[i] <= oi_t[-1]:
            idx = np.searchsorted(oi_t, t[i], side="right") - 1
            if idx >= 0:
                j = idx
                while j >= 0 and oi_t[j] > t[i] - 3600_000 * 25:
                    j -= 1
                if j >= 0 and oi_v[j] > 0:
                    pct = 100 * (oi_v[idx] / oi_v[j] - 1)
                    oiKnown = True
                    oiBuild = pct > 2.0
                    oiRetain = pct > -2.0  # R10.f: OI not materially declining over the observation window

        lsrLong = False
        posKnown = False
        if mode == "full" and lsr_v.size and lsr_t[0] <= t[i] <= lsr_t[-1]:
            idx = np.searchsorted(lsr_t, t[i], side="right") - 1
            if idx >= LSR_WIN // 4:
                hist = lsr_v[max(0, idx - LSR_WIN):idx]
                if len(hist) >= 10:
                    posKnown = True
                    lsrLong = lsr_v[idx] > np.median(hist) * 1.02

        if st["floor"] is None and not live and (variant == "r10" or st["lossBar"] is None):
            cf = st["lastLow"] if (st["lastLow"] is not None and i - st["lastLowBar"] <= SWING_AGE) else None
            cc = st["lastHigh"] if (st["lastHigh"] is not None and i - st["lastHighBar"] <= SWING_AGE
                                    and st["lastHigh"] > (cf or 0) and st["lastHigh"] >= c[i - 1]) else None
            if (st["candCap"] is None or st["candBar"] is None or i - st["candBar"] > PREP_EXPIRY) and cf and cc:
                st["candCap"], st["candFloor"], st["candBar"] = cc, cf, i

        quietRatio = (np.mean(v[max(0, i - 23):i + 1]) / np.mean(v[max(0, i - 95):i + 1])
                      if i >= 95 else np.nan)

        # N1 — COMPLETE form only: quiet + compression + higher lows + LONG-HEAVY
        # positioning consensus (crowding). Without positioning data: not emitted.
        n1_lane_open = (not live) if variant == "r9" else True
        r48 = float(np.max(h[max(0, i - 47):i + 1]) - np.min(l[max(0, i - 47):i + 1]))
        hist48 = r48_hist[i] if i < len(r48_hist) else np.nan
        n1 = (n1_lane_open and st["lossBar"] is None and posKnown and lsrLong and
              not np.isnan(quietRatio) and quietRatio < 0.9 and higherLow and
              not np.isnan(hist48) and r48 <= hist48)
        if n1 and st["n1_episode"] != st["episode"]:
            st["n1_episode"] = st["episode"]
            ev(i, "N1_QUIET_CROWDING_COMPRESSION", st["lastLow"], "N1", "DIRECT+PROXY")

        if (not live and st["episodeStart"] is not None and st["lossBar"] is None and
                i - max(x for x in (st["lastPulse"], st["episodeStart"]) if x is not None) > PREP_EXPIRY
                and not pu):
            st["episodeStart"] = None
            st["floor"] = st["cap"] = st["capMargin"] = None
            st["candCap"] = st["candFloor"] = st["candBar"] = None
        if st["episodeStart"] is None and (upu or dnu):
            st["episode"] += 1
            st["episodeStart"] = i
            st["original"] = st["candFloor"]
            st["quietEpisode"] = False

        refBase = None
        if live:
            refBase = st["accepted"] if st["accepted"] is not None else st["cap"]
        elif st["episodeStart"] is not None:
            refBase = st["floor"] if st["floor"] is not None else st.get("original")

        if variant == "r9":
            act = st["epochPre"] if st["epochPre"] is not None else st["firstPulsePre"]
            acl = st["epochLow"] if st["epochLow"] is not None else st["firstPulseLow"]
        else:
            act, acl = st["epochPre"], st["epochLow"]
            if act is None:
                act, acl = st["firstPulsePre"], st["firstPulseLow"]
        retained = (act is not None and acl is not None and
                    c[i] >= act - RETAIN_TOL_ATR * ap and l[i] >= acl - 0.25 * ap)
        baseHeld = refBase is not None and c[i] >= refBase - RETAIN_TOL_ATR * ap

        lostNow = refBase is not None and c[i] < refBase - RETAIN_TOL_ATR * ap
        wasLost = st["lossBar"] is not None
        if lostNow and not wasLost:
            st["lossAnchor"], st["lossAtr"], st["lossBar"] = refBase, ap, i
            st["failedReclaim"] = False
            st["reclaimCount"] = 0
            ev(i, "LOSS", st["lossAnchor"], "FAILURE", role="state")
        elif wasLost:
            st["reclaimCount"] = st["reclaimCount"] + 1 if c[i] >= st["lossAnchor"] + BREAK_MARGIN_ATR * st["lossAtr"] else 0
            if st["reclaimCount"] >= 2:
                ev(i, "LATE_RECLAIM" if st["failedReclaim"] else "RECLAIM", st["lossAnchor"], "F5", role="state")
                st["lossBar"] = st["lossAnchor"] = st["lossAtr"] = None
                st["failedReclaim"] = False
                st["lastRecovery"] = i
                st["acceptCount"] = st["priceAccept"] = st["cleanAccept"] = 0
                if not live:
                    st["floor"] = st["cap"] = st["capMargin"] = None
                    st["candFloor"] = min(l[i], st["lastLow"] or l[i])
                    st["candCap"] = st["lastHigh"]
                    st["candBar"] = i
            elif not st["failedReclaim"] and i - st["lossBar"] >= 3:
                st["failedReclaim"] = True
                ev(i, "RECLAIM_FAILED", st["lossAnchor"], "FAILURE", role="state")
            if (st["failedReclaim"] and i - st["lossBar"] >= 6 and
                    c[i] < st["lossAnchor"] - RETAIN_TOL_ATR * st["lossAtr"]):
                ev(i, "FAILURE", st["lossAnchor"], "FAILURE", role="state")
                st.update(episodeStart=None, floor=None, cap=None, capMargin=None, original=None,
                          firstTrigger=None, accepted=None, acceptedOnce=False, candCap=None,
                          candFloor=None, candBar=None, burst=False, lastPulse=None,
                          firstPulseBar=None, firstPulsePre=None, firstPulseLow=None,
                          epochPre=None, epochLow=None, archPre=None, archLow=None,
                          pendingBase=None, contCap=None, contKnown=None, contCrossed=None,
                          contConsumed=None, contState="NONE", secondary=0, lossBar=None,
                          lossAnchor=None, lossAtr=None, failedReclaim=False, reclaimCount=0,
                          acceptCount=0, cleanAccept=0, priceAccept=0, acceptConflicts=0,
                          lastRecovery=None, quietEpisode=False)
                continue

        blocked = (st["lossBar"] is not None) if variant == "r9" else False
        if not blocked:
            if not live:
                meaningful = (st["candCap"] is not None and st["candFloor"] is not None and
                              st["candCap"] - st["candFloor"] >= 1.0 * ap and
                              st["candCap"] - st["candFloor"] >= 3.0 * np.nanmedian(a14[max(0, i - 96):i + 1]))
                responseOK = c[i] >= c[i - 1] or higherLow
                buildProof = (st["episodeStart"] is not None and responseOK and
                              (retained or higherLow) and (bool(pulse[max(0, i - 48):i + 1].any())))
                pressureOK = (st["cap"] is not None and c[i] >= st["cap"] - 0.6 * ap and c[i] <= st["cap"] + 0.6 * ap)
                cm = st["capMargin"] if st["capMargin"] is not None else BREAK_MARGIN_ATR * ap
                crossed = st["cap"] is not None and c[i] > st["cap"] + cm
                crossed_prev = st["cap"] is not None and (c[i - 1] <= st["cap"] + cm or
                                                          (c[i - 1] > st["cap"] + cm and c[i - 2] <= st["cap"] + cm))
                breakFirst = (st["cap"] is not None and st["capMargin"] is not None and
                              crossed and crossed_prev and
                              (upu or (pulse[max(0, i - 3):i + 1].any() and loc[i] >= 0.65)) and baseHeld)
                if breakFirst:
                    if variant == "r10" and st["lossBar"] is not None:
                        st["lossBar"] = st["lossAnchor"] = st["lossAtr"] = None
                        st["failedReclaim"] = False
                    st["firstTrigger"] = i
                    st["pendingBase"] = st["cap"]
                    st["acceptCount"] = st["priceAccept"] = st["cleanAccept"] = 0
                    st["acceptedOnce"] = False
                    ev(i, "LIVE", st["cap"], "F1", "DIRECT" if (mode == "full" and buyDelta[i]) else "PROXY")
                elif pressureOK and retained:
                    if not any(e["event"] == "NEAR" and i - e["bar"] < 8 for e in events[-8:]):
                        ev(i, "NEAR", st["cap"], "F2")
                elif meaningful and buildProof:
                    st["floor"], st["cap"] = st["candFloor"], st["candCap"]
                    st["capMargin"] = BREAK_MARGIN_ATR * ap
                    ev(i, "ARMED", st["cap"], "F4")
            else:
                triggerLevel = st["accepted"] if st["accepted"] is not None else st["cap"]
                holdsBreak = (triggerLevel is not None and c[i] >= triggerLevel - BREAK_MARGIN_ATR * ap
                              and l[i] >= triggerLevel - RETAIN_TOL_ATR * ap)
                conflict = (oiKnown and oiBuild and c[i] < c[i - 1] and not baseHeld)
                if not st["acceptedOnce"]:
                    st["priceAccept"] = st["priceAccept"] + 1 if holdsBreak else 0
                    st["cleanAccept"] = st["cleanAccept"] + 1 if (holdsBreak and not conflict) else 0
                    st["acceptConflicts"] += 1 if conflict else 0
                    st["acceptCount"] = st["cleanAccept"]
                    if st["cleanAccept"] >= ACCEPT_N:
                        st["accepted"], st["acceptedOnce"] = st["cap"], True
                        ev(i, "ACCEPT", st["accepted"], "F1")
                else:
                    if st["contCap"] is not None and st["contCap"] <= st["accepted"]:
                        st["contCap"] = None
                        st["contConsumed"] = i
                        st["contState"] = "CONSUMED"
                    if (st["contCap"] is None and not np.isnan(ph[i]) and
                            i - PIVOT_R > st["firstTrigger"] and ph[i] > st["accepted"]):
                        st["contCap"], st["contKnown"] = ph[i], i
                        st["contMargin"] = BREAK_MARGIN_ATR * ap
                        st["contState"] = "ACTIVE"
                        st["contCrossed"] = None
                    cmm = st["contMargin"] if st["contMargin"] is not None else BREAK_MARGIN_ATR * ap
                    if st["contCap"] is not None and c[i] > st["contCap"] + cmm and st["contState"] == "ACTIVE":
                        st["contState"], st["contCrossed"] = "CROSSED_UNCONFIRMED", i
                    fresh = (st["contCap"] is not None and i > st["contKnown"] and
                             c[i] > st["contCap"] + cmm and c[i - 1] <= st["contCap"] + cmm)
                    held = (st["contCap"] is not None and st["contState"] == "CROSSED_UNCONFIRMED" and
                            c[i] > st["contCap"] + cmm)
                    if (fresh or held) and (upu or (pulse[max(0, i - 3):i + 1].any() and loc[i] >= 0.65)) and holdsBreak and not conflict:
                        st["secondary"] += 1
                        st["pendingBase"] = st["contCap"]
                        ev(i, "CONT", st["contCap"], "CONT_STATE", role="state")
                        st["contCap"] = None
                        st["contConsumed"] = i
                        st["contState"] = "CONSUMED"

        # N2 — complete form: real sell pressure (downPulse) whose price impact
        # FAILED (pulse closes above the base = absorption) + base retention + recovery.
        n2base = st["floor"] if st["floor"] is not None else (
            st["candFloor"] if st["candFloor"] is not None else
            (st["lastLow"] if (st["lastLow"] is not None and i - st["lastLowBar"] <= SWING_AGE) else None))
        n2_lane_open = (not live) if variant == "r9" else True
        if n2_lane_open and n2base is not None and st["lossBar"] is None:
            sells = [k for k in range(max(0, i - 8), i + 1) if downPulse[k]]
            if sells:
                k = sells[-1]
                impact_failed = c[k] >= n2base - 0.25 * ap
                recovered = c[i] >= n2base + 0.1 * ap or (upu and i > k)
                if (impact_failed and recovered and l[i] >= n2base - 0.25 * ap and
                        c[i] >= n2base - RETAIN_TOL_ATR * ap):
                    if not any(e["family"] == "N2" and i - e["bar"] < N2_REARM for e in events[-N2_REARM:]):
                        if mode == "full" and oiKnown and not oiRetain:
                            pass  # R10.f: OI declining into the absorption -> not a retention-supported N2
                        else:
                            ev(i, "N2_SELL_PRESSURE_ABSORPTION", n2base, "N2",
                               ("DIRECT+PROXY" if (mode == "full" and sellDelta[k]) else "PROXY") +
                               ("" if (mode != "full" and not oiKnown) else
                                ("+OI_RETAIN" if oiKnown else "")))

    return events, dict(t=t, c=c, h=h, l=l, n=n)


def event_rows(sym, events, arr, splits, wf_folds):
    t, c, h, l, n = arr["t"], arr["c"], arr["h"], arr["l"], arr["n"]
    rows = []
    for e in events:
        i = e["bar"]
        out = {"symbol": sym, "event": e["event"], "family": e["family"], "role": e.get("role", "family"),
               "evidence": e["evidence"], "t": e["t"], "bar": i,
               "split": str(splits[i]), "wf_fold": int(wf_folds[i])}
        for thr in THRESHOLDS:
            hit_t = None
            for k in range(1, HZ["24h"] + 1):
                if i + k < n and h[i + k] >= c[i] * (1 + thr):
                    hit_t = k
                    break
            out[f"hit_{thr}"] = hit_t
        seg = h[i + 1:i + 1 + HZ["24h"]]
        segl = l[i + 1:i + 1 + HZ["24h"]]
        out["mfe24"] = float(seg.max() / c[i] - 1) if seg.size else None
        out["mae24"] = float(segl.min() / c[i] - 1) if segl.size else None
        rows.append(out)
    return rows


def compute_baselines(arr, splits, wf_folds):
    h, c, n = arr["h"], arr["c"], arr["n"]
    base = {}
    for thr in THRESHOLDS:
        hits = np.zeros(n, dtype=bool)
        for k in range(1, HZ["24h"] + 1):
            if k < n:
                hits[:-k] |= h[k:] >= c[:-k] * (1 + thr)
        for sp in ("dev", "val", "holdout"):
            m = splits == sp
            base[f"{thr}_{sp}"] = float(hits[m].mean()) if m.sum() else 0.0
        for f in np.unique(wf_folds):
            m = wf_folds == f
            base[f"{thr}_wf{f}"] = float(hits[m].mean()) if m.sum() else 0.0
    return base


def match_controls(arr, event_bars, rng, k=1):
    h, l, c, n = arr["h"], arr["l"], arr["c"], arr["n"]
    a = atr14(h, l, c)
    atrpct = a / c
    used = np.zeros(n, dtype=bool)
    for b in event_bars:
        used[max(0, b - HZ["72h"]):min(n, b + HZ["72h"] + 1)] = True
    candidates = np.where(~used)[0]
    if candidates.size == 0:
        return []
    cand_feat = atrpct[candidates]
    controls = []
    for b in event_bars:
        idxs = rng.integers(0, candidates.size, size=32)
        best = idxs[np.argmin(np.abs(cand_feat[idxs] - atrpct[b]))]
        controls.append(int(candidates[best]))
    return controls


def process_symbol(args):
    sym, which = args
    rng = np.random.default_rng(abs(hash(sym)) % (2**32))
    manifest = json.load(open(os.path.join(ROOT, "data", "manifest.json")))
    cohort = set(manifest["symbols"])
    bars = load_cohort_15m(sym) if sym in cohort else load_15m_dir(sym, FULL)
    if len(bars) < 3000:
        return [], {sym: "short"}
    n = len(bars)
    splits = np.where(np.arange(n) < n * 0.6, "dev",
                      np.where(np.arange(n) < n * 0.8, "val", "holdout")).astype(object)
    wf_folds = np.minimum((np.arange(n) // (n // 5)), 4).astype(int)
    oi = load_oi_daily([sym]).get(sym, ([], []))
    lsr = load_lsr_daily([sym]).get(sym, ([], []))
    modes = ("full", "pine_compat") if sym not in cohort else ("full",)
    rows = []
    counts = {}
    for variant in (("r9", "r10") if which == "cohort" else ("r10",)):
        for mode in modes:
            evs, arr = replay(sym, bars, oi, lsr, variant, mode)
            erows = event_rows(sym, evs, arr, splits, wf_folds)
            base = compute_baselines(arr, splits, wf_folds)
            ctrl_bars = match_controls(arr, [e["bar"] for e in evs if e["role"] != "state"], rng)
            fake_events = [{"symbol": sym, "bar": b, "t": int(arr["t"][b]), "event": "CONTROL",
                            "family": "CONTROL", "role": "control", "evidence": "MATCHED",
                            "episode": -1} for b in ctrl_bars]
            erows.extend(event_rows(sym, fake_events, arr, splits, wf_folds))
            for r in erows:
                r["variant"] = variant
                r["mode"] = mode
                for kk, vv in base.items():
                    r[f"base_{kk}"] = vv
            rows.extend(erows)
            counts[f"{sym}|{variant}|{mode}"] = len([e for e in evs if e["role"] != "state"])
    return rows, counts


def main():
    from multiprocessing import Pool
    which = sys.argv[1] if len(sys.argv) > 1 else "cohort"
    manifest = json.load(open(os.path.join(ROOT, "data", "manifest.json")))
    cohort = set(manifest["symbols"])
    syms = json.load(open("/tmp/all_symbols.json")) if which == "full" else list(cohort)
    tasks = [(s, which) for s in syms]
    outp = os.path.join(ROOT, "data", f"engine_v2_events_{which}.jsonl")
    counts = {}
    total_rows = 0
    with open(outp, "w") as f, Pool(min(6, os.cpu_count() or 4)) as pool:
        for i, (rows, cnt) in enumerate(pool.imap_unordered(process_symbol, tasks)):
            for r in rows:
                f.write(json.dumps(r) + "\n")
            total_rows += len(rows)
            counts.update(cnt)
            if (i + 1) % 50 == 0:
                print(f"replayed {i+1}/{len(syms)}", flush=True)
    json.dump(counts, open(os.path.join(ROOT, "data", f"engine_v2_counts_{which}.json"), "w"), indent=1)
    print(f"DONE symbols={len(syms)} rows={total_rows} -> {outp}", flush=True)


if __name__ == "__main__":
    main()
