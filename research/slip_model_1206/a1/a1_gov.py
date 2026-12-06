#!/usr/bin/env python3
"""A1 SLIP_MODEL_1206 — kiem quan tri du lieu + kiem cung nguon doc lap + do phu U LOO. Chi in so tong hop."""
import json
import logging
import os
import re
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

log = logging.getLogger("a1_gov")
REPO = "/home/ubuntu/claude_master/vz_e1_wt"
W = "/home/ubuntu/claude_master/w3/slip_model_1206"
C_MS = int(pd.Timestamp("2024-06-30 17:00").value // 10 ** 6)
RX_TS = re.compile(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3} ")
RX_D = re.compile(r"(2024-(0[7-9]|1[0-2])|202[5-9]-\d\d|2024(0[7-9]|1[0-2])\d\d|202[5-9][01]\d[0-3]\d)")


def main():
    out = sys.argv[1]
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", force=True,
                        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(os.path.join(out, "a1_gov.log"))])
    res = {}
    b = pd.read_parquet(os.path.join(W, "dev_bars.parquet"))
    res["dev_bars"] = dict(n=int(len(b)), n_ge_C=int((b["open_time"] >= C_MS).sum()), max_lt_C=bool(b["open_time"].max() < C_MS),
                           max_margin_min=int((C_MS - b["open_time"].max()) // 60000), src=b["src"].value_counts().to_dict(),
                           n_sym=int(b["sym"].nunique()), cols=list(b.columns))
    # cung nguon doc lap: close vs k2021 (<2021-12 theo score_wt.kp) / res1109 kl; O/H/L/qv vs k2021
    b["ym"] = pd.to_datetime(b["open_time"], unit="ms").dt.strftime("%Y-%m")
    chk = {}
    for ym, g in b.groupby("ym"):
        p = ("/home/ubuntu/claude_master/gvz/k2021/kline1m-%s.parquet" if ym < "2021-12" else
             "/home/ubuntu/claude_master/res1109/r1_s1/kl/kline1m-%s.parquet") % ym
        if not os.path.exists(p):
            chk.setdefault("no_ref_file", 0)
            chk["no_ref_file"] += len(g)
            continue
        cols = pq.ParquetFile(p).schema_arrow.names
        use = [c for c in ("ts", "sym", "open", "high", "low", "close", "quote_volume") if c in cols]
        r = pq.read_table(p, columns=use).to_pandas()
        r["sym"] = r["sym"].astype(str)
        r["sym"] = np.where(r["sym"].str.endswith("USDT"), r["sym"], r["sym"] + "USDT")
        ts = r["ts"].to_numpy(np.int64)
        r["open_time"] = ts if ts.max() > 10 ** 11 else ts * 1000
        r = r[r["open_time"] < C_MS]
        m = g.merge(r.drop(columns=["ts"]), on=["sym", "open_time"], suffixes=("", "_ref"))
        src = "k2021" if ym < "2021-12" else "res1109"
        for c in ("open", "high", "low", "close", "quote_volume"):
            if c + "_ref" in m:
                ok = np.abs(m[c] - m[c + "_ref"]) <= 1e-9 * np.maximum(np.abs(m[c + "_ref"]), 1e-12)
                e = chk.setdefault("%s:%s" % (src, c), [0, 0])
                e[0] += int(ok.sum())
                e[1] += int(len(m))
        e = chk.setdefault("%s:unmatched_rows" % src, [0, 0])
        e[0] += int(len(g) - len(m))
        e[1] += int(len(g))
    res["same_source_a1"] = chk
    # fill_bars
    fb = pd.read_parquet(os.path.join(W, "fill_bars.parquet"))
    f = pd.read_csv(REPO + "/docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv")
    res["fill_bars"] = dict(n=int(len(fb)), cid_unique=bool(fb["cid"].is_unique), cid_eq_fills=bool(set(fb["cid"]) == set(f["cid"])),
                            cols=list(fb.columns), src=fb["src"].value_counts().to_dict())
    # log/file tam: dem chuoi ngay >= 2024-07 (bo timestamp log dau dong)
    scan = {}
    for p in ["fetch_dev.log", "fetch_fill.log", "run1.log", "fetch_info.json"]:
        n = 0
        for ln in open(os.path.join(W, p), errors="ignore"):
            n += len(RX_D.findall(RX_TS.sub("", ln)))
        scan[p] = n
    res["log_date_hits_ge_2024_07"] = scan
    res["w3_files"] = {x: os.path.getsize(os.path.join(W, x)) for x in sorted(os.listdir(W)) if os.path.isfile(os.path.join(W, x))}
    tdir = "/tmp/m1205/slipm"
    res["tmp_author_files"] = {x: os.path.getsize(os.path.join(tdir, x)) for x in sorted(os.listdir(tdir))} if os.path.isdir(tdir) else {}
    # do phu U LOO (q0,8 M1) tren 62 fill
    import statsmodels.api as sm
    a = pd.read_csv(os.path.join(out, "a1_fills_calc.csv"))
    X = np.column_stack([np.ones(len(a)), a["vol_rel"].to_numpy(float)])
    y = a["slip"].to_numpy(float)
    pu = np.empty(len(a))
    for i in range(len(a)):
        k = np.arange(len(a)) != i
        bb = np.asarray(sm.QuantReg(y[k], X[k]).fit(q=0.8).params)
        pu[i] = max(0.0, X[i] @ bb)
    g = a["grp"].to_numpy()
    res["u_cover_loo"] = {n: float((y[g == i] <= pu[g == i]).mean()) for i, n in enumerate(("BIG_DOWN", "IN_WAVE", "OUT"))}
    res["u_cover_loo"]["ALL"] = float((y <= pu).mean())
    json.dump(res, open(os.path.join(out, "a1_gov.json"), "w"), indent=1, default=str)
    for k, v in res.items():
        log.info("%s: %s", k, v)


if __name__ == "__main__":
    main()
