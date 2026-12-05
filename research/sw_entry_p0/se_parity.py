#!/usr/bin/env python3
"""SW_ENTRY_P0 - parity o E0X0 vs chan VA that (prereg: >= 95 % cum khop phut thoat +-1', khong => DUNG).
Cum = leg0 SMALLWAVE (+ DCA con). Ledger: te (cat C neu mo qua C). Engine: t_exit (mo tai C => C).
Bao them: khop status, |dPnL| (engine pnl_unit * notional_leg0_VA vs pnl ledger, gom chan con). Ra WORK/parity.json."""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402

log = logging.getLogger("se_parity")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    ev = pd.read_parquet(C.WORK + "/events.parquet")
    ev["ev_id"] = np.arange(len(ev))
    ch = pd.read_parquet(C.WORK + "/children.parquet")
    s = pd.read_parquet(C.WORK + "/sim_E0X0.parquet")
    chp = ch.groupby(["seed", "parent_idx"])["pnl"].sum()
    chn = ch.groupby(["seed", "parent_idx"]).size()
    ev["pnl_led"] = ev["pnl"] + [float(chp.get((a, b), 0.0)) for a, b in zip(ev["seed"], ev["leg_idx"])]
    ev["n_led"] = 1 + np.array([int(chn.get((a, b), 0)) for a, b in zip(ev["seed"], ev["leg_idx"])])
    g = s.groupby("ev_id").agg(t_exit=("t_exit", "first"), pnl_u=("pnl_unit", "sum"), n_eng=("n_legs", "first"),
                               status_eng=("status", "first"), open_c=("open_c", "first"))
    m = ev.join(g, on="ev_id", how="left")
    n_all = len(m)
    ok = m["t_exit"].notna()
    d = (m.loc[ok, "t_exit"] - m.loc[ok, "te_ms"]).abs()
    match = d <= C.M
    pnl_e = m.loc[ok, "pnl_u"] * m.loc[ok, "notional"]
    dp = (pnl_e - m.loc[ok, "pnl_led"]).abs()
    roi_d = dp / m.loc[ok, "notional"]
    res = dict(n_clusters=n_all, n_engine_ok=int(ok.sum()), n_engine_fail=int((~ok).sum()),
               n_exit_match_1m=int(match.sum()), pct_exit_match_1m_of_all=float(match.sum() / n_all),
               pct_exact_minute=float((d == 0).sum() / n_all),
               n_legs_match=float((m.loc[ok, "n_eng"] == m.loc[ok, "n_led"]).mean()),
               roi_absdiff_med=float(roi_d.median()), roi_absdiff_p99=float(roi_d.quantile(0.99)),
               pct_roi_le_1e_4=float((roi_d <= 1e-4).mean()),
               sum_pnl_led=float(m.loc[ok, "pnl_led"].sum()), sum_pnl_eng=float(pnl_e.sum()),
               by_seed={k: float(((m["seed"] == k) & ok & ((m["t_exit"] - m["te_ms"]).abs() <= C.M)).sum() / (m["seed"] == k).sum())
                        for k in C.SEEDS},
               mismatch_status_led=m.loc[ok][~match.to_numpy()]["status"].value_counts().head(10).to_dict() if (~match).any() else {},
               status_match=float((m.loc[ok, "status"] == m.loc[ok, "status_eng"]).mean()),
               open_c_led=int(m["open_at_c"].sum()), open_c_eng=int(m.loc[ok, "open_c"].sum()))
    res["PASS"] = bool(res["pct_exit_match_1m_of_all"] >= 0.95)
    json.dump(res, open(C.WORK + "/parity.json", "w"), indent=1, default=float)
    log.info("PARITY E0X0 %s", json.dumps(res, default=float))
    return 0 if res["PASS"] else 6


if __name__ == "__main__":
    sys.exit(main())
