#!/usr/bin/env python3
"""sw0_v4.py -- V4: 10 deepest 0-PASS waves with coin/price detail for manual inspection.

For each wave: D15 at depth minute, 5 worst 15m-return coins at that minute (close, r15),
new-listing flag (first res1109 minute < 7d before wave), 1m jump > 50% flag, delist suspicion
(no close in the next 2 days while symbol still in panel before).
Output: out/v4.json
"""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wg0_lib as L  # noqa: E402
import sw0_waves as W  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
KL = "/home/ubuntu/claude_master/res1109/r1_s1/kl"
M = 60000
D = 86400000
CUT = 1719792000000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.v4")


def first_seen():
    fs = {}
    for (y, m) in W.months():
        f = "%s/kline1m-%04d-%02d.parquet" % (KL, y, m)
        t = pd.read_parquet(f, columns=["ts", "sym"])
        t = t[t["ts"] < CUT]
        g = t.groupby("sym")["ts"].min()
        for s, v in g.items():
            if s not in fs or v < fs[s]:
                fs[s] = int(v)
    return fs


def month_data(ym, syms, t0, t1):
    f = "%s/kline1m-%s.parquet" % (KL, ym)
    t = pd.read_parquet(f, columns=["ts", "sym", "close"])
    t = t[(t["ts"] >= t0) & (t["ts"] <= t1) & (t["sym"].isin(syms))]
    return t


def main():
    w = pd.read_parquet(WS + "/out/waves_pass.parquet")
    zero = w[w["zero_A1"]].copy()
    zero = zero.sort_values("depth").head(10)
    d = np.load(WS + "/tmp/d15.npz")
    ts, d15 = d["ts"].astype(np.int64), d["d15"]
    fs = first_seen()
    base = pd.Series({s: (s[:-4] if s.endswith("USDT") else s) for s in fs})
    out = []
    for r in zero.itertuples():
        a = int(np.searchsorted(ts, int(r.start), "left"))
        b = int(np.searchsorted(ts, int(r.end), "right"))
        di = a + int(np.nanargmin(d15[a:b])) if b > a else int(r.start)
        td = int(ts[di])
        ym0 = pd.Timestamp(td - 20 * M, unit="ms", tz="UTC").strftime("%Y-%m")
        ym1 = pd.Timestamp(td + 2 * D, unit="ms", tz="UTC").strftime("%Y-%m")
        t0 = td - 20 * M
        t1 = td + 2 * D
        cols = {}
        for ym in sorted(set([ym0, ym1])):
            dd = month_data(ym, set(fs), t0, t1)
            for rr in dd.itertuples():
                cols.setdefault(rr.sym, {})[int(rr.ts)] = float(rr.close)
        # 15m returns at td
        rets = []
        for s, mp in cols.items():
            x0 = mp.get(td)
            x1 = mp.get(td - 15 * M)
            if x0 and x1:
                rets.append((s, x0 / x1 - 1.0, x1, x0))
        rets.sort(key=lambda z: z[1])
        worst = rets[:5]
        coins = []
        for s, r15, x1, x0 in worst:
            mp = cols.get(s, {})
            jumps = 0
            ks = sorted(mp)
            for i in range(1, len(ks)):
                if ks[i] - ks[i - 1] == M and mp[ks[i - 1]] > 0:
                    if abs(mp[ks[i]] / mp[ks[i - 1]] - 1) > 0.5:
                        jumps += 1
            # delist suspicion: no close in (td+1d, td+2d] but has close in (td, td+1d]
            has1 = any(td < x <= td + D for x in ks)
            has2 = any(td + D < x <= td + 2 * D for x in ks)
            new = bool(fs.get(s, 0) > int(r.start) - 7 * D)
            coins.append(dict(sym=s, close=x0, r15=float(r15), first_seen_local=str(pd.Timestamp(fs.get(s, 0), unit="ms", tz="UTC") + pd.Timedelta(hours=7)),
                              new_listing_7d=new, jump1m_gt50=jumps, delist_suspect=bool(has1 and not has2)))
        out.append(dict(id=int(r.id), start_local=str(pd.Timestamp(int(r.start), unit="ms", tz="UTC") + pd.Timedelta(hours=7)),
                        end_local=str(pd.Timestamp(int(r.end), unit="ms", tz="UTC") + pd.Timedelta(hours=7)),
                        depth=float(r.depth), bac=str(r.bac), n_hot=int(r.n_hot), depth_ts=td,
                        d15_at_depth=float(d15[di]), coins=coins))
    with open(WS + "/out/v4.json", "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    log.info("V4 written %d waves; new_listing=%d jump=%d delist=%d",
             len(out), sum(c["new_listing_7d"] for x in out for c in x["coins"]),
             sum(c["jump1m_gt50"] for x in out for c in x["coins"]),
             sum(c["delist_suspect"] for x in out for c in x["coins"]))


if __name__ == "__main__":
    main()
