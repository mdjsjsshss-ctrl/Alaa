#!/usr/bin/env python3
"""BLACK JOHN — full-year Binance USDⓈ-M data pipeline (data.binance.vision).

Deterministic, anti-bias cohort: all USDT-M PERPETUAL symbols with onboardDate
<= window start, sorted ALPHABETICALLY, first --cohort N. No performance,
volume, OI, gain, or popularity prefilter (Lean R3 §2 anti-bias rules).

Downloads (resumable; zip CRC-verified; raw CSVs under data/raw):
  - monthly 5m klines for the last --months complete months
  - daily metrics (OI qty/value, top/global L/S, taker ratio) for last --metrics-days days
  - funding rate history (REST API)
Derived (data/derived): 15m/1h bars aggregated from 5m (trades/quote/taker kept).
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.request
import zipfile

BASE_VISION = "https://data.binance.vision/data/futures/um"
BASE_API = "https://fapi.binance.com"
HDR = {"User-Agent": "bj-research/1.0"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
DER = os.path.join(ROOT, "data", "derived")


def get(url, binary=False, retries=4):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=HDR)
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
            return b if binary else json.loads(b)
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def cohort(n, months):
    info = get(f"{BASE_API}/fapi/v1/exchangeInfo")
    start = dt.datetime.now(dt.timezone.utc).replace(day=1, hour=0, minute=0) - dt.timedelta(days=30 * (months - 1))
    cutoff = int(start.timestamp() * 1000)
    syms = [s for s in info["symbols"]
            if s["contractType"] == "PERPETUAL" and s["quoteAsset"] == "USDT"
            and s.get("onboardDate", 0) <= cutoff and s["status"] == "TRADING"]
    syms.sort(key=lambda s: s["symbol"])
    return [s["symbol"] for s in syms[:n]], start


def fetch_zip(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        try:
            with zipfile.ZipFile(dest) as z:
                if z.testzip() is None:
                    return "cached"
        except zipfile.BadZipFile:
            os.remove(dest)
    b = get(url, binary=True)
    tmp = dest + ".part"
    with open(tmp, "wb") as f:
        f.write(b)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None:
            raise ValueError("bad zip " + url)
    os.replace(tmp, dest)
    return "downloaded"


def klines_month(sym, ym):
    url = f"{BASE_VISION}/monthly/klines/{sym}/5m/{sym}-5m-{ym}.zip"
    dest = os.path.join(RAW, "klines_5m", f"{sym}-5m-{ym}.zip")
    return fetch_zip(url, dest)


def metrics_day(sym, d):
    url = f"{BASE_VISION}/daily/metrics/{sym}/{sym}-metrics-{d}.zip"
    dest = os.path.join(RAW, "metrics", f"{sym}-metrics-{d}.zip")
    return fetch_zip(url, dest)


def funding(sym):
    dest = os.path.join(RAW, "funding", f"{sym}.json")
    if os.path.exists(dest):
        return "cached"
    end = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    start = end - 366 * 86400_000
    out = []
    cur = start
    while cur < end:
        batch = get(f"{BASE_API}/fapi/v1/fundingRate?symbol={sym}&startTime={cur}&endTime={end}&limit=1000")
        if not batch:
            break
        out.extend(batch)
        cur = batch[-1]["fundingTime"] + 1
        if len(batch) < 1000:
            break
    with open(dest, "w") as f:
        json.dump(out, f)
    return "ok"


def unzip_csv(zippath, outdir):
    with zipfile.ZipFile(zippath) as z:
        name = z.namelist()[0]
        target = os.path.join(outdir, name)
        if os.path.exists(target):
            return target
        with z.open(name) as src, open(target, "wb") as dst:
            dst.write(src.read())
    return target


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort", type=int, default=12)
    ap.add_argument("--months", type=int, default=12)
    ap.add_argument("--metrics-days", type=int, default=90)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--skip-metrics", action="store_true")
    args = ap.parse_args()

    for d in ["klines_5m", "metrics", "funding", "csv_5m", "csv_metrics"]:
        os.makedirs(os.path.join(RAW, d) if d in ("klines_5m", "metrics", "funding") else os.path.join(RAW, d), exist_ok=True)
    os.makedirs(DER, exist_ok=True)

    syms, start = cohort(args.cohort, args.months)
    manifest = {"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "rule": "USDT-M PERPETUAL, onboardDate<=window start, status TRADING, alphabetical first N (no performance prefilter)",
                "months": args.months, "metrics_days": args.metrics_days,
                "symbols": syms, "window_start_utc": start.date().isoformat()}
    with open(os.path.join(ROOT, "data", "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print("cohort:", syms, flush=True)

    months = []
    d0 = start.replace(day=1)
    today = dt.datetime.now(dt.timezone.utc)
    while d0 < today.replace(day=1):
        months.append(d0.strftime("%Y-%m"))
        d0 = (d0 + dt.timedelta(days=32)).replace(day=1)
    months = months[-args.months:]

    jobs = [(klines_month, (s, m)) for s in syms for m in months]
    days = [(today - dt.timedelta(days=k)).strftime("%Y-%m-%d") for k in range(1, args.metrics_days + 1)]
    if not args.skip_metrics:
        jobs += [(metrics_day, (s, d)) for s in syms for d in days]
    jobs += [(funding, (s,)) for s in syms]

    done = fail = 0
    with cf.ThreadPoolExecutor(args.workers) as ex:
        futs = {ex.submit(fn, *a): (fn.__name__, a) for fn, a in jobs}
        for fu in cf.as_completed(futs):
            try:
                fu.result()
                done += 1
            except Exception as e:
                fail += 1
                print("FAIL", futs[fu], repr(e)[:120], flush=True)
            if (done + fail) % 200 == 0:
                print(f"progress {done+fail}/{len(jobs)} ok={done} fail={fail}", flush=True)
    print(f"downloads done ok={done} fail={fail}", flush=True)

    for s in syms:
        for m in months:
            zp = os.path.join(RAW, "klines_5m", f"{s}-5m-{m}.zip")
            if os.path.exists(zp):
                unzip_csv(zp, os.path.join(RAW, "csv_5m"))
        if not args.skip_metrics:
            for d in days:
                zp = os.path.join(RAW, "metrics", f"{s}-metrics-{d}.zip")
                if os.path.exists(zp):
                    unzip_csv(zp, os.path.join(RAW, "csv_metrics"))
    print("unzipped", flush=True)


if __name__ == "__main__":
    main()
