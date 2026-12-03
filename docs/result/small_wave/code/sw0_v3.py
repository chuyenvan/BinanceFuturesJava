#!/usr/bin/env python3
"""sw0_v3.py -- V3 causality unit test: inject future extremes, verify D15/q/hot unchanged before t_c.

Uses the exact same operations as sw0_waves (shift(15)+median for D15; hourly_q_causal for q)
on a synthetic close panel. Output: out/v3.json
"""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sw0_waves import hourly_q_causal, hot_mask  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
H, D, M = 3600000, 86400000, 60000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.v3")


def d15_of(close_df):
    ratio = close_df / close_df.shift(15) - 1.0
    return ratio.median(axis=1, skipna=True).to_numpy(np.float64)


def main():
    rng = np.random.default_rng(20261203)
    nmin, ncoin = 200000, 80
    ts = 1638316800000 + np.arange(nmin, dtype=np.int64) * M
    steps = rng.normal(0, 0.002, (nmin, ncoin)).astype(np.float32)
    close = 100.0 * np.exp(np.cumsum(steps, axis=0))
    close_df = pd.DataFrame(close, index=ts)
    t_c = int(ts[160000])
    base = d15_of(close_df)
    # inject extreme future: halve all prices after t_c, plus one 90% crash bar at t_c+1
    c2 = close_df.copy()
    c2.loc[c2.index > t_c] *= 0.5
    fut = c2.index[c2.index == t_c + M][0]
    c2.loc[fut] *= 0.1
    mod = d15_of(c2)
    sel = ts <= t_c
    d15_maxdiff = float(np.nanmax(np.abs(base[sel] - mod[sel])))
    # q thresholds before t_c
    v1 = np.where(np.isfinite(base), base, np.nan)
    v2 = np.where(np.isfinite(mod), mod, np.nan)
    thr1, h0 = hourly_q_causal(v1, ts, q=0.005, days=90, warm_days=7)
    thr2, _ = hourly_q_causal(v2, ts, q=0.005, days=90, warm_days=7)
    hours = h0 + np.arange(len(thr1)) * H
    m = (hours <= t_c) & np.isfinite(thr1) & np.isfinite(thr2)
    q_maxdiff = float(np.max(np.abs(thr1[m] - thr2[m]))) if m.any() else 0.0
    h1 = hot_mask(ts, v1, thr1, h0, extra=lambda v: v <= -0.01)
    h2 = hot_mask(ts, v2, thr2, h0, extra=lambda v: v <= -0.01)
    hot_same = bool(np.array_equal(h1[sel], h2[sel]))
    ok = (d15_maxdiff == 0.0) and (q_maxdiff == 0.0) and hot_same
    out = dict(n_min=nmin, n_coin=ncoin, t_c=t_c, d15_maxdiff_before_tc=d15_maxdiff,
               q_maxdiff_before_tc=q_maxdiff, hot_flags_same_before_tc=hot_same,
               n_hours_checked=int(m.sum()), V3=bool(ok))
    with open(WS + "/out/v3.json", "w") as f:
        json.dump(out, f, indent=1)
    log.info("V3 %s", json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
