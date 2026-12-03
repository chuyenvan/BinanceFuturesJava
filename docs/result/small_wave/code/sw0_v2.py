#!/usr/bin/env python3
"""sw0_v2.py -- V2 parity: 200 random a1 clusters (seed 20261203), engine ROI vs ledger printDone.

Pass if >=99% (198/200) clusters have |ROI_engine - ROI_ledger| <= 1e-4.
Also reports minute/price/status match vs ledger.
"""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sw0_ohlc as O  # noqa: E402
import exit_engine_b as E  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
D = 86400000
CUT = 1719792000000
ENTRY_CUT = 1718557140000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.v2")


def main():
    ticks = E.load_tick_sizes()
    days, hours = O.ext_days_a1()
    p = E.Params(ext_days=days, ext_hours=hours)
    cl = pd.read_parquet("/home/ubuntu/claude_master/w3/opt/b/out/clusters_r1a3_a1.parquet")
    cl = cl[cl["t_first_utc"] <= ENTRY_CUT]
    cl = cl.reset_index(drop=True)
    rng = np.random.default_rng(20261203)
    idx = rng.choice(len(cl), size=min(200, len(cl)), replace=False)
    samp = cl.iloc[idx].copy()
    samp.to_parquet(WS + "/out/v2_sample_legs.parquet", index=False)
    rows = []
    for r in samp.itertuples():
        legs = list(zip([int(x) for x in r.leg_t_utc], [float(x) for x in r.leg_entry],
                        [float(x) for x in r.leg_qty]))
        t0 = int(r.t_first_utc)
        t1 = min(t0 + 22 * D, CUT)
        if int(legs[-1][0]) >= t1:
            rows.append(dict(sym=r.sym, t_first=t0, ok=False, why="leg_after_window"))
            continue
        b = O.bars(str(r.sym), t0, t1)
        if b is None or int(b["ts"][0]) != t0:
            rows.append(dict(sym=r.sym, t_first=t0, ok=False, why="no_bar_entry"))
            continue
        fu = O.fetch_funding(str(r.sym))
        res = E.simulate(legs, b, p, tick=ticks.get(str(r.sym) + "USDT"), funding=fu, bars_until=t1)
        if not res.get("ok"):
            rows.append(dict(sym=r.sym, t_first=t0, ok=False, why=str(res.get("why"))))
            continue
        roi, pnl, cap = E.cluster_return(res, p)
        rows.append(dict(sym=r.sym, t_first=t0, ok=True, why="", roi_engine=roi, pnl_engine=pnl,
                         cap_engine=cap, roi_ledger=float(r.ret), pnl_ledger=float(r.pnl),
                         cap_ledger=float(r.capital), status=res["status"], status_ledger=str(r.status),
                         t_exit=res["t_exit"], t_end_ledger=int(r.t_end_utc),
                         px=res["price"], px_ledger=float(r.exit_price),
                         diff=roi - float(r.ret)))
    d = pd.DataFrame(rows)
    d.to_parquet(WS + "/out/v2_rows.parquet", index=False)
    ok = d[d["ok"]]
    diff = (ok["roi_engine"] - ok["roi_ledger"]).abs()
    pct = float((diff <= 1e-4).mean()) if len(ok) else 0.0
    out = dict(n_sample=len(d), n_engine_ok=int(len(ok)), n_fail=int((~d["ok"]).sum()),
               fail_why=d[~d["ok"]]["why"].value_counts().to_dict() if (~d["ok"]).any() else {},
               pct_roi_le_1e_4=pct, n_roi_pass=int((diff <= 1e-4).sum()),
               max_abs_diff=float(diff.max()) if len(diff) else None,
               med_abs_diff=float(diff.median()) if len(diff) else None,
               status_match=float((ok["status"] == ok["status_ledger"]).mean()) if len(ok) else None,
               minute_match=float((ok["t_exit"] == ok["t_end_ledger"]).mean()) if len(ok) else None,
               price_match=float((abs(ok["px"] - ok["px_ledger"]) <= 1e-6 * ok["px_ledger"].abs()).mean()) if len(ok) else None,
               V2=bool(len(d) == 200 and pct >= 0.99))
    with open(WS + "/out/v2.json", "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    log.info("V2 %s", json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
