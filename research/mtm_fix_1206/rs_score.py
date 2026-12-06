#!/usr/bin/env python3
"""MTM_FIX_1206 - cham lai SMALL_WAVE P1 (score_p1) / WAVE_TAPER (score_wt) bang thuoc gvz_mtm da sua (v2) hoac lich su (v1).
KHONG chay sim; chi doc printDone/sim.out SAN CO qua chinh ham cua script cham goc (loc start < C, cat te = C).
Cache MTM ghi vao w3/mtm_fix_1206/<study>_<mode>/ (KHONG dung/ghi cache cua script goc, tru v1 doc ban sao cache goc)."""
import argparse
import json
import logging
import os
import shutil
import sys
import time

import numpy as np
import pandas as pd

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
OUTW = "/home/ubuntu/claude_master/w3/mtm_fix_1206"
sys.path.insert(0, REPO + "/research/gvz")
import gvz_mtm as MT  # noqa: E402  (ban repo co _work_vision_v2)

CFG = {
    "p1": dict(path=REPO + "/research/swave_p1", mod="score_p1",
               arch="/home/ubuntu/claude_master/w3/swave_p1/score/SCORE_P1.json",
               cache="/home/ubuntu/claude_master/w3/swave_p1/state/score_mtm_cache.json"),
    "wt": dict(path=REPO + "/research/wave_taper", mod="score_wt",
               arch=REPO + "/docs/result/wave_taper/WT_SCORE_scorewt_raw.json",
               cache="/home/ubuntu/claude_master/w3/wave_taper/state/score_mtm_cache.json"),
}


def n_midnight(S, tag):
    d = S.legs_dev(tag)
    teu = d["te"] - pd.Timedelta(hours=7)
    return int(((teu == teu.dt.normalize()) & (d["te"] != S.CUT_LOCAL)).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", choices=sorted(CFG), required=True)
    ap.add_argument("--mode", choices=("v1", "v2"), required=True)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    c = CFG[a.study]
    sys.path.insert(0, c["path"])
    import importlib
    S = importlib.import_module(c["mod"])
    log = logging.getLogger("rs_" + a.study)
    assert S.R is MT.R and S.MT is MT
    t0 = time.time()
    arch = json.load(open(c["arch"]))
    base_tags, var_tags = arch["base"], arch["var"]
    S.W = os.path.join(OUTW, "%s_%s" % (a.study, a.mode))
    os.makedirs(os.path.join(S.W, "state"), exist_ok=True)
    if a.mode == "v1":
        MT.use_fix_midnight(False)
        shutil.copyfile(c["cache"], os.path.join(S.W, "state", "score_mtm_cache.json"))
    else:
        MT.use_fix_midnight(True)
    tags = list(base_tags.values()) + [t for d in var_tags.values() for t in d.values()]
    out, keys = S.score_tags(tags, a.workers)
    m7 = S.m7_check(base_tags, out)
    log.info("M7 (%s) %s worst %.3e", a.mode, m7["ok"], m7["worst_abs_pp"])
    res, pick = S.evaluate(base_tags, var_tags, out, keys)
    nm = {t: n_midnight(S, t) for t in tags}
    js = dict(study=a.study, mode=a.mode, work=MT.R._work.__name__, base=base_tags, var=var_tags, m7=m7, result=res,
              pick=pick, n_midnight_legs=nm, md5={t: out[t]["md5"] for t in out},
              dev={t: out[t]["mtm"]["dev"] for t in out})
    p = os.path.join(OUTW, "rs_%s_%s.json" % (a.study, a.mode))
    json.dump(js, open(p, "w"), indent=1, default=float)
    for v in res:
        log.info("%s %s PASS=%s n_pos=%s ci=%s p=%.4f holm_a=%.4f rej=%s med=%.4f", a.mode, v, res[v]["PASS"], res[v]["n_pos"],
                 [round(x, 4) for x in res[v]["ci90"]], res[v]["p_boot"], res[v]["holm_alpha"], res[v]["holm_reject"],
                 res[v]["dcalmar_med"])
    log.info("ghi %s (%.0fs)", p, time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
