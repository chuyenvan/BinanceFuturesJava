#!/usr/bin/env python3
"""em0_flow.py -- EM0.4 FLOW_TILT.
F1 tss15 = 1 - 2*sum(tbq)/sum(q) tren nen M-14..M.
F2 sellz = ln sum(q-tbq) tren M-14..M - ln(median tong 15' truot cua (q-tbq) trong 7 ngay truoc: M-10094..M-15).
Ket qua: profit (ROI %) dong a1 la CHAN DAU cum. z nhan qua (mo rong, >=200 chan). IC Spearman.
Xuat out/flow.json + out/flow_legs.parquet.
"""
import glob
import json
import logging
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402

log = logging.getLogger("em0_flow")
B_BOOT, SEED_BOOT = 2000, 20261203
N_BASE = 10080          # 7 ngay * 1440
WIN15 = 15


def load_kl_sym(sym):
    fs = sorted(glob.glob(C.OUT + "/kl/%s_*.npz" % sym))
    if not fs:
        return None
    T, Cc, Q, TB = [], [], [], []
    for f in fs:
        z = np.load(f)
        T.append(z["t"]); Cc.append(z["c"]); Q.append(z["q"]); TB.append(z["tbq"])
    t = np.concatenate(T)
    o = np.argsort(t, kind="stable")
    t = t[o]
    assert C.assert_market_ts(t)
    return dict(t=t, c=np.concatenate(Cc)[o], q=np.concatenate(Q)[o], tbq=np.concatenate(TB)[o])


def flow_feat(K, s):
    """Tra (F1,F2,detail) cho su kien tai s (ms UTC). Chi dung nen <= M (open_time <= s)."""
    if K is None:
        return np.nan, np.nan, dict(reason="nokl")
    kt = K["t"]
    # 15 nen M-14..M
    tt = s - 14 * C.MN + np.arange(15, dtype=np.int64) * C.MN
    i0 = np.searchsorted(kt, tt[0], "left")
    if i0 + 15 > len(kt) or not np.array_equal(kt[i0:i0 + 15], tt):
        # cho phep thieu: dem
        pos = np.searchsorted(kt, tt)
        ok = (pos < len(kt)) & (kt[np.minimum(pos, len(kt) - 1)] == tt)
        return np.nan, np.nan, dict(reason="f1_missing", n_missing=int((~ok).sum()))
    q = K["q"][i0:i0 + 15]; tbq = K["tbq"][i0:i0 + 15]
    sq, stb = float(q.sum()), float(tbq.sum())
    F1 = 1.0 - 2.0 * stb / sq if sq > 0 else np.nan
    num15 = sq - stb
    # cua so 7 ngay: M-10094..M-15 (10080 nen, ket thuc truoc cua so 15' hien tai 15 phut)
    tb = s - 10094 * C.MN + np.arange(N_BASE, dtype=np.int64) * C.MN
    j0 = np.searchsorted(kt, tb[0], "left")
    cand = kt[j0:j0 + N_BASE]
    x = np.full(N_BASE, np.nan)
    if len(cand):
        pos = np.searchsorted(tb, cand)
        ok = (pos < N_BASE) & (tb[np.minimum(pos, N_BASE - 1)] == cand)
        x[pos[ok]] = (K["q"][j0:j0 + N_BASE][ok] - K["tbq"][j0:j0 + N_BASE][ok])
    miss = float(np.isnan(x).mean())
    if miss > 0.20 or num15 <= 0:
        return F1, np.nan, dict(reason="f2_missing", miss=miss, num15=num15)
    roll = pd.Series(x).rolling(WIN15).sum().to_numpy()
    rv = roll[np.isfinite(roll)]
    if len(rv) == 0:
        return F1, np.nan, dict(reason="f2_nomed", miss=miss)
    med = float(np.median(rv))
    F2 = np.log(num15) - np.log(med) if med > 0 else np.nan
    return F1, F2, dict(reason="ok", miss=miss, med=med, n_roll=int(len(rv)))


def causal_z(F):
    """z_t=(F_t-mean truoc)/sd truoc, mo rong, >=200 chan truoc."""
    F = np.asarray(F, float)
    n = len(F)
    z = np.full(n, np.nan)
    cs = np.nancumsum(np.where(np.isfinite(F), F, 0.0))
    cnt = np.cumsum(np.isfinite(F))
    cs2 = np.nancumsum(np.where(np.isfinite(F), F, 0.0) ** 2)
    for i in range(n):
        k = cnt[i - 1] if i > 0 else 0
        if k >= 200:
            m = cs[i - 1] / k
            var = max(cs2[i - 1] / k - m * m, 0.0)
            sd = np.sqrt(var * k / (k - 1)) if k > 1 else np.nan
            if sd > 0 and np.isfinite(F[i]):
                z[i] = (F[i] - m) / sd
    return z


def ic_boot(F, Y, day, rng):
    F = np.asarray(F, float); Y = np.asarray(Y, float); day = np.asarray(day)
    ok = np.isfinite(F) & np.isfinite(Y)
    F, Y, day = F[ok], Y[ok], day[ok]
    if len(F) < 20 or np.std(F) == 0 or np.std(Y) == 0:
        return dict(n=int(len(F)), ic=np.nan, lo025=np.nan, lo05=np.nan, p_le0=np.nan, boot=[])
    ic = float(spearmanr(F, Y).statistic)
    u = np.unique(day)
    grp = {d: np.flatnonzero(day == d) for d in u}
    boot = np.empty(B_BOOT)
    for b in range(B_BOOT):
        pick = rng.integers(0, len(u), len(u))
        idx = np.concatenate([grp[u[k]] for k in pick])
        Fb, Yb = F[idx], Y[idx]
        boot[b] = spearmanr(Fb, Yb).statistic
    boot = boot[np.isfinite(boot)]
    return dict(n=int(len(F)), n_day=int(len(u)), ic=ic,
                lo025=float(np.percentile(boot, 2.5)), lo05=float(np.percentile(boot, 5.0)),
                hi95=float(np.percentile(boot, 95.0)),
                p_le0=float((1 + (boot <= 0).sum()) / (len(boot) + 1)), boot=boot)


def main():
    ev = pd.read_parquet(C.OUT + "/events.parquet")
    legs = pd.read_parquet(C.OUT + "/legs.parquet")
    log.info("events %d legs %d", len(ev), len(legs))
    K = {}
    for sym in sorted(ev["sym"].unique()):
        K[sym] = load_kl_sym(sym)
    # tinh F cho tung event
    feat = {}
    miss_reason = {}
    for e in ev.itertuples():
        F1, F2, det = flow_feat(K.get(e.sym), int(e.s_ms))
        feat[(e.sym, int(e.s_ms))] = (F1, F2)
        miss_reason[det["reason"]] = miss_reason.get(det["reason"], 0) + 1
    ev = ev.copy()
    ev["F1"] = [feat[(r.sym, int(r.s_ms))][0] for r in ev.itertuples()]
    ev["F2"] = [feat[(r.sym, int(r.s_ms))][1] for r in ev.itertuples()]
    legs = legs.merge(ev[["sym", "s_ms", "F1", "F2", "eid"]], on=["sym", "s_ms"], how="left")
    legs.to_parquet(C.OUT + "/flow_legs.parquet", index=False)
    a1 = legs[(legs["seed"] == C.SEED_MAIN) & legs["is_first"]].sort_values(["s_ms", "sym"]).reset_index(drop=True)
    a1["day"] = C.day_index(a1["s_ms"].to_numpy())
    # mau chinh
    S = a1[(a1["period"].isin(["2022", "2023", "2024H1"]))].copy()
    rng = np.random.default_rng(SEED_BOOT)
    out = dict(n_events=int(len(ev)), n_legs=int(len(legs)),
               v2_f1_events=float(ev["F1"].notna().mean()), v2_f1_legs=float(legs["F1"].notna().mean()),
               v2_f2_events=float(ev["F2"].notna().mean()),
               feat_missing=miss_reason, sample_n=int(len(S)),
               sample_by_period=S["period"].value_counts().to_dict())
    res = {}
    for nm in ("F1", "F2"):
        d = ic_boot(S[nm], S["profit"], S["day"], rng)
        boot = d.pop("boot")
        e = dict(pooled=d)
        # tung ky
        e["by_period"] = {}
        for p in ("2022", "2023", "2024H1"):
            g = S[S["period"] == p]
            e["by_period"][p] = dict(n=int(len(g)), ic=float(spearmanr(g[nm], g["profit"], nan_policy="omit").statistic)
                                     if g[nm].notna().sum() > 5 else np.nan,
                                     n_valid=int(g[nm].notna().sum()))
        # (c) bo 5% chan lai nhat
        k = int(np.floor(0.05 * len(S)))
        cut = S[nm].notna() & S["profit"].notna()
        thr = S.loc[cut, "profit"].nlargest(k).min() if k > 0 else np.inf
        S2 = S[~(S["profit"] >= thr)] if k > 0 else S
        e["drop_top5"] = dict(n=int(len(S2)), ic=float(spearmanr(S2[nm], S2["profit"], nan_policy="omit").statistic),
                              thr=float(thr) if np.isfinite(thr) else None)
        # (d) trung thong tin
        e["corr_pred15m"] = float(spearmanr(S[nm], S["pred15m"], nan_policy="omit").statistic)
        e["corr_symbolPred"] = float(spearmanr(S[nm], S["symbolPred"], nan_policy="omit").statistic)
        # robustness 8 seed
        rb = {}
        for sd in C.SEEDS:
            g = legs[(legs["seed"] == sd) & legs["is_first"] & legs["period"].isin(["2022", "2023", "2024H1"])]
            if g[nm].notna().sum() > 20:
                rb[sd] = dict(n=int(g[nm].notna().sum()), ic=float(spearmanr(g[nm], g["profit"], nan_policy="omit").statistic))
        e["robust_seed"] = rb
        e["boot"] = boot.tolist()
        res[nm] = e
    # Holm (m=2)
    ps = sorted([(res[nm]["pooled"]["p_le0"], nm) for nm in ("F1", "F2")])
    for rank, (p, nm) in enumerate(ps):
        alpha = 0.05 / (2 - rank)
        q = res[nm]["pooled"]["lo025"] if rank == 0 else res[nm]["pooled"]["lo05"]
        res[nm]["holm_alpha"] = alpha
        res[nm]["holm_lower_bound"] = q
        a = res[nm]["pooled"]["ic"] > 0 and q > 0
        b = all(np.isfinite(res[nm]["by_period"][pp]["ic"]) and res[nm]["by_period"][pp]["ic"] > 0
                for pp in ("2022", "2023", "2024H1"))
        c = np.isfinite(res[nm]["drop_top5"]["ic"]) and res[nm]["drop_top5"]["ic"] > 0
        res[nm]["pass_a"] = bool(a)
        res[nm]["pass_b"] = bool(b)
        res[nm]["pass_c"] = bool(c)
        res[nm]["PASS_P0"] = bool(a and b and c)
        res[nm]["dup_info"] = bool(max(abs(res[nm]["corr_pred15m"]), abs(res[nm]["corr_symbolPred"])) > 0.5)
    out["features"] = res
    # tilt mo ta (a1, chi chan dau)
    a1 = a1.sort_values(["s_ms", "sym"]).reset_index(drop=True)
    for nm in ("F1", "F2"):
        z = causal_z(a1[nm].to_numpy())
        a1["z_" + nm] = z
        w = np.clip(1 + 0.5 * np.nan_to_num(z), 0.5, 1.5)
        a1["w_" + nm] = w
        d = {}
        for p in C.PERIODS:
            m = a1["period"].to_numpy() == p
            d[p] = dict(base_pnl=float(a1.loc[m, "pnl"].sum()),
                        dpnl=float(((w[m] - 1) * a1.loc[m, "pnl"]).sum()),
                        n=int(m.sum()), n_z=int(np.isfinite(z[m]).sum()))
        m = a1["period"].isin(["2022", "2023", "2024H1"]).to_numpy()
        out["tilt_" + nm] = dict(by_period=d, pooled=dict(
            base_pnl=float(a1.loc[m, "pnl"].sum()), dpnl=float(((w[m] - 1) * a1.loc[m, "pnl"]).sum()), n=int(m.sum())))
    a1.to_parquet(C.OUT + "/flow_a1.parquet", index=False)
    with open(C.OUT + "/flow.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    for nm in ("F1", "F2"):
        r = res[nm]
        log.info("%s IC %.4f CI[%.4f,%.4f] p_le0 %.4f pass a/b/c %s/%s/%s PASS %s", nm, r["pooled"]["ic"],
                 r["pooled"]["lo025"], r["pooled"]["hi95"], r["pooled"]["p_le0"], r["pass_a"], r["pass_b"],
                 r["pass_c"], r["PASS_P0"])
    log.info("F1 missing events %.3f legs %.3f F2 events %.3f", out["v2_f1_events"], out["v2_f1_legs"],
             out["v2_f2_events"])


if __name__ == "__main__":
    main()
