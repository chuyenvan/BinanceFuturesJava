#!/usr/bin/env python3
"""MTM_FIX_1206 - cham lai SW_ENTRY_P0 (9 o, cua a/b/c/d + Holm 9, sanity E0X0) theo se_score.py (PREREG_SW_ENTRY_P0_1205)
bang v1 (lich su; kiem harness tai lap P0.json) va v2 (thuoc da sua). Dung lai sim_*.parquet SAN CO (khong chay engine),
ham branch_legs/boot cua se_score. Bo phan mo ta (describe/episodes) - khong anh huong cua. KHONG ghi docs/result/sw_entry_p0."""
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
sys.path.insert(0, REPO + "/research/sw_entry_p0")
import se_score as S  # noqa: E402

C, d0, R, SP = S.C, S.d0, S.R, S.SP
assert SP.MT is MT
log = logging.getLogger("rs_p0")
PER, PN = S.PER, S.PN


def n_midnight(d):
    teu = d["te"] - pd.Timedelta(hours=7)
    return int(((teu == teu.dt.normalize()) & (d["te"] != SP.CUT_LOCAL)).sum())


def one(mode, sims):
    MT.use_fix_midnight(mode == "v2")
    p1 = {"base-" + s: d0.legs_dev("tsx-x14-%s" % s) for s in C.SEEDS}
    r1 = R.run_mtm(p1, workers=3, chunk=30)
    barr = {s: r1["base-" + s]["arr"] for s in C.SEEDS}
    for s in C.SEEDS:
        assert r1["base-" + s]["legacy"]["missing"] == 0
    legs, nm = {}, {}
    for (e, x) in C.CELLS:
        c = e + x
        for s in C.SEEDS:
            d, _ = S.branch_legs(sims[c][sims[c]["seed"] == s], barr[s])
            legs["%s-%s" % (c, s)] = d
            nm["%s-%s" % (c, s)] = n_midnight(d)
    r2 = R.run_mtm(legs, workers=3, chunk=30)
    miss = {t: int(r2[t]["legacy"]["missing"]) for t in r2}
    assert not any(miss.values()), miss
    res = {}
    for (e, x) in C.CELLS:
        c = e + x
        rows = {}
        for s in C.SEEDS:
            br = r2["%s-%s" % (c, s)]["arr"]
            comb = barr[s] + C.S_SIZE * (br - d0.CAP0)
            mb, mc = d0.metrics(barr[s]), d0.metrics(comb)
            bry = {PN[y]: C.S_SIZE * v for y, v in d0.comp_year(br).items()}
            rows[s] = dict(calmar_base=mb["calmar"], calmar_comb=mc["calmar"], d_calmar=mc["calmar"] - mb["calmar"],
                           cagr_base=mb["cagr"], cagr_comb=mc["cagr"], dd_base=mb["maxdd"], dd_comb=mc["maxdd"],
                           d_dd=mc["maxdd"] - mb["maxdd"], branch_pnl=bry, branch_total=float(sum(bry.values())))
        dc = np.array([rows[s]["d_calmar"] for s in C.SEEDS])
        ddd = np.array([rows[s]["d_dd"] for s in C.SEEDS])
        bmed = {PN[y]: float(np.median([rows[s]["branch_pnl"][PN[y]] for s in C.SEEDS])) for y in PER}
        lo, hi, p = S.boot(dc)
        npos = int((dc > 0).sum())
        res[c] = dict(rows=rows, n_pos=npos, dcalmar_med=float(np.median(dc)), dcalmar_mean=float(dc.mean()), ci90=[lo, hi],
                      p_boot=p, calmar_comb_med=float(np.median([rows[s]["calmar_comb"] for s in C.SEEDS])),
                      d_dd_med=float(np.median(ddd)), branch_med=bmed,
                      a_partial=bool(npos >= 7 and lo > 0), b=bool(np.median(ddd) >= -1.0), c=bool(bmed["2022"] >= 0),
                      d=bool(sum(1 for v in bmed.values() if v > 0) >= 3))
    order = sorted(res, key=lambda c: res[c]["p_boot"])
    stop = False
    for i, c in enumerate(order):
        al = S.ALPHA / (len(order) - i)
        rej = (not stop) and res[c]["p_boot"] <= al
        stop = stop or not rej
        res[c]["holm_alpha"] = al
        res[c]["holm_reject"] = bool(rej)
        res[c]["a"] = bool(res[c]["a_partial"] and rej)
        res[c]["PASS"] = bool(res[c]["a"] and res[c]["b"] and res[c]["c"] and res[c]["d"])
    san = res["E0X0"]["dcalmar_med"]
    sanity = dict(ref=S.D4_REF, tol=S.D4_TOL, got=san, ok=bool(abs(san - S.D4_REF) <= S.D4_TOL))
    passed = [c for c in res if res[c]["PASS"]]
    pick = max(passed, key=lambda c: res[c]["calmar_comb_med"]) if passed else None
    verdict = "DUNG_SANITY" if not sanity["ok"] else ("GO_P1 (%s)" % pick if pick else "DONG")
    return dict(result=res, holm_order=order, sanity=sanity, pick=pick, VERDICT=verdict, n_midnight_branch=nm,
                base_metrics={s: d0.metrics(barr[s]) for s in C.SEEDS})


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    t0 = time.time()
    assert C.sha256(C.PREREG) == C.PREREG_SHA
    arch = json.load(open(C.OUT + "/P0.json"))
    sims = {e + x: pd.read_parquet(C.WORK + "/sim_%s.parquet" % (e + x)) for (e, x) in C.CELLS}
    # [MO-3] cache OHLC Aerospike (w3/sw_entry_p0/ohlc) da bi don => se_score._FILLX rong; dung DUNG gia bu da ghi trong P0.json
    src = "se_ohlc (cache)" if S._FILLX else "P0.json['fillx'] (cache ohlc da xoa)"
    if not S._FILLX:
        S._FILLX = {k: [(str(a), int(b), float(c)) for a, b, c in v] for k, v in arch["fillx"].items()}
    log.info("FILLX nguon %s: %s", src, S._FILLX)
    out = dict(study="SW_ENTRY_P0", fillx_source=src, fillx=S._FILLX)
    for mode in ("v1", "v2"):
        out[mode] = one(mode, sims)
        r = out[mode]["result"]
        log.info("%s VERDICT %s sanity %.4f (%.0fs)", mode, out[mode]["VERDICT"], out[mode]["sanity"]["got"], time.time() - t0)
        for c in out[mode]["holm_order"]:
            x = r[c]
            log.info("%s %s PASS=%s a=%s n_pos=%d ci=[%.4f,%.4f] p=%.4f holm_a=%.4f rej=%s b=%s(%.3f) c=%s(%.0f) d=%s med=%.4f", mode, c,
                     x["PASS"], x["a"], x["n_pos"], x["ci90"][0], x["ci90"][1], x["p_boot"], x["holm_alpha"], x["holm_reject"], x["b"],
                     x["d_dd_med"], x["c"], x["branch_med"]["2022"], x["d"], x["dcalmar_med"])
    worst = 0.0
    for c in arch["result"]:
        for s in C.SEEDS:
            a, b = arch["result"][c]["rows"][s], out["v1"]["result"][c]["rows"][s]
            worst = max(worst, abs(a["d_calmar"] - b["d_calmar"]), abs(a["d_dd"] - b["d_dd"]),
                        max(abs(a["branch_pnl"][p] - b["branch_pnl"][p]) for p in a["branch_pnl"]))
        worst = max(worst, abs(arch["result"][c]["p_boot"] - out["v1"]["result"][c]["p_boot"]))
    out["v1_vs_archive_max_abs"] = worst
    log.info("v1 vs P0.json max|d| %.3e", worst)
    json.dump(out, open(os.path.join(OUTW, "rs_p0.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
