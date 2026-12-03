#!/usr/bin/env python3
"""sw0_need.py -- build tmp/need_ohlc.json: (symbol, month) needed for P0.2/P0.3 + V2 sample.

V2 sample = 200 a1 clusters with t_first <= ENTRY_CUT, numpy default_rng(20261203).choice(len,200)
(exact code used by sw0_v2.py). Window for every leg = [t, min(t+22d, CUT)).
"""
import json
import os
import sys

import numpy as np
import pandas as pd

WS = "/home/ubuntu/claude_master/w3/swave"
CUT = 1719792000000
ENTRY_CUT = 1718557140000
D = 86400000


def add_months(need, sym, t, end):
    t = int(t)
    end = int(min(end, CUT))
    y, m = pd.Timestamp(t, unit="ms", tz="UTC").year, pd.Timestamp(t, unit="ms", tz="UTC").month
    ey, em = pd.Timestamp(end - 1, unit="ms", tz="UTC").year, pd.Timestamp(end - 1, unit="ms", tz="UTC").month
    while (y, m) <= (ey, em):
        need.setdefault("%04d-%02d" % (y, m), set()).add(str(sym))
        m += 1
        if m == 13:
            y, m = y + 1, 1


def main():
    need = {}
    for f in ("targets_p02.parquet", "targets_p03.parquet"):
        d = pd.read_parquet(WS + "/out/" + f)
        for sym, t in zip(d["sym"], d["t"]):
            add_months(need, sym, t, int(t) + 22 * D)
    cl = pd.read_parquet("/home/ubuntu/claude_master/w3/opt/b/out/clusters_r1a3_a1.parquet")
    cl = cl[cl["t_first_utc"] <= ENTRY_CUT].reset_index(drop=True)
    rng = np.random.default_rng(20261203)
    idx = rng.choice(len(cl), size=min(200, len(cl)), replace=False)
    for r in cl.iloc[idx].itertuples():
        add_months(need, r.sym, r.t_first_utc, int(r.t_first_utc) + 22 * D)
    out = {k: sorted(v) for k, v in need.items()}
    json.dump(out, open(WS + "/tmp/need_ohlc.json", "w"))
    print("months", len(out), "symbols", len({s for v in out.values() for s in v}),
          "sym-month", sum(len(v) for v in out.values()))


if __name__ == "__main__":
    main()
