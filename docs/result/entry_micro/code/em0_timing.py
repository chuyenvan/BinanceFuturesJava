#!/usr/bin/env python3
"""em0_timing.py -- EM0.3 TIMING_FIN. c(tau)=P(tau)/close_M-1 (bps); Delta=c(66.5)-c(64.5).
P(tau): VWAP print taker-mua tu tau+L, du notional N (3s, noi 30s 'thin', thieu 'short').
CI90 bootstrap cum ngay +07 2000 lan seed 20261203. Xuat out/timing.json + out/timing_events.parquet.
"""
import glob
import json
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402

log = logging.getLogger("em0_timing")
TAUS = (61.5, 62.0, 63.0, 64.0, 64.5, 65.0, 66.5, 68.0, 70.0, 75.0, 90.0, 120.0)
L_MAIN = 0.25
L_SENS = 0.10
L_ALT = 0.50
B_BOOT, SEED_BOOT = 2000, 20261203
CI = (5.0, 95.0)


def load_agg_sym(sym):
    fs = sorted(glob.glob(C.OUT + "/agg/%s_*.npz" % sym))
    if not fs:
        return None
    T, P, Q, M = [], [], [], []
    close = {}
    for f in fs:
        z = np.load(f)
        T.append(z["t"]); P.append(z["p"]); Q.append(z["q"]); M.append(z["m"])
        for eid, ct, cp in zip(z["close_eid"], z["close_t"], z["close_p"]):
            if ct >= 0:
                close[int(eid)] = float(cp)
    t = np.concatenate(T); p = np.concatenate(P); q = np.concatenate(Q); m = np.concatenate(M)
    o = np.argsort(t, kind="stable")
    t, p, q, m = t[o], p[o], q[o], m[o]
    assert C.assert_market_ts(t)
    return dict(t=t, p=p, q=q, m=m, close=close)


def fill(t, p, q, m, start, N):
    """Tra (P, flag). P=NaN,flag=noprint neu khong co print taker-mua."""
    lo = np.searchsorted(t, start, "left")
    hi3 = np.searchsorted(t, start + 3000, "right")
    hi30 = np.searchsorted(t, start + 30000, "right")

    def prep(hi):
        ii = np.flatnonzero(~m[lo:hi]) + lo
        if len(ii) == 0:
            return None
        pq = p[ii] * q[ii]
        return ii, np.cumsum(pq), np.cumsum(q[ii])

    B3 = prep(hi3)
    if B3 is not None and B3[1][-1] >= N:
        B, flag = B3, "ok"
    else:
        B30 = prep(hi30)
        if B30 is None:
            return np.nan, "noprint"
        if B30[1][-1] < N:
            ii, cq, cqty = B30
            F = float(cq[-1]); qu = float(cqty[-1]); pmax = float(p[ii].max())
            return N / (qu + (N - F) / pmax), "short"
        B, flag = B30, "thin"
    ii, cq, cqty = B
    k = int(np.searchsorted(cq, N, "left"))
    prevF = float(cq[k - 1]) if k > 0 else 0.0
    prevQ = float(cqty[k - 1]) if k > 0 else 0.0
    pk = float(p[ii[k]])
    return N / (prevQ + (N - prevF) / pk), flag


def main():
    C.ensure_dirs()
    ev = pd.read_parquet(C.OUT + "/events.parquet")
    log.info("events %d syms %d", len(ev), ev["sym"].nunique())
    agg = {}
    rows = []
    nclose = 0
    for i, sym in enumerate(sorted(ev["sym"].unique())):
        A = load_agg_sym(sym)
        if A is None:
            agg[sym] = None
            continue
        agg[sym] = A
        nclose += len(A["close"])
        if i % 50 == 0:
            log.info("load agg %d %s t=%d close=%d", i, sym, len(A["t"]), len(A["close"]))
    ev = ev.set_index(["sym", "s_ms"])
    for sym, s in ev.index:
        A = agg.get(sym)
        N = float(ev.loc[(sym, s), "N"])
        eid = int(ev.loc[(sym, s), "eid"])
        if A is None:
            rows.append(dict(eid=eid, sym=sym, s_ms=int(s), N=N, close_M=np.nan, flags="noagg"))
            continue
        # window prints
        lo = np.searchsorted(A["t"], s + C.MN, "left")
        hi = np.searchsorted(A["t"], s + 150 * C.S, "right")
        t, p, q, m = A["t"][lo:hi], A["p"][lo:hi], A["q"][lo:hi], A["m"][lo:hi]
        cM = A["close"].get(eid, np.nan)
        rec = dict(eid=eid, sym=sym, s_ms=int(s), N=N, close_M=cM)
        if not np.isfinite(cM) or len(t) == 0:
            rec["flags"] = "nocM" if not np.isfinite(cM) else "nowin"
            rows.append(rec)
            continue
        c = {}
        flag = None
        for tau in TAUS:
            st = s + int(round((tau + L_MAIN) * 1000))
            Pv, fl = fill(t, p, q, m, st, N)
            c[tau] = (Pv / cM - 1.0) * 1e4 if np.isfinite(Pv) else np.nan
            if tau == 64.5 or tau == 66.5:
                flag = fl
        rec.update({"c_%.1f" % tau: c[tau] for tau in TAUS})
        for L, nm in ((L_SENS, "010"), (L_ALT, "050")):
            for tau in (64.5, 66.5):
                st = s + int(round((tau + L) * 1000))
                Pv, fl = fill(t, p, q, m, st, N)
                c["%.1f_%s" % (tau, nm)] = (Pv / cM - 1.0) * 1e4 if np.isfinite(Pv) else np.nan
                if np.isfinite(Pv):
                    rec["flag_%s" % nm] = fl
        rec["d_main"] = c[66.5] - c[64.5]
        rec["d_010"] = c["66.5_010"] - c["64.5_010"]
        rec["d_050"] = c["66.5_050"] - c["64.5_050"]
        rec["flag"] = flag if flag is not None else "noprint"
        # taker-buy trong [tau_now, tau_now+30s]
        i0 = np.searchsorted(t, s + C.DEC_OFF_NOW, "left")
        i1 = np.searchsorted(t, s + C.DEC_OFF_NOW + 30000, "right")
        rec["has_tb_now30"] = bool((~m[i0:i1]).any())
        rows.append(rec)
        if i % 300 == 0:
            log.info("timing %d/%d %s", i, len(ev), sym)
    R = pd.DataFrame(rows)
    R["period"] = [C.period_of(x) for x in R["s_ms"]]
    R["day"] = C.day_index(R["s_ms"].to_numpy())
    R.to_parquet(C.OUT + "/timing_events.parquet", index=False)

    rng = np.random.default_rng(SEED_BOOT)
    out = dict(taus=list(TAUS), L_main=L_MAIN, L_sens=L_SENS, L_alt=L_ALT, n_events=int(len(R)),
               n_noagg=int((R.get("flags") == "noagg").sum()) if "flags" in R else 0,
               flags=R["flag"].value_counts(dropna=False).to_dict())
    # coverage V2a
    okv = R[R["flag"].isin(["ok", "thin", "short"])]
    out["v2_has_tb_now30"] = float(R["has_tb_now30"].mean())
    out["n_close_M"] = int(R["close_M"].notna().sum())
    # curve + Delta theo ky
    def stat(g, col):
        v = g[col].to_numpy(float)
        v = v[np.isfinite(v)]
        if len(v) == 0:
            return dict(n=0, mean=np.nan, lo=np.nan, hi=np.nan)
        days = g.loc[np.isfinite(g[col]), "day"].to_numpy()
        u = np.unique(days)
        sumd = np.array([v[days == d].sum() for d in u])
        cntd = np.array([(days == d).sum() for d in u])
        idx = rng.integers(0, len(u), size=(B_BOOT, len(u)))
        bm = sumd[idx].sum(1) / cntd[idx].sum(1)
        return dict(n=int(len(v)), mean=float(v.mean()), lo=float(np.percentile(bm, CI[0])),
                    hi=float(np.percentile(bm, CI[1])), n_day=int(len(u)),
                    boot_ge0=float((bm > 0).mean()), boot=np.sort(bm))
    per = {}
    for p in C.PERIODS:
        g = R[R["period"] == p]
        d = stat(g, "d_main")
        per[p] = d
        per[p]["curve"] = {("%.1f" % tau): stat(g, "c_%.1f" % tau)["mean"] for tau in TAUS}
        per[p]["d_010"] = stat(g, "d_010")["mean"]
        per[p]["d_050"] = stat(g, "d_050")["mean"]
        per[p]["flags"] = g["flag"].value_counts(dropna=False).to_dict()
    pooled = stat(R, "d_main")
    per["POOLED"] = pooled
    per["POOLED"]["curve"] = {("%.1f" % tau): stat(R, "c_%.1f" % tau)["mean"] for tau in TAUS}
    per["POOLED"]["d_010"] = stat(R, "d_010")["mean"]
    per["POOLED"]["d_050"] = stat(R, "d_050")["mean"]
    per["POOLED"]["flags"] = R["flag"].value_counts(dropna=False).to_dict()
    out["by_period"] = {k: {kk: (vv if kk != "boot" else vv.tolist()) for kk, vv in v.items()}
                        for k, v in per.items()}
    # dieu kien
    npos = sum(1 for p in C.PERIODS if np.isfinite(per[p]["mean"]) and per[p]["mean"] > 0)
    legs = pd.read_parquet(C.OUT + "/legs.parquet")
    a1 = legs[legs["seed"] == C.SEED_MAIN]
    S_not = float(a1["margin"].sum())
    S_pnl = float(a1["pnl"].sum())
    mean_d = float(pooled["mean"])
    gain_lit = mean_d / 1e4 * S_not
    gain_ev = float(np.nansum(R["d_main"].to_numpy(float) / 1e4 * R["N"].to_numpy(float)))
    out["cond"] = dict(
        a_mean=mean_d, a_lo=pooled["lo"], a_pass=bool(mean_d >= 2.0 and pooled["lo"] > 0),
        b_npos=npos, b_pass=bool(npos >= 3),
        c_d050=per["POOLED"]["d_050"], c_pass=bool(np.isfinite(per["POOLED"]["d_050"]) and per["POOLED"]["d_050"] > 0),
        d_S_notional_a1=S_not, d_S_pnl_a1=S_pnl, d_mean=mean_d, d_gain_usd_literal=gain_lit,
        d_thresh_usd=0.01 * S_pnl, d_pass=bool(gain_lit >= 0.01 * S_pnl),
        d_gain_usd_eventweight=gain_ev, d_pass_eventweight=bool(gain_ev >= 0.01 * S_pnl),
        go=bool(mean_d >= 2.0 and pooled["lo"] > 0 and npos >= 3
                and np.isfinite(per["POOLED"]["d_050"]) and per["POOLED"]["d_050"] > 0
                and gain_lit >= 0.01 * S_pnl))
    with open(C.OUT + "/timing.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    log.info("TIMING pooled mean %.3f CI90 [%.3f, %.3f] npos %d d050 %.3f go %s", mean_d, pooled["lo"],
             pooled["hi"], npos, per["POOLED"]["d_050"], out["cond"]["go"])
    for p in C.PERIODS:
        log.info("%s mean %.3f [%.3f,%.3f] n %d", p, per[p]["mean"], per[p]["lo"], per[p]["hi"], per[p]["n"])


if __name__ == "__main__":
    main()
