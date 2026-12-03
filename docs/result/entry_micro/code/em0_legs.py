#!/usr/bin/env python3
"""em0_legs.py -- EM0.1 tap chan: 8 seed printDone X14, loc start < 2024-06-16 +07,
xac dinh CHAN DAU cum, xuat out/legs.parquet + out/events.parquet + out/need.json, in so theo ky.
"""
import json
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402

log = logging.getLogger("em0_legs")


def build_need(ev):
    """(sym, ngay UTC) can aggTrades va (sym, thang) can kline 1m."""
    symday = set()
    symmon = set()
    for sym, s in zip(ev["sym"], ev["s_ms"]):
        s = int(s)
        assert s < C.T_DEV
        # aggTrades: [s+60s, s+150s] + 1 print cuoi truoc s+60s -> ngay cua (s+60s-1) va (s+150s)
        for t in (s + C.MN - 1, s + 150 * C.S):
            symday.add((sym, pd.Timestamp(t, unit="ms").strftime("%Y-%m-%d")))
        # klines: [s - 7d - 15', s]
        a, b = s - 7 * C.D - 15 * C.MN, s
        for m in pd.period_range(pd.Timestamp(a, unit="ms"), pd.Timestamp(b, unit="ms"), freq="M"):
            symmon.add((sym, str(m)))
    return dict(symday=sorted(symday), symmon=sorted(symmon))


def main():
    C.ensure_dirs()
    L, ev = C.load_all()
    # kiem tra cum: DCA luon bat dau sau chan khong-DCA cung (sym,e_ms)
    bad = 0
    for _, g in L.groupby(["seed", "sym", "e_ms"]):
        if (g["level"] == "DCA_LEVEL1").any() and (g["level"] != "DCA_LEVEL1").any():
            if g.loc[g["level"] == "DCA_LEVEL1", "s_ms"].min() < g.loc[g["level"] != "DCA_LEVEL1", "s_ms"].max():
                bad += 1
    assert bad == 0, "DCA khong luon sau chan goc"
    # cot xuat
    legs = L[["seed", "sym", "s_ms", "margin", "profit", "pnl", "pred15m", "symbolPred",
              "is_first", "level", "e_ms", "entry", "status", "row", "period"]].copy()
    legs["s_ms"] = legs["s_ms"].astype("int64")
    events = ev[["sym", "s_ms", "N", "nseed", "a1_margin", "period", "eid"]].copy()
    events["s_ms"] = events["s_ms"].astype("int64")
    legs.to_parquet(C.OUT + "/legs.parquet", index=False)
    events.to_parquet(C.OUT + "/events.parquet", index=False)
    need = build_need(ev)
    with open(C.OUT + "/need.json", "w") as f:
        json.dump(need, f)
    # thong ke
    stats = {}
    for p in C.PERIODS:
        lp = legs[legs["period"] == p]
        ep = events[events["period"] == p]
        stats[p] = dict(legs=int(len(lp)), first=int(lp["is_first"].sum()), events=int(len(ep)),
                        syms=int(ep["sym"].nunique()),
                        big_down=int((lp["level"] == "BIG_DOWN").sum()),
                        dca=int((lp["level"] == "DCA_LEVEL1").sum()))
    stats["_total"] = dict(legs=int(len(legs)), first=int(legs["is_first"].sum()), events=int(len(events)),
                           syms=int(events["sym"].nunique()),
                           big_down=int((legs["level"] == "BIG_DOWN").sum()),
                           dca=int((legs["level"] == "DCA_LEVEL1").sum()),
                           a1_events=int(events["a1_margin"].notna().sum()),
                           shared_events=int((events["nseed"] > 1).sum()),
                           need_symday=len(need["symday"]), need_symmon=len(need["symmon"]),
                           margin_med=float(events["N"].median()))
    with open(C.OUT + "/legs_stats.json", "w") as f:
        json.dump(stats, f, indent=1)
    log.info("legs %d first %d events %d syms %d", len(legs), int(legs['is_first'].sum()), len(events),
             events['sym'].nunique())
    for p in C.PERIODS:
        log.info("%s: legs %d first %d events %d syms %d BD %d DCA %d", p, stats[p]["legs"], stats[p]["first"],
                 stats[p]["events"], stats[p]["syms"], stats[p]["big_down"], stats[p]["dca"])
    log.info("need: symday %d symmon %d ; a1_events %d shared %d", len(need["symday"]), len(need["symmon"]),
             stats["_total"]["a1_events"], stats["_total"]["shared_events"])
    log.info("stats: %s", json.dumps(stats))


if __name__ == "__main__":
    main()
