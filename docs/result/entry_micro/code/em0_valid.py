#!/usr/bin/env python3
"""em0_valid.py -- EM0.5 kiem hop le V1..V6 (chay TRUOC khi doc so trong REPORT).
Xuat out/valid.json, out/v6_samples.json.
"""
import glob
import json
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402
import em0_timing as TIM  # noqa: E402
import em0_flow as FLOW  # noqa: E402

log = logging.getLogger("em0_valid")


def v1():
    out = {}
    for kind in ("agg", "kl"):
        s = json.load(open(C.OUT + "/fetch_%s_summary.json" % kind))
        n_ok = int(s["st"].get("ok", 0) + s["st"].get("cached", 0))
        out[kind] = dict(n_jobs=s["n"], n_ok=n_ok, n_bad_sha=len(s["bad_sha"]), n_no_sha=s["n_no_sha"],
                         n_missing=s["n_missing"], missing=s["missing"], downloaded_bytes=s["downloaded_bytes"],
                         sha_ok_all=bool(len(s["bad_sha"]) == 0))
    out["pass"] = bool(out["agg"]["sha_ok_all"] and out["kl"]["sha_ok_all"])
    return out


def v3_v4():
    ev = pd.read_parquet(C.OUT + "/events.parquet")
    legs = pd.read_parquet(C.OUT + "/flow_legs.parquet")
    K = {}
    for sym in sorted(ev["sym"].unique()):
        K[sym] = FLOW.load_kl_sym(sym)
    rows = []
    for e in ev.itertuples():
        k = K.get(e.sym)
        if k is None:
            continue
        pos = np.searchsorted(k["t"], e.s_ms)
        if pos < len(k["t"]) and k["t"][pos] == e.s_ms:
            rows.append((e.eid, e.sym, int(e.s_ms), float(k["c"][pos]), e.N))
    M = pd.DataFrame(rows, columns=["eid", "sym", "s_ms", "kl_close", "N"])
    T = pd.read_parquet(C.OUT + "/timing_events.parquet")[["eid", "close_M"]]
    M = M.merge(T, on="eid", how="inner")
    ok = M["close_M"].notna() & M["kl_close"].notna() & (M["kl_close"] > 0)
    rel = (M.loc[ok, "close_M"] / M.loc[ok, "kl_close"] - 1).abs()
    v3 = dict(n=int(ok.sum()), n_ev=int(len(M)), share_le_1e6=float((rel <= 1e-6).mean()),
              p50=float(rel.median()), p95=float(rel.quantile(.95)), max=float(rel.max()),
              pass_85=bool((rel <= 1e-6).mean() >= 0.85))
    # V4
    a1 = legs[legs["seed"] == C.SEED_MAIN].merge(M[["eid", "kl_close"]], on="eid", how="inner")
    a1 = a1.merge(T, on="eid", how="inner")
    r = a1["entry"] / a1["close_M"]
    r = r[np.isfinite(r)]
    v4 = dict(n=int(len(r)), p5=float(r.quantile(.05)), p50=float(r.median()), p95=float(r.quantile(.95)),
              mean=float(r.mean()), share_gt1=float((r > 1).mean()), share_lt099=float((r < 0.99).mean()),
              share_gt101=float((r > 1.01).mean()), min=float(r.min()), max=float(r.max()))
    return v3, v4


def v6():
    ev = pd.read_parquet(C.OUT + "/events.parquet")
    T = pd.read_parquet(C.OUT + "/timing_events.parquet")
    good = T[T["flag"].isin(["ok", "thin"])]
    evm = ev.merge(good[["eid"]], on="eid")
    rng = np.random.default_rng(20261203)
    pick = evm.iloc[rng.choice(len(evm), size=3, replace=False)]
    agg = {}
    samples = []
    for e in pick.itertuples():
        if e.sym not in agg:
            agg[e.sym] = TIM.load_agg_sym(e.sym)
        A = agg[e.sym]
        lo = np.searchsorted(A["t"], e.s_ms + C.MN, "left")
        hi = np.searchsorted(A["t"], e.s_ms + 150 * C.S, "right")
        t, p, q, m = A["t"][lo:hi], A["p"][lo:hi], A["q"][lo:hi], A["m"][lo:hi]
        cM = A["close"].get(int(e.eid), np.nan)
        rec = dict(eid=int(e.eid), sym=e.sym, s_ms=int(e.s_ms), close_M=float(cM), N=float(e.N), taus={})
        for tau in (64.5, 66.5):
            st = e.s_ms + int(round((tau + 0.25) * 1000))
            Pv, fl = TIM.fill(t, p, q, m, st, float(e.N))
            # in cac print taker-mua da dung
            i0 = np.searchsorted(t, st, "left")
            ii = np.flatnonzero(~m[i0:]) + i0
            used = []
            accN = 0.0
            for j in ii:
                used.append(dict(t=int(t[j]), p=float(p[j]), q=float(q[j]), m=bool(m[j])))
                accN += p[j] * q[j]
                if accN >= e.N or t[j] > st + 30000:
                    break
            rec["taus"]["%.1f" % tau] = dict(start=int(st), P=float(Pv), flag=fl,
                                             c_bps=float((Pv / cM - 1) * 1e4), n_used=len(used), prints=used)
        samples.append(rec)
    return dict(seed=20261203, n=3, samples=samples)


def main():
    v1r = v1()
    v3r, v4r = v3_v4()
    v6r = v6()
    tj = json.load(open(C.OUT + "/timing.json"))
    fj = json.load(open(C.OUT + "/flow.json"))
    v2 = dict(has_tb_now30=tj["v2_has_tb_now30"], pass_events=bool(tj["v2_has_tb_now30"] >= 0.98),
              f1_legs=fj["v2_f1_legs"], pass_f1_legs=bool(fj["v2_f1_legs"] >= 0.95),
              f1_events=fj["v2_f1_events"], f2_events=fj["v2_f2_events"])
    v2["pass"] = bool(v2["pass_events"] and v2["pass_f1_legs"])
    # V5: do trong test_em0.py; o day chay lai bang chung
    sys.path.insert(0, C.W + "/code")
    import test_em0
    v5 = test_em0.v5_causality()
    out = dict(V1=v1r, V2=v2, V3=v3r, V4=v4r, V5=v5, V6=dict(seed=v6r["seed"], n=v6r["n"],
                                                             events=[dict(eid=s["eid"], sym=s["sym"], s_ms=s["s_ms"])
                                                                     for s in v6r["samples"]]))
    out["all_pass"] = bool(v1r["pass"] and v2["pass"] and v3r["pass_85"] and v5["pass_"])
    with open(C.OUT + "/valid.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    with open(C.OUT + "/v6_samples.json", "w") as f:
        json.dump(v6r, f, indent=1, default=float)
    log.info("V1 sha_all %s ; V2 tb %.4f f1_legs %.4f ; V3 %.4f (pass %s) ; V4 n %d p50 %.5f ; V5 %s",
             v1r["pass"], v2["has_tb_now30"], v2["f1_legs"], v3r["share_le_1e6"], v3r["pass_85"], v4r["n"],
             v4r["p50"], v5["pass_"])
    log.info("V6: %s", [(s["sym"], s["s_ms"]) for s in v6r["samples"]])


if __name__ == "__main__":
    main()
