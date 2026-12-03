#!/usr/bin/env python3
"""BLACK JOHN — Reference causal replay engine (Lean R3 governed, 15m closed).

Replays the market candle-by-candle with NO lookahead: every feature at bar i
uses only closed bars <= i. Two semantics variants are replayed:
  r9  = R9.1 behavior (open LOSS blocks promotion; retention may use a stale
        epoch anchor that outranks the newer pending pulse anchor)
  r10 = R10 behavior (LOSS lane independent; only ACTIVE epoch anchors count)

Families follow Lean R3 §8 (F1..F6) + N1/N2; OI paths follow §7 with
INSUFFICIENT_DATA when metrics are absent. Evidence classes are explicit.
"""
import csv
import datetime as dt
import glob
import json
import math
import os
import statistics
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "csv_5m")
MET = os.path.join(ROOT, "data", "raw", "csv_metrics")

TF5 = 300_000
TF15 = 900_000
BASE_N = 24
COOL_BARS = 10
CLUS_A, CLUS_B = 3, 12
SWING_AGE = 16          # 240min on 15m
PIVOT_L = PIVOT_R = 5
BREAK_MARGIN_ATR = 0.10
RETAIN_TOL_ATR = 1.0
ACCEPT_N = 2
PREP_EXPIRY = 16
LIQ6H = 24

HZ = {"1h": 4, "4h": 16, "12h": 48, "24h": 96, "48h": 192, "72h": 288}
THRESHOLDS = [0.05, 0.10, 0.20, 0.30, 0.50]


def load_5m(sym):
    rows = []
    for p in sorted(glob.glob(os.path.join(RAW, f"{sym}-5m-*.csv"))):
        with open(p, newline="") as f:
            rdr = csv.reader(f)
            for r in rdr:
                if r and not r[0].strip().isdigit():
                    continue  # header row in newer files
                try:
                    rows.append((int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]),
                                 float(r[5]), float(r[7]), int(r[8]), float(r[9])))
                except (ValueError, IndexError):
                    continue
    rows.sort(key=lambda x: x[0])
    return rows


def agg_15(rows):
    """Aggregate 5m -> 15m closed buckets (drops incomplete tail)."""
    out = {}
    for t, o, h, l, c, v, q, n, tb in rows:
        b = t // TF15 * TF15
        d = out.get(b)
        if d is None:
            out[b] = [o, h, l, c, v, q, n, tb]
        else:
            d[1] = max(d[1], h)
            d[2] = min(d[2], l)
            d[3] = c
            d[4] += v
            d[5] += q
            d[6] += n
            d[7] += tb
    bars = sorted(out.items())
    if bars and (dt.datetime.now(dt.timezone.utc).timestamp() * 1000) - bars[-1][0] < TF15:
        bars = bars[:-1]
    return bars


def load_oi(sym):
    """Daily metrics -> epoch-ms OI quantity series (available window only; header row skipped)."""
    pts = {}
    for p in sorted(glob.glob(os.path.join(MET, f"{sym}-metrics-*.csv"))):
        try:
            with open(p, newline="") as f:
                rdr = csv.reader(f)
                for r in rdr:
                    if len(r) < 3:
                        continue
                    try:
                        ts = dt.datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S").replace(
                            tzinfo=dt.timezone.utc).timestamp() * 1000
                    except ValueError:
                        continue
                    pts[int(ts)] = float(r[2])  # sum_open_interest (quantity, primary per §3)
        except Exception:
            continue
    return pts


def rolling_median(a, n):
    if len(a) < n:
        return np.full(len(a), np.nan)
    from numpy.lib.stride_tricks import sliding_window_view
    w = sliding_window_view(a, n)[:-1]  # window k ends at k+n-1: excludes current bar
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
        w = h[i - PIVOT_R - PIVOT_L:i - PIVOT_R + PIVOT_R + 1]
        if h[i - PIVOT_R] == w.max() and (w == h[i - PIVOT_R]).sum() == 1:
            ph[i] = h[i - PIVOT_R]
        w = l[i - PIVOT_R - PIVOT_L:i - PIVOT_R + PIVOT_R + 1]
        if l[i - PIVOT_R] == w.min() and (w == l[i - PIVOT_R]).sum() == 1:
            pl[i] = l[i - PIVOT_R]
    return ph, pl


def replay(sym, bars, oi, variant):
    """Causal replay. Returns (events list, per-bar state arrays)."""
    n = len(bars)
    t = np.array([b[0] for b in bars], dtype=np.int64)
    o = np.array([b[1][0] for b in bars])
    h = np.array([b[1][1] for b in bars])
    l = np.array([b[1][2] for b in bars])
    c = np.array([b[1][3] for b in bars])
    v = np.array([b[1][4] for b in bars])
    q = np.array([b[1][5] for b in bars])
    tr = np.array([b[1][6] for b in bars], dtype=float)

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

    # Execution pulse: >=2 relative execution dimensions (Lean R3 §6); core = vol+rng.
    valid = ~np.isnan(volX) & ~np.isnan(rngX) & (med_v > 0)
    pulse_core = valid & (volX >= 2.0) & (rngX >= 1.5)
    dims = (volX >= 2.0).astype(int) + (quoteX >= 2.0).astype(int) + (tradesX >= 2.0).astype(int)
    pulse_lean = valid & ((volX >= 2.0) & (rngX >= 1.5) | ((volX >= 2.0) & (dims >= 2)))
    upP = pulse_lean & (c > o) & (loc >= 0.60) & (np.r_[False, c[1:] > c[:-1]])
    dnP = pulse_lean & (c < o) & (loc <= 0.40) & (np.r_[False, c[1:] < c[:-1]])
    upPulse = upP
    downPulse = dnP
    pulse = pulse_lean

    # OI series aligned to bar time (INSUFFICIENT where absent)
    oi_t = np.array(sorted(oi.keys()), dtype=np.int64) if oi else np.zeros(0, dtype=np.int64)
    oi_v = np.array([oi[x] for x in oi_t]) if oi else np.zeros(0)
    oi_med = statistics.median(oi_v) if len(oi_v) > 50 else None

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
              pendingBase=None, contCap=None, contKnown=None, contCrossed=None, contConsumed=None, contMargin=None,
              contState="NONE", secondary=0,
              lossBar=None, lossAnchor=None, lossAtr=None, failedReclaim=False, reclaimCount=0,
              acceptCount=0, cleanAccept=0, priceAccept=0, acceptConflicts=0,
              lastHigh=None, lastHighBar=None, lastLow=None, lastLowBar=None, prevLow=None, prevLowBar=None,
              lastRecovery=None, archived=False, quietEpisode=False, lastProcessed=-1)
    LIVE_PENDING_EXPIRY = 96  # 24h on 15m: unaccepted campaign expires, reopens discovery

    def ev(bar, kind, level=None, family=None, evidence="PROXY"):
        events.append({"symbol": sym, "bar": int(bar), "t": int(t[bar]),
                       "event": kind, "family": family or kind, "level": level,
                       "evidence": evidence, "episode": st["episode"]})

    for i in range(BASE_N + 2, n - 1):
        ap = a14[i - 1]
        if not (ap > 0) or np.isnan(volX[i]):
            continue
        # confirmed pivots
        if not np.isnan(ph[i]) and (st["episodeStart"] is None or i - PIVOT_R >= st["episodeStart"]):
            st["lastHigh"], st["lastHighBar"] = ph[i], i - PIVOT_R
        if not np.isnan(pl[i]) and (st["episodeStart"] is None or i - PIVOT_R >= st["episodeStart"]):
            st["prevLow"], st["prevLowBar"] = st["lastLow"], st["lastLowBar"]
            st["lastLow"], st["lastLowBar"] = pl[i], i - PIVOT_R
        higherLow = (st["prevLow"] is not None and st["lastLow"] is not None and
                     st["prevLowBar"] is not None and
                     st["lastLowBar"] > st["prevLowBar"] and
                     st["lastLow"] > st["prevLow"] + 0.1 * ap and i - st["lastLowBar"] <= SWING_AGE)
        live = st["firstTrigger"] is not None
        pu = bool(pulse[i])
        upu = bool(upPulse[i])
        dnu = bool(downPulse[i])

        # epoch cooling (R10 semantics: archive active anchors)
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

        # OI evidence (INSUFFICIENT when absent — never directional alone)
        oiKnown = False
        oiBuild = oiDelever = False
        if oi_v.size and oi_t[0] <= t[i] <= oi_t[-1]:
            idx = np.searchsorted(oi_t, t[i], side="right") - 1
            if idx >= 0:
                cur = oi_v[idx]
                j = idx
                while j >= 0 and oi_t[j] > t[i] - 3600_000:
                    j -= 1
                if j >= 0 and oi_v[j] > 0:
                    pct = 100 * (cur / oi_v[j] - 1)
                    noise = max(0.5, 0.02 * 100)
                    oiKnown = True
                    oiBuild = pct > noise
                    oiDelever = pct < -noise
        if oiKnown and oiBuild and upu:
            pass  # OI never directional alone; recorded as path context below

        # candidate box (independent of LOSS in r10)
        if st["floor"] is None and not live and (variant == "r10" or st["lossBar"] is None):
            cf = st["lastLow"] if (st["lastLow"] is not None and i - st["lastLowBar"] <= SWING_AGE) else None
            cc = st["lastHigh"] if (st["lastHigh"] is not None and i - st["lastHighBar"] <= SWING_AGE
                                    and st["lastHigh"] > (cf or 0) and st["lastHigh"] >= c[i - 1]) else None
            if (st["candCap"] is None or st["candBar"] is None or i - st["candBar"] > PREP_EXPIRY) and cf and cc:
                st["candCap"], st["candFloor"], st["candBar"] = cc, cf, i

        quietRatio = (np.mean(v[max(0, i - 23):i + 1]) / np.mean(v[max(0, i - 95):i + 1])
                      if i >= 95 else np.nan)
        # N1 QUIET_CROWDING_COMPRESSION (evidence-class limited without positioning).
        # r10: independent discovery lane — observed even while a campaign is live.
        # r9: blocked by the live campaign (LOSS-monopoly analog).
        r48 = float(np.max(h[max(0, i - 47):i + 1]) - np.min(l[max(0, i - 47):i + 1]))
        hist48 = r48_hist[i] if i < len(r48_hist) else np.nan
        n1_lane_open = (not live) if variant == "r9" else True
        n1 = (n1_lane_open and st["lossBar"] is None and not np.isnan(quietRatio) and quietRatio < 0.9
              and higherLow and not np.isnan(hist48) and r48 <= hist48)
        if n1 and not any(e["family"] == "N1" and e["episode"] == st["episode"] for e in events[-40:]):
            ev(i, "N1_QUIET_CROWDING_COMPRESSION", st["lastLow"], "N1",
               "INSUFFICIENT_DATA_POSITIONING" if not oiKnown else "PROXY")

        if (not live and st["episodeStart"] is not None and st["lossBar"] is None and
                i - max(x for x in (st["lastPulse"], st["episodeStart"]) if x is not None) > PREP_EXPIRY
                and not pu):
            st["episodeStart"] = None
            st["floor"] = st["cap"] = st["capMargin"] = None
            st["candCap"] = st["candFloor"] = st["candBar"] = None
        # episode start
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

        # retention: ACTIVE anchors only in r10; r9 prefers stale epoch anchors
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

        # LOSS transaction (frozen anchor)
        lostNow = refBase is not None and c[i] < refBase - RETAIN_TOL_ATR * ap
        wasLost = st["lossBar"] is not None
        if lostNow and not wasLost:
            st["lossAnchor"], st["lossAtr"], st["lossBar"] = refBase, ap, i
            st["failedReclaim"] = False
            st["reclaimCount"] = 0
            ev(i, "LOSS", st["lossAnchor"], "FAILURE")
        elif wasLost:
            st["reclaimCount"] = st["reclaimCount"] + 1 if c[i] >= st["lossAnchor"] + BREAK_MARGIN_ATR * st["lossAtr"] else 0
            if st["reclaimCount"] >= 2:
                ev(i, "LATE_RECLAIM" if st["failedReclaim"] else "RECLAIM", st["lossAnchor"], "F5")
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
                ev(i, "RECLAIM_FAILED", st["lossAnchor"], "FAILURE")
            if (st["failedReclaim"] and i - st["lossBar"] >= 6 and
                    c[i] < st["lossAnchor"] - RETAIN_TOL_ATR * st["lossAtr"]):
                ev(i, "FAILURE", st["lossAnchor"], "FAILURE")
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

        # campaign lifecycle: a LIVE campaign that never confirms acceptance expires
        # and reopens the discovery lane (prevents permanent firstTrigger residency)
        if live and not st["acceptedOnce"] and i - st["firstTrigger"] > LIVE_PENDING_EXPIRY:
            ev(i, "EXPIRED", st["cap"], "LIFECYCLE")
            st.update(firstTrigger=None, pendingBase=None, accepted=None, acceptedOnce=False,
                      acceptCount=0, priceAccept=0, cleanAccept=0, acceptConflicts=0)
            live = False

        # promotion — r9 blocks while LOSS open; r10 independent (R10.4)
        blocked = (st["lossBar"] is not None) if variant == "r9" else False
        if not blocked:
            if not live:
                meaningful = (st["candCap"] is not None and st["candFloor"] is not None and
                              st["candCap"] - st["candFloor"] >= 1.0 * ap and
                              st["candCap"] - st["candFloor"] >= 3.0 * np.nanmedian(a14[max(0, i - 96):i + 1]))
                responseOK = c[i] >= c[i - 1] or higherLow
                buildProof = (st["episodeStart"] is not None and responseOK and
                              (retained or higherLow) and (bool(pulse_lean[max(0, i - 48):i + 1].any())))
                pressureOK = (st["cap"] is not None and c[i] >= st["cap"] - 0.6 * ap and c[i] <= st["cap"] + 0.6 * ap)
                cm = st["capMargin"] if st["capMargin"] is not None else BREAK_MARGIN_ATR * ap
                crossed = st["cap"] is not None and c[i] > st["cap"] + cm
                crossed_prev = st["cap"] is not None and (c[i - 1] <= st["cap"] + cm or (c[i - 1] > st["cap"] + cm and c[i - 2] <= st["cap"] + cm))
                breakFirst = (st["cap"] is not None and st["capMargin"] is not None and
                              crossed and crossed_prev and
                              (upu or (pulse_lean[max(0, i - 3):i + 1].any() and loc[i] >= 0.65)) and baseHeld)
                if breakFirst:
                    if variant == "r10" and st["lossBar"] is not None:
                        st["lossBar"] = st["lossAnchor"] = st["lossAtr"] = None
                        st["failedReclaim"] = False
                    st["firstTrigger"] = i
                    st["pendingBase"] = st["cap"]
                    st["acceptCount"] = st["priceAccept"] = st["cleanAccept"] = 0
                    st["acceptedOnce"] = False
                    ev(i, "LIVE", st["cap"], "F1", "DIRECT" if pulse_core[i] else "PROXY")
                elif pressureOK and retained:
                    ev(i, "NEAR", st["cap"], "F2") if not any(
                        e["event"] == "NEAR" and i - e["bar"] < 8 for e in events[-8:]) else None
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
                    if (fresh or held) and (upu or (pulse_lean[max(0, i - 3):i + 1].any() and loc[i] >= 0.65)) and holdsBreak and not conflict:
                        st["secondary"] += 1
                        st["pendingBase"] = st["contCap"]
                        ev(i, "CONT", st["contCap"], "F1")
                        st["contCap"] = None
                        st["contConsumed"] = i
                        st["contState"] = "CONSUMED"

        # N2 HIGHER_BASE_SELL_PRESSURE_ABSORPTION (independent observation in r10)
        n2base = st["floor"] if st["floor"] is not None else (st["candFloor"] if st["candFloor"] is not None else (st["lastLow"] if (st["lastLow"] is not None and i - st["lastLowBar"] <= SWING_AGE) else None))
        n2_lane_open = (not live) if variant == "r9" else True
        if (n2_lane_open and n2base is not None and st["lossBar"] is None and
                any(downPulse[k] for k in range(max(0, i - 8), i + 1)) and
                l[i] >= n2base - 0.25 * ap and c[i] >= n2base - RETAIN_TOL_ATR * ap and
                (upu or c[i] > c[i - 1])):
            if not any(e["family"] == "N2" and i - e["bar"] < 12 for e in events[-12:]):
                ev(i, "N2_SELL_PRESSURE_ABSORPTION", n2base, "N2",
                   "PROXY" if not oiKnown else "PROXY+OI_CONTEXT")

    return events, dict(t=t, c=c, h=h, l=l, n=n)


def evaluate(sym, events, arr, splits):
    """Forward-return evaluation with NO lookahead: outcomes use only bars AFTER the event."""
    t, c, h, l, n = arr["t"], arr["c"], arr["h"], arr["l"], arr["n"]
    all_hits = {thr: np.zeros(n, dtype=bool) for thr in THRESHOLDS}
    for thr in THRESHOLDS:
        # unconditional per-bar baseline: does +thr occur within 24h AFTER this bar?
        hh = h
        for k in range(1, HZ["24h"] + 1):
            if k < n:
                all_hits[thr][:-k] |= hh[k:] >= c[:-k] * (1 + thr)
    fam_done = set()
    rows = []
    for e in events:
        i = e["bar"]
        lifecycle = e["event"] in ("LOSS", "RECLAIM", "LATE_RECLAIM", "RECLAIM_FAILED", "EXPIRED")
        if lifecycle:
            rows.append({"symbol": sym, "event": e["event"], "family": e["family"], "evidence": e["evidence"],
                         "t": e["t"], "split": splits[i], "bar": i, "mfe24": None, "mae24": None})
            continue
        if e["event"] not in ("ARMED", "NEAR", "LIVE", "ACCEPT", "CONT") and e["family"] not in ("N1", "N2"):
            continue
        key = (e["family"], e["episode"])
        if e["event"] in ("ARMED", "NEAR") or e["family"] in ("N1", "N2"):
            if key in fam_done:
                continue
            fam_done.add(key)
        split = splits[i]
        out = {"symbol": sym, "event": e["event"], "family": e["family"], "evidence": e["evidence"],
               "t": e["t"], "split": split, "bar": i}
        for thr in THRESHOLDS:
            hit_t = None
            for k in range(1, HZ["24h"] + 1):
                if i + k < n and h[i + k] >= c[i] * (1 + thr):
                    hit_t = k
                    break
            out[f"hit20_{thr}"] = hit_t
        mfe = (np.max(h[i + 1:i + 1 + HZ["24h"]]) / c[i] - 1) if i + 1 + HZ["24h"] <= n else (np.max(h[i + 1:]) / c[i] - 1)
        mae = (np.min(l[i + 1:i + 1 + HZ["24h"]]) / c[i] - 1) if i + 1 + HZ["24h"] <= n else (np.min(l[i + 1:]) / c[i] - 1)
        out["mfe24"] = float(mfe)
        out["mae24"] = float(mae)
        rows.append(out)
    base = {}
    for thr in THRESHOLDS:
        for sp in ("dev", "val", "holdout"):
            m = splits == sp
            base[(thr, sp)] = float(all_hits[thr][m].mean()) if m.sum() else 0.0
    return rows, base


def main():
    manifest = json.load(open(os.path.join(ROOT, "data", "manifest.json")))
    syms = manifest["symbols"]
    all_rows = []
    per_variant_events = {"r9": 0, "r10": 0}
    for sym in syms:
        try:
            rows5 = load_5m(sym)
        except Exception as e:
            print("load fail", sym, e)
            continue
        bars = agg_15(rows5)
        if len(bars) < 3000:
            print("skip (short history)", sym, len(bars))
            continue
        oi = load_oi(sym)
        n = len(bars)
        splits = np.where(np.arange(n) < n * 0.6, "dev",
                          np.where(np.arange(n) < n * 0.8, "val", "holdout"))
        for variant in ("r9", "r10"):
            evs, arr = replay(sym, bars, oi, variant)
            per_variant_events[variant] += len([e for e in evs if e["event"] == "LIVE"])
            rows, base = evaluate(sym, evs, arr, splits)
            for r in rows:
                r["variant"] = variant
                for thr in THRESHOLDS:
                    r[f"baseline_{thr}_dev"] = base[(thr, "dev")]
                    r[f"baseline_{thr}_val"] = base[(thr, "val")]
                    r[f"baseline_{thr}_holdout"] = base[(thr, "holdout")]
            all_rows.extend(rows)
            print(f"{sym} {variant}: bars={n} events={len(evs)} live={len([e for e in evs if e['event']=='LIVE'])}", flush=True)
    with open(os.path.join(ROOT, "data", "replay_events.jsonl"), "w") as f:
        for r in all_rows:
            f.write(json.dumps(r) + "\n")
    print("TOTAL LIVE r9 =", per_variant_events["r9"], " r10 =", per_variant_events["r10"])
    json.dump(per_variant_events, open(os.path.join(ROOT, "data", "variant_summary.json"), "w"))


if __name__ == "__main__":
    main()
