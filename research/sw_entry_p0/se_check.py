#!/usr/bin/env python3
"""SW_ENTRY_P0 - kiem phut vao E1/E2 (phan bo tre, E2 == wave_end, E1 dieu kien r15 >= 0 tinh lai doc lap) - chi so tong hop."""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402
import se_ohlc as O  # noqa: E402

log = logging.getLogger("se_check")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    ev = pd.read_parquet(C.WORK + "/events.parquet")
    ev["ev_id"] = np.arange(len(ev))
    out = {}
    wd = (ev["wave_end_ms"] - ev["t0"]) / C.M
    out["wave_end_minus_t0_min"] = dict(min=float(wd.min()), med=float(wd.median()), p90=float(wd.quantile(.9)), max=float(wd.max()),
                                        n_gt240=int((wd > 240).sum()))
    for e in ("E1", "E2"):
        s = pd.read_parquet(C.WORK + "/sim_%sX1.parquet" % e)
        s = s[s["leg_no"] == 0].set_index("ev_id")
        dl = (s["t_leg"] - s["t0"]) / C.M
        out[e] = dict(n=int(len(s)), delay_min=float(dl.min()), delay_med=float(dl.median()), delay_p90=float(dl.quantile(.9)),
                      delay_max=float(dl.max()), pct_delay0=float((dl == 0).mean() * 100))
        if e == "E2":
            w = ev.set_index("ev_id").loc[s.index, "wave_end_ms"]
            out[e]["eq_wave_end"] = float((s["t_leg"] == w).mean())
    # E1 kiem doc lap tren mau 300 (sym,t0) ngau nhien: r15 tai phut vao >= 0 va moi phut truoc do (tu t0) < 0 hoac thieu nen
    s1 = pd.read_parquet(C.WORK + "/sim_E1X1.parquet")
    s1 = s1[s1["leg_no"] == 0].drop_duplicates(["sym", "t0"])
    rng = np.random.default_rng(20261205)
    smp = s1.iloc[rng.choice(len(s1), size=min(300, len(s1)), replace=False)].sort_values("t0")
    bad = 0
    for r in smp.itertuples(index=False):
        b = O.bars(r.sym, int(r.t0) - 20 * C.M, int(r.t0) + 130 * C.M)
        cl = pd.Series(b["c"].astype(float), index=b["ts"])
        r15 = cl / cl.reindex(cl.index - 15 * C.M).to_numpy() - 1
        win = r15[(r15.index >= r.t0) & (r15.index <= r.t0 + 120 * C.M)]
        ok = win[win >= 0]
        first = int(ok.index[0]) if len(ok) else None
        if first != int(r.t_leg) or abs(float(cl[first]) - float(r.entry)) > 1e-6 * float(r.entry):
            bad += 1
    out["E1_indep_check"] = dict(n=int(len(smp)), mismatch=bad)
    json.dump(out, open(C.WORK + "/check_entry.json", "w"), indent=1)
    log.info("CHECK %s", json.dumps(out))


if __name__ == "__main__":
    main()
