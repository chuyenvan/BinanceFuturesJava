#!/usr/bin/env python3
"""SW_ENTRY_P0 buoc 1 - tap su kien SW tu VA 8 seed (chan SMALLWAVE leg0 + chan DCA con) + dot D15 (sim.out) + nhu cau OHLC.
Su kien = (seed, dot, coin) dung chan SMALLWAVE leg0 cua swp1-va-<seed>. Chi start < 2024-07-01 +07 (lam qua d0.legs_dev:
loc ts < C TRUOC khi dung; chan mo qua C cat te = C, pnl = 0). KHONG in dong chan thô nao.
Ra: WORK/events.parquet (1 dong / leg0 SW), WORK/children.parquet (chan DCA con), WORK/need.json (thang -> sym)."""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402
sys.path.insert(0, C.REPO + "/research/sw_sleeve_d0")
import d0  # noqa: E402

log = logging.getLogger("se_events")


def to_ms(ts_local):
    """Timestamp +07 naive -> epoch ms UTC."""
    return ((ts_local - pd.Timedelta(hours=7)).astype("datetime64[ns]").astype(np.int64) // 10 ** 6).astype(np.int64)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    assert C.sha256(C.PREREG) == C.PREREG_SHA, "prereg sha khong khop"
    os.makedirs(C.WORK, exist_ok=True)
    ev, ch = [], []
    for s in C.SEEDS:
        tag = "swp1-va-%s" % s
        v = d0.add_keys(d0.legs_dev(tag))
        assert (v["ts"] < d0.SP.CUT_LOCAL).all()
        par, n_eq = d0.sw_parent(v)
        ws, ad = d0.wave_info(tag)
        sw = v[v["level"] == "SMALLWAVE"].copy()
        sw["seed"] = s
        sw["wave"] = sw["start_s"].map(ad)
        assert sw["wave"].notna().all(), "chan SW khong map duoc dot"
        sw["wave"] = sw["wave"].astype(int)
        sw["wave_end_s"] = sw["wave"].map(lambda w: ws.get(w, {}).get("end"))
        sw["wave_start_s"] = sw["wave"].map(lambda w: ws.get(w, {}).get("t"))
        sw["t0"] = to_ms(sw["ts"])
        sw["te_ms"] = to_ms(sw["te"])
        we = pd.to_datetime(sw["wave_end_s"], format="%Y%m%d %H:%M", errors="coerce")
        sw["wave_end_ms"] = np.where(we.notna(), to_ms(we.fillna(pd.Timestamp("2000-01-01"))), -1)
        sw["leg_idx"] = sw.index.to_numpy()
        sw["notional"] = sw["quantity"] * sw["entry"]
        keep = ["seed", "sym", "start_s", "key", "wave", "wave_start_s", "wave_end_s", "wave_end_ms", "t0", "te_ms", "entry",
                "quantity", "notional", "margin", "pnl", "status", "time_order", "open_at_c", "leg_idx"]
        sw["status"] = sw["status"].astype(str).str.strip()
        ev.append(sw[keep])
        # chan DCA con
        cm = (par >= 0) & (v["level"] != "SMALLWAVE").to_numpy()
        c = v[cm].copy()
        c["seed"] = s
        c["parent_idx"] = par[cm]
        c["t"] = to_ms(c["ts"])
        c["te_ms"] = to_ms(c["te"])
        ch.append(c[["seed", "sym", "parent_idx", "t", "te_ms", "entry", "quantity", "pnl", "open_at_c"]])
        log.info("%s: SW leg0 %d, dot %d, DCA con %d (te con==te cha %d), dot thieu end %d", s, len(sw), sw["wave"].nunique(),
                 int(cm.sum()), n_eq, int((sw["wave_end_ms"] < 0).sum()))
    E = pd.concat(ev, ignore_index=True)
    CH = pd.concat(ch, ignore_index=True)
    assert E["t0"].max() < C.CUT
    E.to_parquet(C.WORK + "/events.parquet", index=False)
    CH.to_parquet(C.WORK + "/children.parquet", index=False)
    # nhu cau OHLC: cua so [t0 - 20', min(t0 + 240' + 22d, C))
    need = {}
    for sym, t0 in zip(E["sym"], E["t0"]):
        a = int(t0) - 20 * C.M
        b = min(int(t0) + C.E2_MAX * C.M + C.WIN, C.CUT)
        for ym in pd.period_range(pd.Timestamp(a, unit="ms"), pd.Timestamp(b - 1, unit="ms"), freq="M"):
            need.setdefault(str(ym), set()).add(sym)
    need = {k: sorted(v) for k, v in sorted(need.items())}
    json.dump(need, open(C.WORK + "/need.json", "w"), indent=0)
    nsym = sorted({x for v in need.values() for x in v})
    est = sum(len(v) for v in need.values()) * 44640 * 16 / 2 ** 30
    log.info("TONG: su kien %d (8 seed), (sym,t0) duy nhat %d, DCA con %d, thang %d, sym %d, sym-thang %d, uoc luong OHLC float32 %.2f GB",
             len(E), E[["sym", "t0"]].drop_duplicates().shape[0], len(CH), len(need), len(nsym), sum(len(v) for v in need.values()), est)


if __name__ == "__main__":
    main()
