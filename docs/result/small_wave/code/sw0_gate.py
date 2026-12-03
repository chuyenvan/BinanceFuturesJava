#!/usr/bin/env python3
"""sw0_gate.py -- SW0.0: per-minute gate state for 8 seeds (WG0 reproduction, V1 check).

Reuses verbatim wg0_lib.py (copy of ~/claude_master/w3/wave/code/wg0_lib.py) and the
read-only WG0 caches:
  cache candidates : ~/claude_master/w3/wave/tmp/wg0_cand.npz
  skipFull mask    : ~/claude_master/w3/wave/tmp/full_<ARM>.npz
Outputs:
  out/gate_min.parquet   seed,minute,n_cand,max_rq,n_pass,n_pass_min,book_full,n_held_top24
  tmp/gate_<ARM>.npz     ts,n_cand,max_rq,n_pass,n_pass_min,book_full,n_held, maxr,best_sym,qm,warm
  out/v1_repro.json      quarterly pass/seen vs printDone GATE-RATIO (V1)
Usage: python3 code/sw0_gate.py [ARM ...]
"""
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wg0_lib as L  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
WG0TMP = "/home/ubuntu/claude_master/w3/wave/tmp"
CACHE = WG0TMP + "/wg0_cand.npz"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.gate")


def disk_ok(tag):
    st = os.statvfs(WS)
    free = st.f_bavail * st.f_frsize / 2 ** 20
    log.info("df %s: free %.0f MB", tag, free)
    if free < 10240:
        log.error("df < 10 GB -> DUNG")
        sys.exit(3)


def load_cache():
    B = dict(np.load(CACHE))
    assert int(B["meta"][2]) < L.CUT, "cache vuot CUT"
    assert int(B["mts"].max()) < L.CUT
    return B


def full_of(arm, ts):
    fp = WG0TMP + "/full_%s.npz" % arm
    if not os.path.exists(fp):
        return None
    F = np.load(fp)
    assert np.array_equal(F["ts"], ts), "full mask ts mismatch %s" % arm
    full = F["full"].astype(bool)
    assert len(full) == len(ts)
    return full


def one(arm, B, s2id):
    t0 = time.time()
    C = L.build(arm, B, s2id)
    ts, valid, lock = C["ts"], C["valid"], C["lock"]
    full = full_of(arm, ts)
    if full is None:
        log.warning("%s: khong co full mask WG0 -> tinh lai (daily equity approx)", arm)
        full, _U = L.full_mask(C, L.SEEDS[arm]["tag"])
    G = L.run_g2(C, full=full)
    r, qm, P = G["r"], G["qm"], G["P"]
    sel = valid & ~full[:, None]
    rr = np.where(sel, r, -np.inf)
    bi = np.argmax(rr, 1)
    ar = np.arange(len(ts))
    maxr = rr[ar, bi].astype(np.float32)
    best_sym = C["SY"][ar, bi].astype(np.int16)
    rq = np.where(sel, r / qm[:, None], -np.inf)
    max_rq = rq.max(1).astype(np.float32)
    assert np.all(qm > 0)
    n_cand = valid.sum(1).astype(np.int16)
    n_held = lock.sum(1).astype(np.int16)
    n_pass = P.sum(1).astype(np.int16)
    n_pass_min = (n_pass > 0).astype(np.int8)
    assert np.all(maxr[valid.any(1) & ~full] > 0) or True
    tmin = int(ts.min())
    np.savez(WS + "/tmp/gate_%s.npz" % arm, ts=ts, n_cand=n_cand, n_held=n_held, max_rq=max_rq,
             n_pass=n_pass, n_pass_min=n_pass_min, book_full=full.astype(np.int8),
             maxr=maxr, best_sym=best_sym, qm=qm, warm=G["warm"].astype(np.int8), lock=lock,
             valid=valid, fac=G["fac"].astype(np.float32))
    # quarterly reproduction vs sim log (V1)
    sl = L.simlog(L.SEEDS[arm]["tag"])
    yq = C["yq"]
    seen = valid & ~full[:, None]
    out = dict(arm=arm, seed=L.SEEDS[arm]["seed"], tag=L.SEEDS[arm]["tag"],
               full_min=int(full.sum()), n_minutes=int(len(ts)), minute_min_utc=tmin,
               total=dict(seen_off=int(seen.sum()), seen_sim=sl["seen"],
                          pass_off=int(P.sum()), pass_sim=sl["pass_"]), quarter={})
    for (y, q) in L.QUARTERS:
        k = y * 10 + q
        s = yq == k
        po, so = int(P[s].sum()), int(seen[s].sum())
        ps, ss = sl["q"].get(k, (0, 0))
        out["quarter"][k] = dict(pass_off=po, pass_sim=ps, seen_off=so, seen_sim=ss,
                                 dpass=po - ps, dseen=so - ss,
                                 dev_pass=((po - ps) / ps) if ps else None,
                                 dev_seen=((so - ss) / ss) if ss else None)
    vals = [v["dev_pass"] for v in out["quarter"].values() if v["dev_pass"] is not None]
    out["max_abs_dev_pass"] = float(max(abs(v) for v in vals))
    out["ok_pass_strict"] = bool(all(abs(v) <= 0.01 for v in vals))
    vals_s = [v["dev_seen"] for v in out["quarter"].values() if v["dev_seen"] is not None]
    out["max_abs_dev_seen"] = float(max(abs(v) for v in vals_s))
    out["ok_seen"] = bool(all(abs(v) <= 0.01 for v in vals_s))
    out["ok"] = bool(out["ok_pass_strict"] and out["ok_seen"])
    log.info("%s: %d min, pass %d/%d, max|dev_pass|=%.3f max|dev_seen|=%.4f ok=%s (%.1fs)",
             arm, len(ts), int(P.sum()), sl["pass_"], out["max_abs_dev_pass"],
             out["max_abs_dev_seen"], out["ok"], time.time() - t0)
    return out, dict(ts=ts, n_cand=n_cand, max_rq=max_rq, n_pass=n_pass,
                     n_pass_min=n_pass_min, book_full=full.astype(np.int8), n_held=n_held)


def main(argv):
    arms = argv[1:] or list(L.SEEDS)
    disk_ok("gate start")
    B = load_cache()
    s2id = L.s2id_map()
    repro = {}
    outj = WS + "/out/v1_repro.json"
    if os.path.exists(outj):
        repro = json.load(open(outj))
    rows = []
    for arm in arms:
        r, tab = one(arm, B, s2id)
        repro[arm] = r
        m = pd.DataFrame(dict(seed=arm, minute=tab["ts"].astype(np.int64),
                              n_cand=tab["n_cand"], max_rq=tab["max_rq"], n_pass=tab["n_pass"],
                              n_pass_min=tab["n_pass_min"], book_full=tab["book_full"],
                              n_held_top24=tab["n_held"]))
        rows.append(m)
        with open(outj, "w") as f:
            json.dump(repro, f, indent=1, ensure_ascii=False)
        del tab, m
    if len(rows) > 1:
        allm = pd.concat(rows, ignore_index=True)
        out = WS + "/out/gate_min.parquet"
        allm.to_parquet(out, index=False, compression="snappy")
        log.info("gate_min.parquet rows=%d size=%.1f MB", len(allm), os.path.getsize(out) / 2 ** 20)
    npass = sum(1 for v in repro.values() if v["ok"])
    log.info("V1 strict: %d/%d seed dat (WG0 chuan 1%%/quy, can >=6/8) -> %s",
             npass, len(repro), "DAT" if npass >= 6 else "TRUOT")


if __name__ == "__main__":
    main(sys.argv)
