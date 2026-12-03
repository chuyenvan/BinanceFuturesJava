#!/usr/bin/env python3
"""sw0_roi.py -- P0.2 vs P0.3 cluster ROI, S-b/S-c/S-d, P0.4 ledger order, bootstrap by wave/day.

Outputs: out/roi.json, out/p04.json
"""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wg0_lib as L  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
M = 60000
D = 86400000
CUT = 1719792000000
SEED = 20261203
REPS = 2000
ENTRY_CUT = 1718557140000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.roi")


def cluster_roi(df):
    ok = df[df["ok"]].copy()
    g = ok.groupby("wave").agg(roi=("roi", "mean"), n=("roi", "size"),
                               period=("period", "first"), bac=("bac", "first")).reset_index()
    return g


def boot_mean(vals, reps=REPS, seed=SEED):
    vals = np.asarray(vals, float)
    vals = vals[np.isfinite(vals)]
    if len(vals) == 0:
        return dict(n=0, mean=None, ci=[None, None])
    rng = np.random.default_rng(seed)
    est = np.empty(reps)
    n = len(vals)
    for i in range(reps):
        est[i] = vals[rng.integers(0, n, n)].mean()
    return dict(n=int(n), mean=float(vals.mean()),
                ci=[float(np.percentile(est, 5)), float(np.percentile(est, 95))],
                p_gt0=float((est > 0).mean()))


def boot_by_day(df, val="ret", reps=REPS, seed=SEED):
    d = df.dropna(subset=[val]).copy()
    if len(d) == 0:
        return dict(n=0, mean=None, ci=[None, None])
    d["day"] = ((d["t"] + L.TZ) // D).astype(np.int64)
    days = np.array(sorted(d["day"].unique()))
    byday = {k: g[val].to_numpy(float) for k, g in d.groupby("day")}
    rng = np.random.default_rng(seed)
    est = np.empty(reps)
    for i in range(reps):
        pick = rng.choice(days, size=len(days), replace=True)
        s = sum(byday[dd].sum() for dd in pick)
        n = sum(len(byday[dd]) for dd in pick)
        est[i] = s / n if n else np.nan
    return dict(n=int(len(d)), n_days=int(len(days)), mean=float(d[val].mean()),
                ci=[float(np.nanpercentile(est, 5)), float(np.nanpercentile(est, 95))])


def main():
    p2 = pd.read_parquet(WS + "/out/engine_p02.parquet")
    p3 = pd.read_parquet(WS + "/out/engine_p03.parquet")
    c2 = cluster_roi(p2)
    c3 = cluster_roi(p3)
    b2 = boot_mean(c2["roi"])
    b3 = boot_mean(c3["roi"])
    # S-b
    s_b = bool(b2["mean"] is not None and b3["mean"] is not None and
               b2["mean"] >= 0.5 * b3["mean"] and b2["ci"][0] is not None and b2["ci"][0] > 0)
    # S-c: 4 periods
    periods = ["2021H2", "2022", "2023", "2024H1"]
    per = {}
    for pp in periods:
        v = c2[c2["period"] == pp]["roi"].to_numpy(float)
        per[pp] = dict(n=int(len(v)), mean=float(v.mean()) if len(v) else None)
    s_c = sum(1 for pp in periods if per[pp]["mean"] is not None and per[pp]["mean"] > 0) >= 3
    # S-d usable 0-pass waves / year
    years = (ENTRY_CUT - 1638316800000) / (365.25 * D)
    s_d = bool(len(c2) / years >= 20)
    # P0.4 ledger real X14 by pass-minute order
    w = pd.read_parquet(WS + "/out/waves_pass.parquet")
    g = np.load(WS + "/tmp/gate_A1_all.npz")
    ts = g["ts"].astype(np.int64)
    pmin = g["n_pass_min"].astype(np.int8)
    cl = pd.read_parquet("/home/ubuntu/claude_master/w3/opt/b/out/clusters_r1a3_a1.parquet")
    cl = cl[cl["t_first_utc"] < CUT]
    led = {int(t): [] for t in cl["t_first_utc"].unique()}
    for r in cl.itertuples():
        led[int(r.t_first_utc)].append(dict(sym=str(r.sym), ret=float(r.ret), t=int(r.t_first_utc),
                                            pnl=float(r.pnl), cap=float(r.capital)))
    rows = []
    for r in w.itertuples():
        if r.zero_A1:
            continue
        a = int(np.searchsorted(ts, int(r.start) - 15 * M, "left"))
        b = int(np.searchsorted(ts, int(r.end) + 60 * M, "right"))
        mins = ts[a:b][pmin[a:b] > 0]
        mins = np.unique(mins)
        if len(mins) == 0:
            continue
        for ordn, t in enumerate(mins):
            grp = "1" if ordn == 0 else ("2-5" if ordn < 5 else "6+")
            for x in led.get(int(t), []):
                rows.append(dict(wave=int(r.id), ord=ordn + 1, grp=grp, **x))
    p4 = pd.DataFrame(rows)
    p4.to_parquet(WS + "/out/p04_legs.parquet", index=False)
    p04 = {}
    for grp in ["1", "2-5", "6+"]:
        sub = p4[p4["grp"] == grp]
        p04[grp] = boot_by_day(sub, "ret")
    out = dict(
        p02=dict(waves=int(len(c2)), mean_roi=b2["mean"], ci90=b2["ci"], p_gt0=b2["p_gt0"],
                 legs=int(p2["ok"].sum()), status=p2[p2["ok"]]["status"].value_counts().to_dict()),
        p03=dict(waves=int(len(c3)), mean_roi=b3["mean"], ci90=b3["ci"], p_gt0=b3["p_gt0"],
                 legs=int(p3["ok"].sum()), status=p3[p3["ok"]]["status"].value_counts().to_dict()),
        per_period=per, years_dev=years,
        S_b=s_b, S_c=bool(s_c), S_d=s_d,
        S_b_detail=dict(ratio=(b2["mean"] / b3["mean"]) if b3["mean"] else None,
                        cond1=(b2["mean"] >= 0.5 * b3["mean"]) if (b2["mean"] is not None and b3["mean"] is not None) else None,
                        cond2=(b2["ci"][0] > 0) if b2["ci"][0] is not None else None),
        p04=p04,
    )
    with open(WS + "/out/roi.json", "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    log.info("P0.2 waves=%d mean=%.4f ci=%s | P0.3 waves=%d mean=%.4f ci=%s", len(c2),
             b2["mean"] or 0, b2["ci"], len(c3), b3["mean"] or 0, b3["ci"])
    log.info("S-b %s (ratio %.2f) S-c %s S-d %s (%.0f/yr)", s_b,
             (b2["mean"] / b3["mean"]) if b3["mean"] else -1, s_c, s_d, len(c2) / years)
    log.info("P0.4 %s", json.dumps(p04, ensure_ascii=False))


if __name__ == "__main__":
    main()
