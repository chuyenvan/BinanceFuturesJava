#!/usr/bin/env python3
"""MTM_FIX_1206 - cham lai SW_SLEEVE_D0 (chi D4 = cua verdict, theo PREREG_SW_SLEEVE_D0_1205 / d0.py) bang v1 (lich su,
de kiem harness tai lap D0.json) va v2 (thuoc da sua). Code D4 chep NGUYEN tu research/sw_sleeve_d0/d0.py (PASS 1 nen,
PASS 2 nhanh don vi, D4). KHONG chay sim; KHONG ghi vao docs/result/sw_sleeve_d0."""
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
OUTW = "/home/ubuntu/claude_master/w3/mtm_fix_1206"
sys.path.insert(0, REPO + "/research/gvz")
import gvz_mtm as MT  # noqa: E402
sys.path.insert(0, REPO + "/research/sw_sleeve_d0")
import d0  # noqa: E402

R, SP = d0.R, d0.SP
assert SP.MT is MT
log = logging.getLogger("rs_d0")
CAP0, PERIODS, PNAME, S_LIST, F_LEG0, N_MIN = d0.CAP0, d0.PERIODS, d0.PNAME, d0.S_LIST, d0.F_LEG0, d0.N_MIN


def n_midnight(d):
    teu = d["te"] - pd.Timedelta(hours=7)
    return int(((teu == teu.dt.normalize()) & (d["te"] != SP.CUT_LOCAL)).sum())


def one(mode, P, seeds):
    MT.use_fix_midnight(mode == "v2")
    r1 = R.run_mtm({"base-" + s: P[s]["b"] for s in seeds}, workers=3, chunk=30)
    for t in r1:
        assert r1[t]["legacy"]["missing"] == 0
    pass2, nm_br = {}, {}
    for s in seeds:
        v = P[s]["v"]
        swm = P[s]["swm"]
        barr = r1["base-" + s]["arr"]
        sub = R.load_legs_minute(v[swm])
        k = pd.Series(np.nan, index=sub.index)
        par = v.loc[swm, "sw_par"]
        is_l0 = sub.index.to_numpy() == par.to_numpy()
        m0 = np.clip(sub.loc[is_l0, "m0"].to_numpy() - 1, 0, N_MIN - 1)
        e_nen = barr[m0]
        k.loc[is_l0] = F_LEG0 * e_nen / sub.loc[is_l0, "notional"].to_numpy()
        k = k.to_numpy()
        kmap = dict(zip(sub.index[is_l0], k[is_l0]))
        k = np.array([kmap[p] for p in par.to_numpy()])
        br = v[swm].copy()
        br["quantity"] = br["quantity"] * k
        br["pnl"] = br["pnl"] * k
        br["margin"] = br["margin"] * k
        br["notional"] = br["quantity"] * br["entry"]
        pass2["br1-" + s] = br
        nm_br[s] = n_midnight(br)
    r2 = R.run_mtm(pass2, workers=3, chunk=30)
    for t in r2:
        assert r2[t]["legacy"]["missing"] == 0
    d4 = {}
    for sv in S_LIST:
        rows = {}
        for s in seeds:
            barr = r1["base-" + s]["arr"]
            br1 = r2["br1-" + s]["arr"]
            comb = barr + sv * (br1 - CAP0)
            mb, mc = d0.metrics(barr), d0.metrics(comb)
            bry = {y: sv * x for y, x in d0.comp_year(br1).items()}
            rows[s] = dict(calmar_base=mb["calmar"], calmar_comb=mc["calmar"], d_calmar=mc["calmar"] - mb["calmar"],
                           cagr_base=mb["cagr"], cagr_comb=mc["cagr"], dd_base=mb["maxdd"], dd_comb=mc["maxdd"],
                           d_dd=mc["maxdd"] - mb["maxdd"], branch_pnl={PNAME[y]: bry[y] for y in PERIODS},
                           branch_total=float(sum(bry.values())))
        dc = np.array([rows[s]["d_calmar"] for s in seeds])
        ddd = np.array([rows[s]["d_dd"] for s in seeds])
        bp = {PNAME[y]: np.array([rows[s]["branch_pnl"][PNAME[y]] for s in seeds]) for y in PERIODS}
        med_bp = {k: float(np.median(x)) for k, x in bp.items()}
        ga = bool((dc > 0).sum() >= 7 and np.median(dc) > 0)
        gb = bool(np.median(ddd) >= -2.0)
        gc = bool(med_bp["2022"] >= 0)
        gd = bool(sum(1 for x in med_bp.values() if x > 0) >= 3)
        d4[str(sv)] = dict(rows=rows, n_pos=int((dc > 0).sum()), dcalmar_med=float(np.median(dc)), dcalmar_mean=float(dc.mean()),
                           d_dd_med=float(np.median(ddd)), branch_med=med_bp, a=ga, b=gb, c=gc, d=gd,
                           GO=bool(ga and gb and gc and gd))
    verdict = "GO-P2" if any(d4[k]["GO"] for k in d4) else "DONG"
    return dict(D4=d4, VERDICT=verdict, n_midnight_branch=nm_br), r1


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    t0 = time.time()
    seeds = list(d0.SEEDS)
    arch = json.load(open(REPO + "/docs/result/sw_sleeve_d0/D0.json"))
    P, nm = {}, {}
    for s in seeds:
        b = d0.add_keys(d0.legs_dev("tsx-x14-%s" % s))
        v = d0.add_keys(d0.legs_dev("swp1-va-%s" % s))
        par, _ = d0.sw_parent(v)
        v["sw_par"] = par
        P[s] = dict(b=b, v=v, swm=par >= 0)
        nm[s] = dict(base=n_midnight(b), va_sw=n_midnight(v[par >= 0]))
    out = dict(study="SW_SLEEVE_D0", n_midnight=nm)
    for mode in ("v1", "v2"):
        r, r1 = one(mode, P, seeds)
        out[mode] = r
        out[mode]["base_metrics"] = {s: d0.metrics(r1["base-" + s]["arr"]) for s in seeds}
        log.info("%s VERDICT %s %s (%.0fs)", mode, r["VERDICT"], {k: dict(GO=x["GO"], n_pos=x["n_pos"], med=round(x["dcalmar_med"], 4),
                 ddd=round(x["d_dd_med"], 3), br2022=round(x["branch_med"]["2022"])) for k, x in r["D4"].items()}, time.time() - t0)
    # kiem harness: v1 tai lap D0.json D4
    worst = 0.0
    for k in arch["D4"]:
        for s in seeds:
            a, b = arch["D4"][k]["rows"][s], out["v1"]["D4"][k]["rows"][s]
            worst = max(worst, abs(a["d_calmar"] - b["d_calmar"]), abs(a["d_dd"] - b["d_dd"]), abs(a["calmar_base"] - b["calmar_base"]),
                        max(abs(a["branch_pnl"][p] - b["branch_pnl"][p]) for p in a["branch_pnl"]))
    out["v1_vs_archive_max_abs"] = worst
    log.info("v1 vs D0.json max|d| %.3e", worst)
    json.dump(out, open(os.path.join(OUTW, "rs_d0.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
