#!/usr/bin/env python3
"""sw0_waves.py -- SW0.1: market-defined crash waves (D15) + descriptive WAVE_GATE dots.

D15(t) = median over coins (exclude index/stable, coin needs close at t and t-15) of
         close[t]/close[t-15] - 1, computed from res1109 1m closes (ts = bar START, UTC ms;
         verified against Aerospike key +07 on 3 examples).
Hot minute: D15 <= q0.5% of D15 over the previous 90 days (recomputed hourly, 7-day warm-up)
            AND D15 <= -1.0%.
Wave: consecutive hot minutes, silence gap <= 15 min. Depth = min D15 in wave.
Q1..Q5 = quintiles of depth over all DEV waves (Q1 shallowest, Q5 deepest).
WAVE_GATE dots (descriptive): m(t)=max r of a1 valid non-full candidates;
            hot if m >= q99.9% over previous 90d (hourly, 7d warm-up), gap <=15'.
Outputs: out/waves.parquet, out/waves_wg.parquet, tmp/d15.npz, tmp/waves.npz
Reads res1109 only for months <= 2024-06 and asserts every ts < CUT.
"""
import datetime as dt
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wg0_lib as L  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
KL = "/home/ubuntu/claude_master/res1109/r1_s1/kl"
UD = dt.timezone.utc
H, D = 3600000, 86400000
GAP = 15
ENTRY_CUT = int(dt.datetime(2024, 6, 16, 16, 59, tzinfo=UD).timestamp() * 1000)  # 23:59 +07
STABLE = {"USDT", "USDC", "BUSD", "TUSD", "DAI", "USDP", "FDUSD", "USTC", "USDD", "GUSD"}
INDEX = {"BTCDOM", "DEFI"}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.waves")


def months():
    out = []
    y, m = 2021, 12
    while (y, m) <= (2024, 6):
        out.append((y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def keep_sym(s):
    b = s[:-4] if s.endswith("USDT") else s
    return b not in STABLE and b not in INDEX


def month_bounds(y, m):
    a = int(dt.datetime(y, m, 1, tzinfo=UD).timestamp() * 1000)
    if m == 12:
        b = int(dt.datetime(y + 1, 1, 1, tzinfo=UD).timestamp() * 1000)
    else:
        b = int(dt.datetime(y, m + 1, 1, tzinfo=UD).timestamp() * 1000)
    return a, b


def build_d15():
    prev_tail = None
    TS, D15, NC = [], [], []
    for (y, m) in months():
        f = "%s/kline1m-%04d-%02d.parquet" % (KL, y, m)
        t = pd.read_parquet(f, columns=["ts", "sym", "close"])
        t = t[(t["ts"] < L.CUT) & (t["ts"] < month_bounds(y, m)[1])]
        t = t[t["sym"].map(keep_sym)]
        t = t[t["close"] > 0]
        piv = t.pivot(index="ts", columns="sym", values="close").astype(np.float32)
        a, b = month_bounds(y, m)
        idx = np.arange(a, b, 60000, dtype=np.int64)
        piv = piv.reindex(idx)
        if prev_tail is not None:
            comb = pd.concat([prev_tail, piv])
            comb = comb[~comb.index.duplicated(keep="last")].sort_index()
        else:
            comb = piv
        ratio = comb / comb.shift(GAP) - 1.0
        d15 = ratio.median(axis=1, skipna=True).astype(np.float32)
        ncov = ratio.notna().sum(axis=1).astype(np.int16)
        cur = (comb.index >= a) & (comb.index < b)
        TS.append(comb.index.to_numpy(np.int64)[cur])
        D15.append(d15.to_numpy(np.float32)[cur])
        NC.append(ncov.to_numpy(np.int16)[cur])
        new_tail = piv.iloc[-GAP:].copy()
        log.info("%04d-%02d rows %d cov_med %d d15_med %.4f min %.4f", y, m, len(idx),
                 int(np.median(NC[-1])), float(np.nanmedian(D15[-1])), float(np.nanmin(D15[-1])))
        prev_tail = new_tail
        del t, piv, comb, ratio, d15, ncov, new_tail
    ts = np.concatenate(TS)
    assert np.all(np.diff(ts) > 0)
    assert ts.max() < L.CUT
    d15 = np.concatenate(D15)
    nc = np.concatenate(NC)
    np.savez(WS + "/tmp/d15.npz", ts=ts, d15=d15, n_cov=nc)
    return ts, d15, nc


def hourly_q_causal(vals, ts, q=0.005, days=90, warm_days=7):
    """Threshold per hour computed from strictly earlier [h-90d, h); q-quantile."""
    h0 = int(ts[0] // H) * H
    h1 = int(ts[-1] // H) * H
    thr = np.full((h1 - h0) // H + 1, np.nan, np.float64)
    first = int(ts[0])
    W = days * D
    k = 0
    n = len(ts)
    for i, hh in enumerate(range(h0, h1 + 1, H)):
        if hh - first < warm_days * D:
            continue
        lo = int(np.searchsorted(ts, hh - W, "left"))
        hi = int(np.searchsorted(ts, hh, "left"))
        if hi - lo < 100:
            continue
        x = vals[lo:hi]
        x = x[np.isfinite(x)]
        if len(x) < 100:
            continue
        kk = int(np.floor(q * (len(x) - 1)))
        thr[i] = np.partition(x, kk)[kk]
    return thr, h0


def hot_mask(ts, vals, thr, h0, extra=None):
    hh = ((ts - h0) // H).astype(np.int64)
    hh = np.clip(hh, 0, len(thr) - 1)
    t = thr[hh]
    ok = np.isfinite(t) & np.isfinite(vals) & (vals <= t)
    if extra is not None:
        ok &= extra(vals)
    return ok


def waves_from_hot(ts, hot):
    idx = np.nonzero(hot)[0]
    out = []
    if len(idx) == 0:
        return out
    gaps = np.diff(idx)
    newd = np.concatenate([[True], gaps * 60000 > GAP * 60000])
    did = np.cumsum(newd) - 1
    order = np.argsort(did, kind="stable")
    idx_s = idx[order]
    did_s = did[order]
    starts = np.searchsorted(did_s, np.arange(did_s[-1] + 1), "left")
    ends = np.append(starts[1:], len(idx_s)) - 1
    for d in range(len(starts)):
        ii = idx_s[starts[d]:ends[d] + 1]
        out.append((int(ts[ii[0]]), int(ts[ii[-1]]), int(len(ii))))
    return out


def main():
    ts, d15, nc = build_d15()
    thr, h0 = hourly_q_causal(d15, ts, q=0.005, days=90, warm_days=7)
    log.info("D15 hourly thr: hours %d nonnan %d", len(thr), int(np.isfinite(thr).sum()))
    hot = hot_mask(ts, d15, thr, h0, extra=lambda v: v <= -0.01)
    log.info("hot minutes %d (%.4f%%)", int(hot.sum()), 100 * hot.mean())
    wv = waves_from_hot(ts, hot)
    log.info("D15 waves %d", len(wv))
    rows = []
    for i, (s, e, nh) in enumerate(wv):
        mask = (ts >= s) & (ts <= e)
        dep = float(np.nanmin(d15[mask]))
        rows.append(dict(id=i, start=s, end=e, depth=dep, n_hot=nh, span_min=int((e - s) // 60000)))
    w = pd.DataFrame(rows)
    dep = w["depth"].to_numpy(float)
    qs = np.quantile(dep, [0.2, 0.4, 0.6, 0.8])
    # depth co nhieu gia tri trung (nhieu dot chi cham -1.0%) => chia theo thu hang (stable, id):
    # sau khi sap xep tang dan (sau nhat truoc), 20% sau nhat = Q5 ... 20% nong nhat = Q1.
    ordd = np.lexsort((w["id"].to_numpy(), dep))     # primary dep, tie id
    rank = np.empty(len(dep), int)
    rank[ordd] = np.arange(len(dep))
    qbin = np.minimum(4, (rank * 5) // len(dep))       # 0 = sau nhat
    bac = np.array(["Q5", "Q4", "Q3", "Q2", "Q1"])[qbin]
    w["bac"] = bac
    loc = pd.to_datetime(w["start"] + L.TZ, unit="ms")
    w["year"] = loc.dt.year.astype(int)
    w["start_local"] = loc.dt.strftime("%Y-%m-%d %H:%M")
    w["end_local"] = pd.to_datetime(w["end"] + L.TZ, unit="ms").dt.strftime("%Y-%m-%d %H:%M")
    w["period"] = np.where(w["year"] == 2021, "2021H2", np.where(w["year"] == 2024, "2024H1",
                       w["year"].astype(str)))
    w = w[w["start"] <= ENTRY_CUT].reset_index(drop=True)
    w["id"] = np.arange(len(w))
    w.to_parquet(WS + "/out/waves.parquet", index=False, compression="snappy")
    np.savez(WS + "/tmp/waves.npz", start=w["start"].to_numpy(np.int64), end=w["end"].to_numpy(np.int64),
             depth=w["depth"].to_numpy(float), n_hot=w["n_hot"].to_numpy(int),
             qs=qs, thr=thr, h0=h0, hot=hot)
    log.info("waves kept (entry<=%d): %d; by bac %s; by period %s", ENTRY_CUT, len(w),
             w["bac"].value_counts().sort_index().to_dict(), w["period"].value_counts().to_dict())

    # descriptive WAVE_GATE m dots (a1)
    g = np.load(WS + "/tmp/gate_A1_all.npz")
    gts = g["ts"].astype(np.int64)
    m = g["m"].astype(np.float64)
    mm = np.where(np.isfinite(m), m, np.nan)
    thr_w, h0w = hourly_q_causal(mm, gts, q=0.999, days=90, warm_days=7)
    hotw = hot_mask(gts, mm, thr_w, h0w)
    wgw = waves_from_hot(gts, hotw)
    wg = pd.DataFrame([dict(id=i, start=s, end=e, n_hot=nh) for i, (s, e, nh) in enumerate(wgw)])
    wg = wg[wg["start"] <= ENTRY_CUT].reset_index(drop=True)
    wg["id"] = np.arange(len(wg))
    # overlap with D15 waves
    ov = 0
    for s, e in zip(w["start"], w["end"]):
        if len(wg) and ((wg["start"] <= e) & (wg["end"] >= s)).any():
            ov += 1
    wg["period"] = np.where(pd.to_datetime(wg["start"] + L.TZ, unit="ms").dt.year == 2021, "2021H2",
                            np.where(pd.to_datetime(wg["start"] + L.TZ, unit="ms").dt.year == 2024, "2024H1",
                                     pd.to_datetime(wg["start"] + L.TZ, unit="ms").dt.year.astype(str)))
    wg.to_parquet(WS + "/out/waves_wg.parquet", index=False, compression="snappy")
    log.info("WAVE_GATE waves %d; D15 waves overlapping any WG wave: %d/%d", len(wg), ov, len(w))
    with open(WS + "/out/waves_summary.json", "w") as f:
        json.dump(dict(n_waves=len(w), bac=w["bac"].value_counts().sort_index().to_dict(),
                       period=w["period"].value_counts().sort_index().to_dict(),
                       depth_quintiles=[float(x) for x in qs],
                       n_wg=len(wg), n_overlap=int(ov)), f, indent=1)


if __name__ == "__main__":
    main()
