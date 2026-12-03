#!/usr/bin/env python3
"""sw0_gate_all.py -- SW0.0 gate state for ALL 8 seeds without pred.bin for 7 seeds.

Background: ~/claude_master/1004 (pred.bin of S7,S13,S21,S99,S123,S777,S2024) was removed from
disk after WG0 (02/12). WG0 left authoritative per-minute gates in
~/claude_master/w3/wave/tmp/dots_<ARM>.npz (pass_any, pass_n, m, qm, full, best_r).
We combine those with the candidate/lock structure (cache SP15/SY15 + per-seed printDone
lock mask) to rebuild the requested gate_min table exactly for every derivable column.

Outputs:
  out/gate_min.parquet  seed,minute,n_cand,max_rq,n_pass,n_pass_min,book_full,n_held_top24,src
  out/v1_repro8.json    per-quarter pass/seen vs sim GATE-RATIO (V1)
  tmp/gate_<ARM>.npz    same arrays used downstream (P0.1)
A1 is recomputed from pred.bin (available) in tmp/gate_A1.npz by sw0_gate.py.
"""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wg0_lib as L  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
WG0TMP = "/home/ubuntu/claude_master/w3/wave/tmp"
ARMS = ["A1", "S7", "S13", "S21", "S99", "S123", "S777", "S2024"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.gate_all")


def structure(B, s2id):
    """Recreate ts/SP/SY/fi from the WG0 cache exactly as wg0_lib.build does (no pred needed)."""
    mts, fi = B["mts"], B["fi"]
    # wg0_lib.build: j=searchsorted(pts,mts); has=pts[j]==mts. For a1 all minutes have pred
    # (log 'khong p15 0'); pred grid == market grid minute. Use all market minutes.
    ts = mts.astype(np.int64)
    f = fi.astype(np.int64)
    SP = B["SP15"][f][:, :L.K]
    SY = B["SY15"][f][:, :L.K]
    return ts, SP, SY


def lock_of(arm, ts, SY, s2id):
    d, pmd5 = L.load_pd(L.SEEDS[arm]["tag"], s2id)
    lock = L.lock_mask(ts, SY, d)
    return lock, d, pmd5


def yq_of(ts):
    loc = pd.to_datetime(ts + L.TZ, unit="ms")
    return (loc.year * 10 + loc.quarter).to_numpy(), loc.year.to_numpy()


def sim_tot(sl):
    return dict(seen=sum(v[1] for v in sl["q"].values()), pass_=sum(v[0] for v in sl["q"].values()))


def one(arm, B, ts, SP, SY, s2id, yq):
    if arm == "A1" and os.path.exists(WS + "/tmp/gate_A1.npz"):
        g = np.load(WS + "/tmp/gate_A1.npz")
        assert np.array_equal(g["ts"], ts)
        d = dict(ts=ts, n_cand=g["n_cand"].astype(np.int32), n_held=g["n_held"].astype(np.int32),
                 max_rq=g["max_rq"], n_pass=g["n_pass"].astype(np.int32),
                 n_pass_min=g["n_pass_min"].astype(np.int8), book_full=g["book_full"].astype(np.int8),
                 qm=g["qm"], m=g["maxr"], src="recompute")
        log.info("A1: recomputed gate (tmp/gate_A1.npz)")
    else:
        z = np.load(WG0TMP + "/dots_%s.npz" % arm)
        assert np.array_equal(z["ts"], ts), "dots ts mismatch"
        full = z["full"].astype(bool)
        lock, dprint, pmd5 = lock_of(arm, ts, SY, s2id)
        spnan = np.isnan(SP)
        valid0 = ~spnan                       # p15 assumed finite (A1 log: khong p15 0)
        n_cand = (valid0 & ~lock).sum(1).astype(np.int32)
        n_held = lock.sum(1).astype(np.int32)
        qm = z["qm"].astype(np.float32)
        m = z["m"].astype(np.float32)
        max_rq = np.where(np.isfinite(m), m / np.where(qm > 0, qm, np.float32(1)), -np.inf).astype(np.float32)
        d = dict(ts=ts, n_cand=n_cand, n_held=n_held, max_rq=max_rq,
                 n_pass=z["pass_n"].astype(np.int32), n_pass_min=z["pass_any"].astype(np.int8),
                 book_full=full.astype(np.int8), qm=qm, m=m, src="wg0_dots+lock")
        log.info("%s: dots pass_n=%d full=%d lock=%d", arm, int(d["n_pass"].sum()), int(full.sum()),
                 int(n_held.sum()))
    # V1 quarterly
    sl = L.simlog(L.SEEDS[arm]["tag"])
    seen_slot = np.where(d["book_full"] == 0, d["n_cand"], 0).astype(np.int64)
    P = d["n_pass"]
    out = dict(arm=arm, tag=L.SEEDS[arm]["tag"], src=d["src"],
               total=dict(seen_off=int(seen_slot.sum()), seen_sim=sim_tot(sl)["seen"],
                          pass_off=int(P.sum()), pass_sim=sim_tot(sl)["pass_"]), quarter={})
    for (y, q) in L.QUARTERS:
        k = y * 10 + q
        s = yq == k
        po, so = int(P[s].sum()), int(seen_slot[s].sum())
        ps, ss = sl["q"].get(k, (0, 0))
        out["quarter"][k] = dict(pass_off=po, pass_sim=ps, seen_off=so, seen_sim=ss,
                                 dev_pass=((po - ps) / ps) if ps else None,
                                 dev_seen=((so - ss) / ss) if ss else None)
    vals = [abs(v["dev_pass"]) for v in out["quarter"].values() if v["dev_pass"] is not None]
    valss = [abs(v["dev_seen"]) for v in out["quarter"].values() if v["dev_seen"] is not None]
    out["max_abs_dev_pass"] = float(max(vals)) if vals else None
    out["max_abs_dev_seen"] = float(max(valss)) if valss else None
    out["ok"] = bool(out["max_abs_dev_pass"] <= 0.01 and out["max_abs_dev_seen"] <= 0.01)
    log.info("%s V1: pass %d/%d seen %d/%d maxdevP=%.3f maxdevS=%.4f ok=%s",
             arm, out["total"]["pass_off"], out["total"]["pass_sim"], out["total"]["seen_off"],
             out["total"]["seen_sim"], out["max_abs_dev_pass"], out["max_abs_dev_seen"], out["ok"])
    np.savez(WS + "/tmp/gate_%s_all.npz" % arm, **{k: v for k, v in d.items() if k != "ts"}, ts=ts)
    return out, d


def main():
    B = dict(np.load(WG0TMP + "/wg0_cand.npz"))
    s2id = L.s2id_map()
    ts, SP, SY = structure(B, s2id)
    yq, yr = yq_of(ts)
    assert int(ts.max()) < L.CUT
    schema = pa.schema([("seed", pa.string()), ("minute", pa.int64()), ("n_cand", pa.int32()),
                        ("max_rq", pa.float32()), ("n_pass", pa.int32()), ("n_pass_min", pa.int8()),
                        ("book_full", pa.int8()), ("n_held_top24", pa.int32()), ("src", pa.string())])
    outp = WS + "/out/gate_min.parquet"
    w = pq.ParquetWriter(outp, schema, compression="snappy")
    repro = {}
    tot_rows = 0
    for arm in ARMS:
        r, d = one(arm, B, ts, SP, SY, s2id, yq)
        repro[arm] = r
        n = len(ts)
        tbl = pa.table({
            "seed": pa.array(np.repeat(arm, n)),
            "minute": pa.array(ts),
            "n_cand": pa.array(d["n_cand"].astype(np.int32)),
            "max_rq": pa.array(d["max_rq"].astype(np.float32)),
            "n_pass": pa.array(d["n_pass"].astype(np.int32)),
            "n_pass_min": pa.array(d["n_pass_min"].astype(np.int8)),
            "book_full": pa.array(d["book_full"].astype(np.int8)),
            "n_held_top24": pa.array(d["n_held"].astype(np.int32)),
            "src": pa.array(np.repeat(d["src"], n)),
        }, schema=schema)
        w.write_table(tbl, row_group_size=1_500_000)
        tot_rows += n
        with open(WS + "/out/v1_repro8.json", "w") as f:
            json.dump(repro, f, indent=1, ensure_ascii=False)
        del tbl, d
    w.close()
    log.info("gate_min.parquet rows=%d size=%.1f MB", tot_rows, os.path.getsize(outp) / 2 ** 20)
    nok = sum(1 for v in repro.values() if v["ok"])
    log.info("V1 strict: %d/8 seed dat (WG0 chuan) -> %s", nok, "DAT" if nok >= 6 else "TRUOT")


if __name__ == "__main__":
    main()
