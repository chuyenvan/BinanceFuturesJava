#!/usr/bin/env python3
"""sw0_p01.py -- SW0.2: P0.1 per-wave PASS counts (a1 + 8 seeds) and 0-PASS diagnostics.

Wave (market D15) from out/waves.parquet. Window = [start-15', end+60'].
PASS = pass legs after skipFull (gate state). Diagnostics for 0-PASS waves (seed a1):
max r/q_t in wave, % book_full minutes, held top-24 coins (mean/max), distance to previous
Q5 wave, q_t at wave start / median q_t 90d.
Outputs: out/p01.json, out/p01_rows.csv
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
ARMS = ["A1", "S7", "S13", "S21", "S99", "S123", "S777", "S2024"]
M = 60000
D = 86400000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.p01")


def load_gate(arm):
    d = np.load(WS + "/tmp/gate_%s_all.npz" % arm)
    return dict(ts=d["ts"].astype(np.int64), n_pass=d["n_pass"].astype(np.int32),
                n_pass_min=d["n_pass_min"].astype(np.int8), full=d["book_full"].astype(np.int8),
                n_held=d["n_held"].astype(np.int32), max_rq=d["max_rq"].astype(np.float32),
                qm=d["qm"].astype(np.float32), n_cand=d["n_cand"].astype(np.int32))


def main():
    w = pd.read_parquet(WS + "/out/waves.parquet")
    start = w["start"].to_numpy(np.int64)
    end = w["end"].to_numpy(np.int64)
    n = len(w)
    gates = {a: load_gate(a) for a in ARMS}
    ts = gates["A1"]["ts"]
    # q_t median 90d at wave start (a1)
    qm = gates["A1"]["qm"]
    med90 = np.empty(n)
    for i in range(n):
        lo = np.searchsorted(ts, start[i] - 90 * D, "left")
        hi = np.searchsorted(ts, start[i], "left")
        x = qm[lo:hi]
        med90[i] = float(np.median(x)) if len(x) else np.nan
    # previous Q5 wave distance
    q5 = np.nonzero(w["bac"].to_numpy() == "Q5")[0]
    prev_q5 = np.full(n, np.nan)
    for i in range(n):
        cand = q5[q5 < i]
        if len(cand):
            j = cand[-1]
            prev_q5[i] = max(0.0, (start[i] - end[j]) / M)
    rows = []
    summ = {}
    for a in ARMS:
        g = gates[a]
        gt = g["ts"]
        assert np.array_equal(gt, ts)
        pas = g["n_pass"]
        pmin = g["n_pass_min"]
        npass_leg = np.empty(n, np.int64)
        npass_min = np.empty(n, np.int64)
        for i in range(n):
            lo = np.searchsorted(gt, start[i] - 15 * M, "left")
            hi = np.searchsorted(gt, end[i] + 60 * M, "right")
            npass_leg[i] = int(pas[lo:hi].sum())
            npass_min[i] = int(pmin[lo:hi].sum())
        zero = npass_leg == 0
        bac = w["bac"].to_numpy()
        sa_mask = np.isin(bac, ["Q2", "Q3", "Q4"])
        sa = float(zero[sa_mask].mean()) if sa_mask.any() else None
        summ[a] = dict(n_waves=int(n), zero_pass=int(zero.sum()), zero_frac=float(zero.mean()),
                       zero_by_bac={b: int(zero[bac == b].sum()) for b in ["Q1", "Q2", "Q3", "Q4", "Q5"]},
                       n_by_bac={b: int((bac == b).sum()) for b in ["Q1", "Q2", "Q3", "Q4", "Q5"]},
                       zero_frac_Q2_Q4=sa, pass_legs_total=int(npass_leg.sum()),
                       pass_minutes_total=int(npass_min.sum()))
        if a == "A1":
            # diagnostics per 0-PASS wave
            for i in range(n):
                if not zero[i]:
                    continue
                lo = np.searchsorted(gt, start[i], "left")
                hi = np.searchsorted(gt, end[i], "right")
                if hi <= lo:
                    lo, hi = max(0, lo - 1), lo
                mw = g["max_rq"][lo:hi]
                mw = mw[np.isfinite(mw)]
                fullw = g["full"][lo:hi]
                heldw = g["n_held"][lo:hi]
                rows.append(dict(id=int(w["id"][i]), start=int(start[i]), end=int(end[i]),
                                 depth=float(w["depth"][i]), bac=bac[i], n_hot=int(w["n_hot"][i]),
                                 max_rq_in_wave=float(mw.max()) if len(mw) else None,
                                 full_frac_wave=float(fullw.mean()) if len(fullw) else None,
                                 held_mean=float(heldw.mean()) if len(heldw) else None,
                                 held_max=int(heldw.max()) if len(heldw) else None,
                                 prev_q5_min=float(prev_q5[i]) if np.isfinite(prev_q5[i]) else None,
                                 q_at_start=float(g["qm"][lo]) if lo < len(gt) else None,
                                 q_med90=float(med90[i]) if np.isfinite(med90[i]) else None,
                                 q_ratio=float(g["qm"][lo] / med90[i]) if med90[i] and np.isfinite(med90[i]) and lo < len(gt) else None))
        w["pass_legs_" + a] = npass_leg
        w["pass_min_" + a] = npass_min
        w["zero_" + a] = zero
        log.info("%s: zero-pass %d/%d (%.3f), Q2-Q4 zero %.3f", a, int(zero.sum()), n,
                 zero.mean(), sa if sa is not None else -1)
    df = pd.DataFrame(rows)
    df.to_csv(WS + "/out/p01_rows.csv", index=False)
    w.to_parquet(WS + "/out/waves_pass.parquet", index=False, compression="snappy")
    out = dict(summary=summ, diag0=dict(
        n=int(len(df)),
        max_rq_p50=float(df["max_rq_in_wave"].median()) if len(df) else None,
        max_rq_p90=float(df["max_rq_in_wave"].quantile(0.9)) if len(df) else None,
        full_frac_mean=float(df["full_frac_wave"].mean()) if len(df) else None,
        held_mean_mean=float(df["held_mean"].mean()) if len(df) else None,
        held_max_max=int(df["held_max"].max()) if len(df) else None,
        prev_q5_p50=float(df["prev_q5_min"].median()) if len(df) else None,
        q_ratio_p50=float(df["q_ratio"].median()) if len(df) else None,
    ))
    with open(WS + "/out/p01.json", "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    log.info("P0.1 done: 0-pass waves a1 %d; max_rq_p50 %.3f", len(df), out["diag0"]["max_rq_p50"] or -1)


if __name__ == "__main__":
    main()
