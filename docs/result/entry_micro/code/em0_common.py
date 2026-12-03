#!/usr/bin/env python3
"""em0_common.py -- hang so + loader dung chung cho ENTRY_MICRO EM0.
Prereg: ~/claude_master/vz_e1_wt/docs/prereg/PREREG_ENTRY_MICRO_1203.md
Chi DEV: start (GMT+7) < 2024-06-16 00:00. Moi ts thi truong phai < 1719792000000 (2024-07-01 UTC) -- assert.
"""
import logging
import os
import sys

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)

H = 3600000
D = 86400000
MN = 60000
S = 1000
TZ = 7 * H                      # GMT+7
T_DEV = 1718470800000           # 2024-06-16 00:00 +07 = 2024-06-15 17:00 UTC
T_MARKET_MAX = 1719792000000    # 2024-07-01 00:00 UTC -- khong doc du lieu thi truong >= moc nay

SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
SEED_MAIN = "a1"

HOME = "/home/ubuntu"
W = HOME + "/claude_master/w3/emicro"
OUTK = HOME + "/kaggle_sim/out/tsx-x14-%s/storage/printDone.csv"
OUT = W + "/out"

PERIODS = ("2021H2", "2022", "2023", "2024H1")
# moc theo +07
P_BOUNDS = [
    ("2021H2", 0, int(pd.Timestamp("2022-01-01 00:00").tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000)),
    ("2022", int(pd.Timestamp("2022-01-01 00:00").tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000),
     int(pd.Timestamp("2023-01-01 00:00").tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000)),
    ("2023", int(pd.Timestamp("2023-01-01 00:00").tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000),
     int(pd.Timestamp("2024-01-01 00:00").tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000)),
    ("2024H1", int(pd.Timestamp("2024-01-01 00:00").tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000), T_DEV),
    # sau T_DEV khong thuoc DEV
]
DEC_OFF_NOW = 66500   # tau_now = s + 66.5 s
DEC_OFF_NEW = 64500   # tau_new = s + 64.5 s


def period_of(s_ms):
    """Ky theo gio +07. Tra None neu ngoai DEV."""
    for nm, a, b in P_BOUNDS:
        if a <= s_ms < b:
            return nm
    return None


def day_index(ms):
    """Chi so ngay +07 (int) tu ms UTC."""
    return (np.asarray(ms, dtype=np.int64) + TZ) // D


def load_printdone(seed):
    """Doc printDone cua 1 seed, chuan hoa; tra DataFrame day du (chua loc DEV)."""
    f = OUTK % seed
    raw = pd.read_csv(f, on_bad_lines="skip")
    raw.columns = [c.strip() for c in raw.columns]
    for c in ("quantity", "entry", "tp", "margin", "pnl", "profit", "lastentry"):
        raw[c] = pd.to_numeric(raw[c], errors="coerce")
    ts = pd.to_datetime(raw["start"].astype(str).str.strip(), format="%Y%m%d %H:%M", errors="coerce")
    te = pd.to_datetime(raw["end"].astype(str).str.strip(), format="%Y%m%d %H:%M", errors="coerce")
    ok = raw[["quantity", "entry", "margin", "pnl", "profit"]].notna().all(axis=1).to_numpy()
    ok &= ts.notna().to_numpy() & te.notna().to_numpy()
    d = raw[ok].copy()
    d["row"] = np.arange(len(raw))[ok]
    d["s_ms"] = ts[ok].values.astype("datetime64[ms]").astype(np.int64) - TZ
    d["e_ms"] = te[ok].values.astype("datetime64[ms]").astype(np.int64) - TZ
    d["sym"] = d["sym"].astype(str).str.strip()
    d["level"] = d["level"].astype(str).str.strip()
    d["side"] = d["side"].astype(str).str.strip()
    d["seed"] = seed
    for c in ("pred15m", "symbolPred"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.sort_values(["s_ms", "row"], kind="mergesort").reset_index(drop=True)
    # cum = (sym, e_ms) [cung lenh, DCA cac chan dong cung luc]; chan dau = start som nhat
    d["clid"] = d.groupby(["sym", "e_ms"], sort=False).ngroup()
    d["is_first"] = ~d.duplicated("clid", keep="first")
    d["nleg"] = d.groupby("clid")["clid"].transform("size")
    return d


def load_all():
    """8 seed, da loc DEV; tra (legs df, events df)."""
    parts = []
    for s in SEEDS:
        d = load_printdone(s)
        d = d[d["s_ms"] < T_DEV].copy()
        assert (d["s_ms"] < T_DEV).all()
        parts.append(d)
    L = pd.concat(parts, ignore_index=True)
    L["period"] = [period_of(x) for x in L["s_ms"]]
    assert L["period"].notna().all()
    # events = (sym, s_ms) gop 8 seed; N = margin a1, thieu -> trung vi margin cac seed co
    ev = L.groupby(["sym", "s_ms"], sort=True).agg(nseed=("seed", "nunique"),
                                                   margin_med=("margin", "median")).reset_index()
    a1 = L[L["seed"] == SEED_MAIN].groupby(["sym", "s_ms"])["margin"].first().rename("a1_margin")
    ev = ev.merge(a1, on=["sym", "s_ms"], how="left")
    ev["N"] = ev["a1_margin"].fillna(ev["margin_med"])
    ev["period"] = [period_of(x) for x in ev["s_ms"]]
    ev["eid"] = np.arange(len(ev))
    assert ev["N"].notna().all()
    assert (ev["s_ms"] < T_DEV).all()
    return L, ev


def assert_market_ts(t):
    t = np.asarray(t, dtype=np.int64)
    assert len(t) == 0 or int(t.max()) < T_MARKET_MAX, "doc du lieu thi truong >= 2024-07-01"
    return True


def ensure_dirs():
    for d in (OUT, OUT + "/agg", OUT + "/kl", OUT + "/logs"):
        os.makedirs(d, exist_ok=True)


if __name__ == "__main__":
    L, ev = load_all()
    log = logging.getLogger("common")
    log.info("legs %d events %d", len(L), len(ev))
    print(L.head())
