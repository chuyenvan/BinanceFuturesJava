#!/usr/bin/env python3
"""A1 DOC LAP cho SLIP_MODEL_1206 (PREREG_SLIP_MODEL_1206 @ 4423ee8e, sha256 4f740573).
Tu tinh lai: vol_rel/part/slip 62 fill tu Vision daily cuc bo + fills csv; QuantReg q0,5/q0,8 M1/M2; MAE LOO; Spearman;
ap DEV 8 seed tsx-x14-* (leg start < 2024-07-01 +07, nen open_time = start); chi phi bac 1; MTM gvz v2 use_fix_midnight(True)
qua score_wt + ham slip_sens (ArrState/metrics/waves_of/active_array/crash_share); bootstrap C2 dung chu (RNG A1 khac).
Khong in noi dung nen; chi so tong hop. Viet TRUOC khi doc slip_model.py cua tac gia.
"""
import argparse
import io
import json
import logging
import os
import sys
import time
import zipfile

import numpy as np
import pandas as pd

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
sys.path.insert(0, REPO + "/research/slip_sens_1206")
sys.path.insert(0, REPO + "/research/wave_taper")
import slip_sens as SS  # noqa: E402  (import -> patch R.MTMState = ArrState)

SW, MT, R = SS.SW, SS.MT, SS.R
log = logging.getLogger("a1_slip_model")

PREREG = REPO + "/docs/prereg/PREREG_SLIP_MODEL_1206.md"
PREREG_SHA8 = "4f740573"
FILLS = REPO + "/docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv"
VISION = "/home/ubuntu/claude_master/parity_v11w/vision/klines_1m"
DEV_BARS = "/home/ubuntu/claude_master/w3/slip_model_1206/dev_bars.parquet"
SS_JSON = REPO + "/docs/result/slip_sens_1206/SLIP_SENS.json"
AU_JSON = REPO + "/docs/result/slip_model_1206/SLIP_MODEL.json"
SEEDS = SW.SEEDS
N_MIN = SS.N_MIN
DAY0 = SS.DAY0
C_MS = SW.C_MS
YEARS_SPAN = SS.YEARS_SPAN
LIVE_WAVE = (pd.Timestamp("2026-12-05 05:26"), pd.Timestamp("2026-12-05 06:09"))
GROUPS = ("BIG_DOWN", "IN_WAVE", "OUT")
A1_RNG = 7_202_612   # khac 20261206 cua tac gia
BOOT_N = 1000


def q(x, p):
    return float(np.percentile(np.asarray(x, float), p))


def read_vision_zip(p):
    with zipfile.ZipFile(p) as z:
        nm = z.namelist()[0]
        raw = z.read(nm)
    df = pd.read_csv(io.BytesIO(raw), header=None)
    if not str(df.iloc[0, 0]).strip().lstrip("-").isdigit():
        df = df.iloc[1:].reset_index(drop=True)
    df = df.iloc[:, :8].copy()
    df.columns = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume"]
    df = df.astype({"open_time": np.int64, "open": float, "high": float, "low": float, "close": float, "quote_volume": float})
    if df["open_time"].max() > 10 ** 14:   # micro-giay
        df["open_time"] = df["open_time"] // 1000
    return df


# ------------------------------------------------------------------ 1) fills
def fill_table():
    f = pd.read_csv(FILLS)
    f["t"] = pd.to_datetime(f["t"])
    f["level"] = f["level"].astype(str).str.strip()
    f["sym"] = f["sym"].astype(str).str.strip()
    n = len(f)
    slip2 = (f["avg"] / f["ref"] - 1.0) * 1e4
    rec = dict(n=n, slip_recalc_maxabs=float((slip2 - f["slip_bps"]).abs().max()))
    f["slip"] = slip2
    vr, pt, cl, miss = [], [], [], []
    cache = {}
    for i, r in f.iterrows():
        ot = int(r["barmin"]) * 60000
        day = pd.Timestamp(ot, unit="ms").strftime("%Y-%m-%d")
        sym = r["sym"] if r["sym"].endswith("USDT") else r["sym"] + "USDT"
        p = os.path.join(VISION, day, sym + ".zip")
        if not os.path.exists(p):
            miss.append((i, "no_zip"))
            vr.append(np.nan); pt.append(np.nan); cl.append(np.nan)
            continue
        if p not in cache:
            cache[p] = read_vision_zip(p)
        b = cache[p]
        b = b[b["open_time"] == ot]
        if len(b) != 1:
            miss.append((i, "no_bar"))
            vr.append(np.nan); pt.append(np.nan); cl.append(np.nan)
            continue
        b = b.iloc[0]
        vr.append((b["high"] - b["low"]) / b["open"] * 1e4)
        qv = b["quote_volume"]
        part = r["notional"] / qv if qv > 0 else np.inf
        pt.append(part)
        cl.append(b["close"])
    f["vol_rel"] = vr
    f["part_raw"] = pt
    f["close_bar"] = cl
    clamp = (~np.isfinite(f["part_raw"])) | (f["part_raw"] > 1)
    f["part"] = np.where(clamp & f["vol_rel"].notna(), 1.0, f["part_raw"])
    rec["n_bar"] = int(f["vol_rel"].notna().sum())
    rec["missing"] = miss
    rec["part_clamped"] = int((clamp & f["vol_rel"].notna()).sum())
    al = (f["ref"] / f["close_bar"] - 1.0).abs() * 1e4
    rec["align_le1bps_rate"] = float((al[f["vol_rel"].notna()] <= 1.0).mean())
    rec["align_max_bps"] = float(al.max())
    g = np.where(f["level"] == "BIG_DOWN", 0, np.where((f["t"] >= LIVE_WAVE[0]) & (f["t"] < LIVE_WAVE[1]), 1, 2))
    f["grp"] = g
    log.info("FILLS: %s", {k: v for k, v in rec.items()})
    return f, rec


# ------------------------------------------------------------------ 2) fit
def design(df, form):
    cols = [np.ones(len(df)), df["vol_rel"].to_numpy(float)]
    if form == "M2":
        cols.append(df["part"].to_numpy(float))
    return np.column_stack(cols)


def qr_fit(X, y, qq):
    import statsmodels.api as sm
    r = sm.QuantReg(y, X).fit(q=qq)
    return np.asarray(r.params, float), float(r.prsquared)


def fit_all(f):
    import statsmodels.api as sm
    from scipy.stats import spearmanr
    d = f[f["vol_rel"].notna()].reset_index(drop=True)
    y = d["slip"].to_numpy(float)
    out = dict(n=len(d))
    for form in ("M1", "M2"):
        X = design(d, form)
        o = {}
        for qq in (0.5, 0.8):
            b, pr = qr_fit(X, y, qq)
            o["q%.1f" % qq] = dict(params=b.tolist(), prsquared=pr)
        ols = sm.OLS(y, X).fit()
        o["ols"] = dict(params=np.asarray(ols.params).tolist(), r2=float(ols.rsquared))
        loo, loo_c = np.empty(len(d)), np.empty(len(d))
        for i in range(len(d)):
            k = np.arange(len(d)) != i
            b, _ = qr_fit(X[k], y[k], 0.5)
            loo[i] = X[i] @ b
        o["loo_pred"] = loo
        o["mae_loo"] = float(np.mean(np.abs(loo - y)))
        o["mae_loo_clamp0"] = float(np.mean(np.abs(np.maximum(0, loo) - y)))
        out[form] = o
    out["mae_ratio_M2_M1"] = out["M2"]["mae_loo"] / out["M1"]["mae_loo"]
    out["mae_ratio_M2_M1_clamp0"] = out["M2"]["mae_loo_clamp0"] / out["M1"]["mae_loo_clamp0"]
    out["chosen"] = "M2" if out["mae_ratio_M2_M1"] <= 0.90 else "M1"
    out["spearman_vol_rel"] = float(spearmanr(d["vol_rel"], y).correlation)
    out["spearman_part"] = float(spearmanr(d["part"], y).correlation)
    # hieu chuan
    form = out["chosen"]
    X = design(d, form)
    bc = np.array(out[form]["q0.5"]["params"])
    bu = np.array(out[form]["q0.8"]["params"])
    pc = np.maximum(0, X @ bc)
    pu = np.maximum(0, X @ bu)
    pl = np.maximum(0, out[form]["loo_pred"])
    cal = {}
    for gi, gn in list(enumerate(GROUPS)) + [(None, "ALL")]:
        k = np.ones(len(d), bool) if gi is None else (d["grp"].to_numpy() == gi)
        cal[gn] = dict(n=int(k.sum()), act_mean=float(y[k].mean()), act_med=float(np.median(y[k])),
                       pred_in_mean=float(pc[k].mean()), pred_in_med=float(np.median(pc[k])),
                       pred_loo_mean=float(pl[k].mean()), pred_loo_med=float(np.median(pl[k])),
                       below_upper=float((y[k] <= pu[k]).mean()), below_upper_strict=float((y[k] < pu[k]).mean()))
    out["calib"] = cal
    out["resid_central"] = (y - X @ bc)
    for fm in ("M1", "M2"):
        out[fm]["loo_pred"] = None
    log.info("FIT M1 q50 %s q80 %s | M2 q50 %s | MAE LOO M1 %.4f M2 %.4f ratio %.4f -> %s | Spearman vr %.4f part %.4f",
             out["M1"]["q0.5"]["params"], out["M1"]["q0.8"]["params"], out["M2"]["q0.5"]["params"],
             out["M1"]["mae_loo"], out["M2"]["mae_loo"], out["mae_ratio_M2_M1"], out["chosen"],
             out["spearman_vol_rel"], out["spearman_part"])
    log.info("CALIB %s", {k: (v["n"], round(v["act_mean"], 1), round(v["pred_in_mean"], 1), round(v["below_upper"], 3)) for k, v in cal.items()})
    return out


# ------------------------------------------------------------------ 3) DEV
def c2_literal(m_all, m_big, win=1440, n=3):
    """m_all: phut mo moi leg (sap xep); m_big: phut leg slip>250 (sap xep). t chay tren MOI leg; dem big trong (t-24h, t]."""
    if len(m_big) < n:
        return 0, 0
    cnt = np.searchsorted(m_big, m_all, "right") - np.searchsorted(m_big, m_all - win, "right")
    trig = np.unique(m_all[cnt >= n])
    if not len(trig):
        return 0, 0
    days = np.unique((trig + 420) // 1440)
    ev = 1 + int((np.diff(trig) >= win).sum())
    return int(len(days)), ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", force=True,
                        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(os.path.join(a.out, "a1_run.log"))])
    t0 = time.time()
    assert SS.sha256(PREREG).startswith(PREREG_SHA8)
    MT.use_fix_midnight(True)
    assert R._work is MT._work_vision_v2

    f, frec = fill_table()
    if frec["align_le1bps_rate"] < 0.90:
        log.error("can nen fill KHONG DAT -> DUNG")
        return 3
    fit = fit_all(f)
    form = fit["chosen"]
    bc = np.array(fit[form]["q0.5"]["params"])
    bu = np.array(fit[form]["q0.8"]["params"])
    resid = fit["resid_central"]

    # ---- DEV bars
    bars = pd.read_parquet(DEV_BARS, columns=["open_time", "sym", "open", "high", "low", "close", "quote_volume"])
    gov = dict(n_rows=int(len(bars)), max_open_time_lt_C=bool(bars["open_time"].max() < C_MS),
               n_ge_C=int((bars["open_time"] >= C_MS).sum()), n_dup=int(bars.duplicated(["sym", "open_time"]).sum()))
    assert gov["n_ge_C"] == 0
    bars = bars.drop_duplicates(["sym", "open_time"]).set_index(["sym", "open_time"])
    log.info("dev_bars gov %s", gov)

    legs, waves, align, legsinfo = {}, {}, {}, {}
    cand_hit = {"start-1m": [0, 0], "start": [0, 0]}
    for s in SEEDS:
        d = SW.legs_dev("tsx-x14-%s" % s)
        d["level"] = d["level"].astype(str).str.strip()
        st = pd.to_datetime(d["start"].astype(str).str.strip(), format="%Y%m%d %H:%M")
        assert (st == d["ts"]).all()
        assert (d["ts"] < SW.CUT_LOCAL).all()
        d["m0"] = ((d["ts"] - pd.Timedelta(hours=7) - DAY0) // pd.Timedelta(minutes=1)).astype(np.int64)
        assert ((d["m0"] >= 0) & (d["m0"] < N_MIN)).all()
        otms = ((d["ts"] - pd.Timedelta(hours=7)).astype("int64") // 10 ** 6).to_numpy(np.int64)
        syms = (d["sym"].astype(str).str.strip() + "USDT").to_numpy()
        for nm, off in (("start-1m", -60000), ("start", 0)):
            idx = pd.MultiIndex.from_arrays([syms, otms + off])
            cl = bars["close"].reindex(idx).to_numpy(float)
            ok = np.isfinite(cl)
            hit = np.abs(d["entry"].to_numpy(float)[ok] / cl[ok] - 1.0) * 1e4 <= 2.0
            cand_hit[nm][0] += int(hit.sum())
            cand_hit[nm][1] += int(len(d))
        idx = pd.MultiIndex.from_arrays([syms, otms])
        b = bars.reindex(idx)
        d["vol_rel"] = ((b["high"] - b["low"]) / b["open"] * 1e4).to_numpy(float)
        ntl = (d["quantity"] * d["entry"]).to_numpy(float)
        qv = b["quote_volume"].to_numpy(float)
        part = np.where(qv > 0, ntl / np.where(qv > 0, qv, 1.0), np.inf)
        pclamp = ~np.isfinite(part) | (part > 1)
        d["part"] = np.where(pclamp, 1.0, part)
        d.loc[d["vol_rel"].isna(), "part"] = np.nan
        d["ntl"] = ntl
        iv, _ = SS.waves_of("wtp-a-%s" % s)
        waves[s] = iv
        act = SS.active_array(iv, True, False)
        m0 = d["m0"].to_numpy(np.int64)
        d["grp"] = np.where(d["level"].to_numpy() == "BIG_DOWN", 0, np.where(act[m0], 1, 2))
        miss = d["vol_rel"].isna()
        for gi in range(3):
            k = miss & (d["grp"] == gi)
            if k.any():
                d.loc[k, "vol_rel"] = d.loc[(~miss) & (d["grp"] == gi), "vol_rel"].median()
                d.loc[k, "part"] = d.loc[(~miss) & (d["grp"] == gi), "part"].median()
        legsinfo[s] = dict(n=int(len(d)), missing_bar=int(miss.sum()), missing_rate=float(miss.mean()),
                           part_clamped=int((pclamp & ~miss.to_numpy()).sum()), n_dca=int((d["level"] == "DCA_LEVEL1").sum()))
        legs[s] = d
        log.info("%s: %s", s, legsinfo[s])
    align = {k: dict(n_hit=v[0], n=v[1], rate=v[0] / v[1]) for k, v in cand_hit.items()}
    log.info("can nen DEV %s", align)
    if align["start"]["rate"] < 0.90 or align["start"]["rate"] < align["start-1m"]["rate"]:
        log.error("can nen DEV khong chon 'start' -> DUNG")
        return 3
    if max(v["missing_rate"] for v in legsinfo.values()) > 0.02:
        log.error("thieu nen > 2%% -> DUNG")
        return 3

    # ---- MTM S0
    tags = {"tsx-x14-%s" % s: legs[s].drop(columns=["m0", "vol_rel", "part", "ntl", "grp"]) for s in SEEDS}
    res = R.run_mtm(tags, workers=a.workers, chunk=30)
    for t in res:
        assert res[t]["legacy"]["missing"] == 0
    log.info("MTM xong %.0fs", time.time() - t0)
    ss = json.load(open(SS_JSON))
    rows, sanity, dist = {}, {}, {"C": {g: [] for g in GROUPS}, "U": {g: [] for g in GROUPS}}
    xdist = {g: {"vol_rel": [], "part": []} for g in GROUPS}
    rng = np.random.default_rng(A1_RNG)
    boot_all, boot_ev_all, boot_seed, det = [], [], {}, {}
    for s in SEEDS:
        t = "tsx-x14-%s" % s
        d = legs[s]
        arr0 = res[t]["arr"]
        act = SS.active_array(waves[s], True, False)
        m0 = d["m0"].to_numpy(np.int64)
        X = np.column_stack([np.ones(len(d)), d["vol_rel"].to_numpy(float)] + ([d["part"].to_numpy(float)] if form == "M2" else []))
        lin_c = X @ bc
        sl = {"S0": np.zeros(len(d)), "C": np.maximum(0, lin_c), "U": np.maximum(0, X @ bu),
              "S2": np.array([127.0, 64.0, 12.0])[d["grp"].to_numpy()]}
        rows[s] = {}
        for sc, v in sl.items():
            cost = v / 1e4 * d["ntl"].to_numpy(float)
            cum = np.cumsum(np.bincount(m0, weights=cost, minlength=N_MIN))[:N_MIN]
            mt = SS.metrics(arr0 - cum)
            mt["crash"] = SS.crash_share(arr0 - cum, act)
            mt["cost_total"] = float(cost.sum())
            rows[s][sc] = mt
        r0 = ss["rows"][s]["S0"]
        sanity[s] = {k: abs(rows[s]["S0"][k] - r0[k]) / abs(r0[k]) for k in ("calmar", "cagr", "maxdd")}
        sanity[s]["S2_calmar_rel"] = abs(rows[s]["S2"]["calmar"] - ss["rows"][s]["S2"]["calmar"]) / abs(ss["rows"][s]["S2"]["calmar"])
        g = d["grp"].to_numpy()
        for gi, gn in enumerate(GROUPS):
            dist["C"][gn] += sl["C"][g == gi].tolist()
            dist["U"][gn] += sl["U"][g == gi].tolist()
            xdist[gn]["vol_rel"] += d["vol_rel"].to_numpy()[g == gi].tolist()
            xdist[gn]["part"] += d["part"].to_numpy()[g == gi].tolist()
        # C2
        o = np.argsort(m0, kind="mergesort")
        m_all = m0[o]
        lc = lin_c[o]
        det[s] = {}
        for sc in ("C", "U"):
            v = sl[sc][o]
            det[s][sc] = dict(literal=c2_literal(m_all, m_all[v > 250]), old_rule=SS.c2_count(m_all, v))
        dv, ev = [], []
        for _ in range(BOOT_N):
            sim = lc + resid[rng.integers(0, len(resid), len(lc))]
            nd, ne = c2_literal(m_all, m_all[sim > 250])
            dv.append(nd / YEARS_SPAN)
            ev.append(ne / YEARS_SPAN)
        boot_all += dv
        boot_ev_all += ev
        boot_seed[s] = dict(days_med=float(np.median(dv)), days_p90=q(dv, 90), ev_med=float(np.median(ev)))
        log.info("%s: Calmar S0 %.4f C %.4f U %.4f S2 %.4f | CAGR C %.2f U %.2f | sanity %s | C2 boot med %.2f p90 %.2f | det %s",
                 s, rows[s]["S0"]["calmar"], rows[s]["C"]["calmar"], rows[s]["U"]["calmar"], rows[s]["S2"]["calmar"],
                 rows[s]["C"]["cagr"], rows[s]["U"]["cagr"], {k: "%.1e" % v for k, v in sanity[s].items()},
                 boot_seed[s]["days_med"], boot_seed[s]["days_p90"], det[s])
    sanity_ok = max(max(v.values()) for v in sanity.values()) <= 1e-3

    def agg(sc, k):
        x = [rows[s][sc][k] for s in SEEDS]
        return dict(med=float(np.median(x)), min=float(np.min(x)), max=float(np.max(x)))
    summ = {}
    for sc in ("S0", "S2", "C", "U"):
        summ[sc] = dict(calmar=agg(sc, "calmar"), cagr=agg(sc, "cagr"), maxdd=agg(sc, "maxdd"),
                        cost_med=float(np.median([rows[s][sc]["cost_total"] for s in SEEDS])),
                        crash_share_med=float(np.median([rows[s][sc]["crash"]["share"] for s in SEEDS])),
                        n_cagr_pos=int(sum(rows[s][sc]["cagr"] > 0 for s in SEEDS)),
                        periods={p: float(np.median([rows[s][sc]["periods"][p]["calmar"] for s in SEEDS])) for p in SS.PERIODS})
    g1 = summ["C"]["calmar"]["med"] >= 0.75 * summ["S0"]["calmar"]["med"]
    g2 = summ["U"]["n_cagr_pos"] >= 7
    verdict = "EDGE CON" if (g1 and g2) else "EDGE NGUY CO"
    distq = {sc: {g: dict(n=len(v), med=q(v, 50), p90=q(v, 90), p99=q(v, 99)) for g, v in dd.items()} for sc, dd in dist.items()}
    xq = {g: {k: dict(med=q(v, 50), p90=q(v, 90), p99=q(v, 99)) for k, v in dd.items()} for g, dd in xdist.items()}
    boot = dict(rng=A1_RNG, n=BOOT_N, days_med=float(np.median(boot_all)), days_p90=q(boot_all, 90),
                ev_med=float(np.median(boot_ev_all)), ev_p90=q(boot_ev_all, 90), per_seed=boot_seed)
    js = dict(prereg="PREREG_SLIP_MODEL_1206 @ 4423ee8e sha256 " + PREREG_SHA8, fills=frec,
              fit={k: v for k, v in fit.items() if k != "resid_central"}, dev_bars_gov=gov, align_dev=align, legs=legsinfo,
              sanity=sanity, sanity_ok=sanity_ok, summary=summ,
              rows={s: {sc: dict(calmar=rows[s][sc]["calmar"], cagr=rows[s][sc]["cagr"], maxdd=rows[s][sc]["maxdd"],
                                 cost=rows[s][sc]["cost_total"]) for sc in rows[s]} for s in SEEDS},
              dist_pred=distq, dist_x=xq, c2_boot=boot, c2_det=det,
              rule=dict(g1=bool(g1), thr=0.75 * summ["S0"]["calmar"]["med"], g2=bool(g2), verdict=verdict))
    json.dump(js, open(os.path.join(a.out, "A1_SLIP_MODEL.json"), "w"), indent=1, default=float)
    # per-fill (2026, chi cot tinh toan; KHONG commit) de doi chieu tac gia
    f[["sym", "barmin", "slip", "vol_rel", "part", "grp"]].to_csv(os.path.join(a.out, "a1_fills_calc.csv"), index=False)
    log.info("SUMMARY %s", {sc: (round(v["calmar"]["med"], 4), round(v["cagr"]["med"], 2), round(v["maxdd"]["med"], 2), v["n_cagr_pos"]) for sc, v in summ.items()})
    log.info("C2 boot med %.3f p90 %.3f | sanity_ok %s | VERDICT %s (g1 %s thr %.4f, g2 %s)", boot["days_med"], boot["days_p90"],
             sanity_ok, verdict, g1, 0.75 * summ["S0"]["calmar"]["med"], g2)
    log.info("xong %.0fs", time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
