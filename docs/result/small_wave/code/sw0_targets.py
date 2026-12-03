#!/usr/bin/env python3
"""sw0_targets.py -- P0.2/P0.3 entry targets (a1): t* per wave + top-5 S1 not held.

P0.2: 0-PASS waves, t* = minute with max r/q_t inside wave.
P0.3: PASS waves, t* = first PASS minute in [start-15', end+60'].
Candidates = valid top-24 slots at t* not held; top-5 by sp ascending (S1: sp low = good).
Outputs: out/targets_p02.parquet, out/targets_p03.parquet, out/targets_summary.json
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

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.targets")


def main():
    B = dict(np.load("/home/ubuntu/claude_master/w3/wave/tmp/wg0_cand.npz"))
    ts = B["mts"].astype(np.int64)
    f = B["fi"].astype(np.int64)
    SP = B["SP15"][f][:, :L.K]
    SY = B["SY15"][f][:, :L.K]
    g = np.load(WS + "/tmp/gate_A1_all.npz")
    g1 = np.load(WS + "/tmp/gate_A1.npz")
    assert np.array_equal(g["ts"], ts)
    lock = g1["lock"].astype(bool)
    max_rq = g["max_rq"].astype(np.float32)
    pmin = g["n_pass_min"].astype(np.int8)
    mp = pd.read_csv(L.MAPF)
    id2s = dict(zip(mp.symId.astype(int), mp.symbol.astype(str).str.replace("USDT$", "", regex=True)))
    w = pd.read_parquet(WS + "/out/waves_pass.parquet")
    start = w["start"].to_numpy(np.int64)
    end = w["end"].to_numpy(np.int64)
    zero = w["zero_A1"].to_numpy(bool)
    n = len(w)
    rows2, rows3 = [], []
    for i in range(n):
        lo = int(np.searchsorted(ts, start[i], "left"))
        hi = int(np.searchsorted(ts, end[i], "right"))
        if zero[i]:
            seg = max_rq[lo:hi]
            if len(seg) == 0:
                continue
            j = lo + int(np.argmax(seg))
            mode = "p02"
        else:
            a = int(np.searchsorted(ts, start[i] - 15 * M, "left"))
            b = int(np.searchsorted(ts, end[i] + 60 * M, "right"))
            idx = np.nonzero(pmin[a:b] > 0)[0]
            if len(idx) == 0:
                continue
            j = a + int(idx[0])
            mode = "p03"
        sp = SP[j]
        cand = np.isfinite(sp) & ~lock[j]
        cc = np.nonzero(cand)[0]
        if len(cc) == 0:
            continue
        order = cc[np.lexsort((cc, sp[cc]))][:5]   # sp asc, tie slot asc
        for rk, c in enumerate(order):
            sid = int(SY[j, c])
            row = dict(wave=int(w["id"][i]), mode=mode, t=int(ts[j]), rank=int(rk + 1),
                       slot=int(c), sym=str(id2s.get(sid)), symid=sid,
                       sp=float(sp[c]), held=bool(lock[j, c]),
                       depth=float(w["depth"][i]), bac=w["bac"][i], period=w["period"][i])
            (rows2 if mode == "p02" else rows3).append(row)
    df2 = pd.DataFrame(rows2)
    df3 = pd.DataFrame(rows3)
    df2.to_parquet(WS + "/out/targets_p02.parquet", index=False)
    df3.to_parquet(WS + "/out/targets_p03.parquet", index=False)
    # resource estimate: unique (sym, month) and total symbol-days in 22-day engine window
    def stats(df, ndays=22):
        if len(df) == 0:
            return {}
        t = pd.to_datetime(df["t"], unit="ms", utc=True)
        df = df.assign(ym=t.dt.strftime("%Y-%m"), ymd=t.dt.strftime("%Y-%m-%d"))
        return dict(waves=int(df["wave"].nunique()), legs=int(len(df)),
                    uniq_sym=int(df["sym"].nunique()),
                    uniq_sym_month=int(df.groupby(["sym", "ym"]).ngroups),
                    uniq_sym_day=int(df.groupby(["sym", "ymd"]).ngroups),
                    est_obs_22d=int(len(df) * ndays * 1440))
    out = dict(p02=stats(df2), p03=stats(df3))
    with open(WS + "/out/targets_summary.json", "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    log.info("targets p02 %s", out["p02"])
    log.info("targets p03 %s", out["p03"])


if __name__ == "__main__":
    main()
