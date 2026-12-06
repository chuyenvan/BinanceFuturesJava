#!/usr/bin/env python3
"""SLIP_MODEL_1206 — cong thuc truot vao theo vol_rel (+part) tai phut vao, ap tung leg DEV
(PREREG_SLIP_MODEL_1206 @ 4423ee8e, sha256 4f740573).
- Fit: QuantReg q0,5 / q0,8 tren 62 fill pilot (INVEST_1206_fills.csv) + nen Vision daily (fetch_bars.py -> fill_bars.parquet).
- DEV: 8 seed tsx-x14-*, chi leg start < 2024-07-01 +07 (score_wt.legs_dev); nen Vision monthly (dev_bars.parquet).
- MTM + metrics + dot D15: tai dung research/slip_sens_1206/slip_sens.py (gvz_mtm v2 use_fix_midnight(True)).
Khong in dong du lieu nao co ngay DEV; chi so tong hop. Usage: slip_model.py [--workers 3]
"""
import argparse
import hashlib
import json
import logging
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
sys.path.insert(0, REPO + "/research/slip_sens_1206")
import slip_sens as SS  # noqa: E402  (patch R.MTMState/ArrState + metrics + waves_of)

SW, MT, R = SS.SW, SS.MT, SS.R
log = logging.getLogger("slip_model")
PREREG = REPO + "/docs/prereg/PREREG_SLIP_MODEL_1206.md"
PREREG_SHA = "4f740573c3ff4e6dc1c40ca881cc5e7fb79d631dc788689deb1cc5cd143e4010"
FILLS = REPO + "/docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv"
SSJ = REPO + "/docs/result/slip_sens_1206/SLIP_SENS.json"
W = "/home/ubuntu/claude_master/w3/slip_model_1206"
OUT = REPO + "/docs/result/slip_model_1206"
SEEDS, BASE, WAVE_SRC = SS.SEEDS, SS.BASE, SS.WAVE_SRC
N_MIN, YEARS_SPAN, PERIODS, GROUPS = SS.N_MIN, SS.YEARS_SPAN, SS.PERIODS, SS.GROUPS
LIVE_WAVE = SS.LIVE_WAVE
C2_BPS, C2_N, C2_WIN = 250.0, 3, 1440
BOOT_N, BOOT_SEED = 1000, 20261206
SANITY_REL = 1e-3
SEL_RATIO = 0.90


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def fullsym(s):
    s = str(s).strip()
    return s if s.endswith("USDT") else s + "USDT"


def q(x, p):
    x = np.asarray(x, float)
    return float(np.percentile(x, p)) if len(x) else None


def feats(o, h, l, qv, ntl):
    vol_rel = (np.asarray(h, float) - np.asarray(l, float)) / np.asarray(o, float) * 1e4
    qv = np.asarray(qv, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        part = np.where(qv > 0, np.asarray(ntl, float) / qv, 1.0)
    clip = int((part > 1.0).sum() + (qv <= 0).sum())
    return vol_rel, np.minimum(part, 1.0), clip


def X_of(form, vr, pt):
    cols = [np.ones(len(vr)), vr] if form == "M1" else [np.ones(len(vr)), vr, pt]
    return np.column_stack(cols)


def qr(y, X, qq):
    import statsmodels.api as sm
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return sm.QuantReg(y, X).fit(q=qq)


def fit_all(y, vr, pt):
    import statsmodels.api as sm
    from scipy.stats import spearmanr
    out = {}
    for form in ("M1", "M2"):
        X = X_of(form, vr, pt)
        r50, r80 = qr(y, X, 0.5), qr(y, X, 0.8)
        ols = sm.OLS(y, X).fit()
        loo = np.empty(len(y))
        for i in range(len(y)):
            k = np.arange(len(y)) != i
            loo[i] = float(X[i] @ qr(y[k], X[k], 0.5).params)
        names = ["a", "b_vol_rel", "c_part"][:X.shape[1]]
        out[form] = dict(q50=dict(zip(names, map(float, r50.params))), q80=dict(zip(names, map(float, r80.params))),
                         q50_bse=dict(zip(names, map(float, r50.bse))), q50_prsq=float(r50.prsquared), q80_prsq=float(r80.prsquared),
                         ols=dict(zip(names, map(float, ols.params))), ols_r2=float(ols.rsquared), ols_pvalues=dict(zip(names, map(float, ols.pvalues))),
                         mae_loo_q50=float(np.mean(np.abs(y - loo))), mae_in_q50=float(np.mean(np.abs(y - X @ r50.params))),
                         _p50=r50.params, _p80=r80.params, _loo=loo)
    out["spearman_vol_rel"] = dict(zip(("rho", "p"), map(float, spearmanr(vr, y))))
    out["spearman_part"] = dict(zip(("rho", "p"), map(float, spearmanr(pt, y))))
    return out


def c2(m0_all, m0_bad):
    """dung chu: t = phut mo BAT KY leg; dem leg xau trong (t-24h, t]. Tra (ngay +07, so su kien)."""
    B = np.sort(m0_bad)
    if len(B) < C2_N:
        return 0, 0
    cnt = np.searchsorted(B, m0_all, "right") - np.searchsorted(B, m0_all - C2_WIN, "right")
    trig = np.unique(m0_all[cnt >= C2_N])
    if not len(trig):
        return 0, 0
    return int(len(np.unique((trig + 420) // 1440))), 1 + int((np.diff(trig) >= C2_WIN).sum())


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    t0 = time.time()
    assert sha256(PREREG) == PREREG_SHA, "prereg sha khong khop"
    MT.use_fix_midnight(True)
    assert R._work is MT._work_vision_v2
    os.makedirs(a.out, exist_ok=True)
    js = dict(prereg="PREREG_SLIP_MODEL_1206 @ 4423ee8e (sha256 %s)" % PREREG_SHA[:8], fetch=json.load(open(W + "/fetch_info.json")))

    # ================= 1. fill + nen
    f = pd.read_csv(FILLS)
    fb = pd.read_parquet(W + "/fill_bars.parquet").rename(columns={"src": "bar_src"})
    f = f.merge(fb, on="cid", how="left")
    assert len(f) == 62
    f["t"] = pd.to_datetime(f["t"])
    miss = f["close"].isna()
    js["fill_missing"] = dict(n=int(miss.sum()), why=f.loc[miss, "bar_src"].value_counts().to_dict(), src=f["bar_src"].value_counts().to_dict())
    log.info("fill co nen %d/62 (thieu %d) src %s", int((~miss).sum()), int(miss.sum()), js["fill_missing"]["src"])
    fo = f[~miss].copy()
    al = np.abs(fo["ref"] / fo["close"] - 1.0) * 1e4
    js["fill_align"] = dict(rate_le_1bps=float((al <= 1.0).mean()), median_bps=float(al.median()), max_bps=float(al.max()))
    log.info("can nen fill: |ref/close-1|<=1bps %.4f (median %.3f, max %.2f bps)", js["fill_align"]["rate_le_1bps"], al.median(), al.max())
    if js["fill_align"]["rate_le_1bps"] < 0.90:
        json.dump(js, open(os.path.join(a.out, "SLIP_MODEL_STOP.json"), "w"), indent=1, default=float)
        log.error("can nen fill KHONG DAT -> DUNG")
        return 3
    vr, pt, clipf = feats(fo["open"], fo["high"], fo["low"], fo["quote_volume"], fo["notional"])
    y = fo["slip_bps"].to_numpy(float)
    gl = np.where(fo["level"].astype(str).str.strip() == "BIG_DOWN", 0,
                  np.where((fo["t"] >= LIVE_WAVE[0]) & (fo["t"] < LIVE_WAVE[1]), 1, 2))
    js["fill_feat"] = dict(part_clipped=clipf, vol_rel=dict(min=float(vr.min()), med=float(np.median(vr)), p90=q(vr, 90), max=float(vr.max())),
                           part=dict(min=float(pt.min()), med=float(np.median(pt)), p90=q(pt, 90), max=float(pt.max())),
                           by_group={GROUPS[i]: dict(n=int((gl == i).sum()), vol_rel_med=float(np.median(vr[gl == i])),
                                                     part_med=float(np.median(pt[gl == i])), slip_med=float(np.median(y[gl == i])),
                                                     slip_mean=float(y[gl == i].mean())) for i in range(3)})
    # ================= 2. fit
    F = fit_all(y, vr, pt)
    ratio = F["M2"]["mae_loo_q50"] / F["M1"]["mae_loo_q50"]
    form = "M2" if ratio <= SEL_RATIO else "M1"
    p50, p80 = F[form]["_p50"], F[form]["_p80"]
    Xf = X_of(form, vr, pt)
    pred50, pred80, loo = Xf @ p50, Xf @ p80, F[form]["_loo"]
    resid = y - pred50
    calib = {}
    for i in range(3):
        k = gl == i
        calib[GROUPS[i]] = dict(n=int(k.sum()), act_mean=float(y[k].mean()), act_med=float(np.median(y[k])),
                                pred_in_mean=float(pred50[k].mean()), pred_in_med=float(np.median(pred50[k])),
                                pred_loo_mean=float(loo[k].mean()), pred_loo_med=float(np.median(loo[k])),
                                pred_c_floor0_mean=float(np.maximum(pred50[k], 0).mean()),
                                pred_u_floor0_mean=float(np.maximum(pred80[k], 0).mean()),
                                share_below_upper=float((y[k] <= pred80[k]).mean()))
    calib["ALL"] = dict(n=int(len(y)), act_mean=float(y.mean()), act_med=float(np.median(y)), pred_in_mean=float(pred50.mean()),
                        pred_loo_mean=float(loo.mean()), pred_c_floor0_mean=float(np.maximum(pred50, 0).mean()),
                        pred_u_floor0_mean=float(np.maximum(pred80, 0).mean()), share_below_upper=float((y <= pred80).mean()))
    js["fit"] = {k: ({kk: vv for kk, vv in v.items() if not kk.startswith("_")} if isinstance(v, dict) and "q50" in v else v) for k, v in F.items()}
    js["fit"]["mae_loo_ratio_M2_over_M1"] = float(ratio)
    js["fit"]["chosen"] = form
    js["fit"]["calibration"] = calib
    js["fit"]["resid"] = dict(n=int(len(resid)), med=float(np.median(resid)), p10=q(resid, 10), p90=q(resid, 90), max=float(resid.max()))
    log.info("FIT: M1 q50 %s | M2 q50 %s | MAE LOO M1 %.2f M2 %.2f (ratio %.3f) -> %s | Spearman vol_rel %.3f part %.3f",
             js["fit"]["M1"]["q50"], js["fit"]["M2"]["q50"], F["M1"]["mae_loo_q50"], F["M2"]["mae_loo_q50"], ratio, form,
             F["spearman_vol_rel"]["rho"], F["spearman_part"]["rho"])
    log.info("CALIB: %s", {g: (calib[g]["n"], round(calib[g]["act_mean"], 1), round(calib[g]["pred_in_mean"], 1), round(calib[g]["pred_loo_mean"], 1)) for g in calib})

    # ================= 3. DEV leg + nen
    bars = pd.read_parquet(W + "/dev_bars.parquet")
    bars = bars.set_index(["sym", "open_time"])
    legs, waves = {}, {}
    for s in SEEDS:
        d = SW.legs_dev("%s-%s" % (BASE, s))
        d["level"] = d["level"].astype(str).str.strip()
        d["m0"] = ((d["ts"] - pd.Timedelta(hours=7) - SS.DAY0) // pd.Timedelta(minutes=1)).astype(np.int64)
        assert (d["m0"] < N_MIN).all() and (d["m0"] >= 0).all()
        d["ms"] = ((d["ts"] - pd.Timedelta(hours=7)).astype("datetime64[ns]").astype(np.int64) // 10 ** 6).astype(np.int64)
        d["symf"] = d["sym"].map(fullsym)
        legs[s] = d
        waves[s], _ = SS.waves_of("%s-%s" % (WAVE_SRC, s))
    # can nen: ung vien start-1' / start
    alg = {}
    for off, nm in ((-60000, "start-1m"), (0, "start")):
        tot, ok, got = 0, 0, 0
        for s in SEEDS:
            d = legs[s]
            idx = pd.MultiIndex.from_arrays([d["symf"], d["ms"] + off])
            cl = bars["close"].reindex(idx).to_numpy()
            k = ~np.isnan(cl)
            tot += len(d)
            got += int(k.sum())
            ok += int((np.abs(d["entry"].to_numpy(float)[k] / cl[k] - 1.0) * 1e4 <= 2.0).sum())
        alg[nm] = dict(n=tot, n_bar=got, rate_le_2bps=ok / tot)
    pick = max(alg, key=lambda k: alg[k]["rate_le_2bps"])
    js["dev_align"] = dict(cands=alg, chosen=pick)
    log.info("can nen DEV: %s -> %s", alg, pick)
    if alg[pick]["rate_le_2bps"] < 0.90:
        json.dump(js, open(os.path.join(a.out, "SLIP_MODEL_STOP.json"), "w"), indent=1, default=float)
        log.error("can nen DEV KHONG DAT -> DUNG")
        return 4
    off = -60000 if pick == "start-1m" else 0
    devinfo, pred = {}, {}
    for s in SEEDS:
        d = legs[s]
        idx = pd.MultiIndex.from_arrays([d["symf"], d["ms"] + off])
        b = bars.reindex(idx)
        ntl = (d["quantity"] * d["entry"]).to_numpy(float)
        v, p_, clip = feats(b["open"].to_numpy(), b["high"].to_numpy(), b["low"].to_numpy(), b["quote_volume"].to_numpy(), ntl)
        act = SS.active_array(waves[s], True, False)
        m0 = d["m0"].to_numpy(np.int64)
        grp = np.where(d["level"].to_numpy() == "BIG_DOWN", 0, np.where(act[m0], 1, 2))
        mis = np.isnan(b["close"].to_numpy())
        clip_ok = int(clip - (mis.sum() if False else 0))
        for i in range(3):
            k = (grp == i) & mis
            if k.any():
                v[k] = np.median(v[(grp == i) & ~mis])
                p_[k] = np.median(p_[(grp == i) & ~mis])
        rate = float(mis.mean())
        devinfo[s] = dict(n=int(len(d)), n_missing=int(mis.sum()), missing_rate=rate, part_clipped=int(((p_ >= 1.0) & ~mis).sum()),
                          missing_by_group={GROUPS[i]: int(((grp == i) & mis).sum()) for i in range(3)})
        Xd = X_of(form, v, p_)
        pred[s] = dict(c=np.maximum(Xd @ p50, 0.0), u=np.maximum(Xd @ p80, 0.0), raw50=Xd @ p50, vr=v, pt=p_, grp=grp, m0=m0, ntl=ntl)
        log.info("%s: %d leg, thieu nen %d (%.4f), part kep %d", s, len(d), int(mis.sum()), rate, devinfo[s]["part_clipped"])
    js["dev_bars"] = devinfo
    if max(devinfo[s]["missing_rate"] for s in SEEDS) > 0.02:
        json.dump(js, open(os.path.join(a.out, "SLIP_MODEL_STOP.json"), "w"), indent=1, default=float)
        log.error("thieu nen > 2%% -> DUNG")
        return 5

    # ================= 4. MTM S0 + sanity vs SLIP_SENS
    tags = {"%s-%s" % (BASE, s): legs[s].drop(columns=["m0", "ms", "symf"]) for s in SEEDS}
    res = R.run_mtm(tags, workers=a.workers, chunk=30)
    for t in res:
        assert res[t]["legacy"]["missing"] == 0, "MTM thieu gia"
    log.info("MTM xong %.0fs", time.time() - t0)
    ssj = json.load(open(SSJ))
    sanity, ok = {}, True
    for s in SEEDS:
        m = SS.metrics(res["%s-%s" % (BASE, s)]["arr"])
        ref = ssj["rows"][s]["S0"]
        rel = {k: abs(m[k] - ref[k]) / max(abs(ref[k]), 1e-12) for k in ("calmar", "cagr", "maxdd")}
        sanity[s] = rel
        ok = ok and max(rel.values()) <= SANITY_REL
    js["sanity_vs_slip_sens_S0"] = dict(per_seed=sanity, max_rel=max(max(v.values()) for v in sanity.values()), ok=ok)
    log.info("SANITY S0 vs SLIP_SENS S0 max rel %.2e -> %s", js["sanity_vs_slip_sens_S0"]["max_rel"], "DAT" if ok else "KHONG DAT")
    if not ok:
        json.dump(js, open(os.path.join(a.out, "SLIP_MODEL_STOP.json"), "w"), indent=1, default=float)
        log.error("SANITY KHONG DAT -> DUNG")
        return 6

    # ================= 5. kich ban
    rows = {}
    for s in SEEDS:
        t = "%s-%s" % (BASE, s)
        arr0 = res[t]["arr"]
        act = SS.active_array(waves[s], True, False)
        P = pred[s]
        rows[s] = {}
        for sc, sl in (("S0", np.zeros(len(P["m0"]))), ("C", P["c"]), ("U", P["u"])):
            cost = sl / 1e4 * P["ntl"]
            cum = np.cumsum(np.bincount(P["m0"], weights=cost, minlength=N_MIN))[:N_MIN]
            mt = SS.metrics(arr0 - cum)
            mt["crash"] = SS.crash_share(arr0 - cum, act)
            mt["cost_total"] = float(cost.sum())
            mt["slip_mean_bps"] = float(sl.mean())
            mt["slip_ntl_wavg_bps"] = float((sl * P["ntl"]).sum() / P["ntl"].sum())
            rows[s][sc] = mt
        log.info("%s: Calmar S0 %.4f C %.4f U %.4f | CAGR U %.2f", s, rows[s]["S0"]["calmar"], rows[s]["C"]["calmar"],
                 rows[s]["U"]["calmar"], rows[s]["U"]["cagr"])

    def agg(sc, key):
        x = [rows[s][sc][key] for s in SEEDS]
        return dict(med=float(np.median(x)), min=float(np.min(x)), max=float(np.max(x)))
    summ = {}
    for sc in ("S0", "C", "U"):
        summ[sc] = dict(calmar=agg(sc, "calmar"), cagr=agg(sc, "cagr"), maxdd=agg(sc, "maxdd"),
                        cost_total_med=float(np.median([rows[s][sc]["cost_total"] for s in SEEDS])),
                        slip_ntl_wavg_bps_med=float(np.median([rows[s][sc]["slip_ntl_wavg_bps"] for s in SEEDS])),
                        calmar_ratio_vs_s0_med_seed=float(np.median([rows[s][sc]["calmar"] / rows[s]["S0"]["calmar"] for s in SEEDS])),
                        periods={p: dict(calmar_med=float(np.nanmedian([rows[s][sc]["periods"][p]["calmar"] if rows[s][sc]["periods"][p]["calmar"] is not None else np.nan for s in SEEDS])),
                                         cagr_med=float(np.median([rows[s][sc]["periods"][p]["cagr"] for s in SEEDS])))
                                 for p in PERIODS},
                        crash_share_med=float(np.median([rows[s][sc]["crash"]["share"] for s in SEEDS])),
                        n_cagr_pos=int(sum(1 for s in SEEDS if rows[s][sc]["cagr"] > 0)))
    s2 = ssj["summary"]["S2"]
    summ["SLIP_SENS_S2"] = dict(calmar=s2["calmar"], cagr=s2["cagr"], maxdd=s2["maxdd"], cost_total_med=s2["cost_total_med"],
                                periods=s2["periods"], crash_share_med=s2["crash_share_med"], n_cagr_pos=s2["n_cagr_pos"],
                                calmar_ratio_vs_s0_med_seed=s2["calmar_ratio_vs_s0_med_seed"])
    summ["SLIP_SENS_S3"] = dict(calmar=ssj["summary"]["S3"]["calmar"], cagr=ssj["summary"]["S3"]["cagr"], n_cagr_pos=ssj["summary"]["S3"]["n_cagr_pos"])

    # ================= 6. phan phoi DEV
    dist = {}
    for sc, key in (("C", "c"), ("U", "u"), ("vol_rel", "vr"), ("part", "pt")):
        dist[sc] = {}
        allx = np.concatenate([pred[s][key] for s in SEEDS])
        allg = np.concatenate([pred[s]["grp"] for s in SEEDS])
        for i, g in enumerate(GROUPS + ("ALL",)):
            x = allx if g == "ALL" else allx[allg == i]
            dist[sc][g] = dict(n=int(len(x)), med=q(x, 50), p90=q(x, 90), p99=q(x, 99), mean=float(x.mean()))
    allvr = np.concatenate([pred[s]["vr"] for s in SEEDS])
    allpt = np.concatenate([pred[s]["pt"] for s in SEEDS])
    dist["extrapolation"] = dict(share_vol_rel_gt_live_max=float((allvr > vr.max()).mean()),
                                 share_part_gt_live_max=float((allpt > pt.max()).mean()))

    # ================= 7. C2
    rng = np.random.default_rng(BOOT_SEED)
    det, boot_d, boot_e, per_seed = {}, [], [], {}
    boot_old = []
    for s in SEEDS:
        P = pred[s]
        o = np.argsort(P["m0"], kind="mergesort")
        m0s, r50 = P["m0"][o], P["raw50"][o]
        for sc, sl in (("C", P["c"][o]), ("U", P["u"][o])):
            nd, ne = c2(m0s, m0s[sl > C2_BPS])
            det.setdefault(sc, {})[s] = dict(days=nd, events=ne, days_per_year=nd / YEARS_SPAN)
        dv, ev, dold = [], [], []
        for _ in range(BOOT_N):
            ss = r50 + resid[rng.integers(0, len(resid), len(r50))]
            bad = m0s[ss > C2_BPS]
            nd, ne = c2(m0s, bad)
            dv.append(nd / YEARS_SPAN)
            ev.append(ne / YEARS_SPAN)
            nd2, _ = c2(bad, bad)          # bien the cu (chi xet luc mo leg > 250)
            dold.append(nd2 / YEARS_SPAN)
        boot_d += dv
        boot_e += ev
        boot_old += dold
        per_seed[s] = dict(days_med=float(np.median(dv)), days_p90=q(dv, 90), events_med=float(np.median(ev)))
        log.info("%s: C2 boot ngay/nam med %.2f p90 %.2f | tat dinh C %d U %d ngay", s, per_seed[s]["days_med"],
                 per_seed[s]["days_p90"], det["C"][s]["days"], det["U"][s]["days"])
    c2s = dict(rule="dung chu: t = phut mo BAT KY leg, >= 3 leg slip_sim > 250 bps trong (t-24h, t]",
               boot=dict(n=BOOT_N, seed=BOOT_SEED, days_per_year_med=float(np.median(boot_d)), days_per_year_p90=q(boot_d, 90),
                         events_per_year_med=float(np.median(boot_e)), events_per_year_p90=q(boot_e, 90), per_seed=per_seed,
                         info_old_rule_days_med=float(np.median(boot_old)), info_old_rule_days_p90=q(boot_old, 90)),
               deterministic={sc: dict(per_seed=det[sc], days_per_year_med=float(np.median([det[sc][s]["days_per_year"] for s in SEEDS])))
                              for sc in det})

    g1 = summ["C"]["calmar"]["med"] >= 0.75 * summ["S0"]["calmar"]["med"]
    g2 = summ["U"]["n_cagr_pos"] >= 7
    verdict = "EDGE CON" if (g1 and g2) else "EDGE NGUY CO"
    js.update(dict(model=dict(form=form, central=dict(zip(["a", "b_vol_rel", "c_part"], map(float, p50))),
                              upper=dict(zip(["a", "b_vol_rel", "c_part"], map(float, p80)))),
                   summary=summ, rows=rows, dev_dist=dist, c2=c2s, years_span=YEARS_SPAN,
                   rule=dict(g1_c_calmar_ge_075_s0=bool(g1), c_calmar_med=summ["C"]["calmar"]["med"],
                             threshold=0.75 * summ["S0"]["calmar"]["med"], g2_u_cagr_pos_ge7=bool(g2),
                             u_n_cagr_pos=summ["U"]["n_cagr_pos"], verdict=verdict,
                             slip_sens_verdict=ssj["rule"]["verdict"])))
    json.dump(js, open(os.path.join(a.out, "SLIP_MODEL.json"), "w"), indent=1, default=float)
    log.info("VERDICT %s (g1 %s: C med %.4f vs %.4f; g2 %s: U CAGR>0 %d/8)", verdict, g1, summ["C"]["calmar"]["med"],
             0.75 * summ["S0"]["calmar"]["med"], g2, summ["U"]["n_cagr_pos"])
    log.info("xong %.0fs", time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
