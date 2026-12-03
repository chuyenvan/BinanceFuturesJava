#!/usr/bin/env python3
"""A1 audit SW0 - muc 1/3/6: phan loai 0 PASS theo printDone tsx-x14-a1 (doc lap), S-a, P0.4 tu printDone,
theo ky, top-10. Chi doc; ghi vao ~/claude_master/w3/swave/audit/."""
import json, sys
import numpy as np, pandas as pd
SW = "/home/ubuntu/claude_master/w3/swave"
AU = SW + "/audit"
PDF = "/home/ubuntu/kaggle_sim/out/tsx-x14-a1/storage/printDone.csv"
R1 = "/home/ubuntu/kaggle_sim/out/r1-a3-a1/storage/printDone.csv"
CUT = 1719792000000
M = 60000; D = 86400000; TZ = 7 * 3600000
SEED = 20261203; REPS = 2000

def load_pd(f):
    d = pd.read_csv(f, on_bad_lines="skip")
    d.columns = [c.strip() for c in d.columns]
    d = d[d["sym"].notna()].copy()
    for c in ("sym", "level", "start", "end", "status"):
        d[c] = d[c].astype(str).str.strip()
    st = pd.to_datetime(d["start"], format="%Y%m%d %H:%M", errors="coerce")
    en = pd.to_datetime(d["end"], format="%Y%m%d %H:%M", errors="coerce")
    d["s_ms"] = st.values.astype("datetime64[ms]").astype(np.int64) - TZ
    d["e_ms"] = en.values.astype("datetime64[ms]").astype(np.int64) - TZ
    d = d[st.notna() & (d["s_ms"] < CUT)].copy()
    for c in ("pnl", "margin", "profit", "entry", "tp"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.reset_index(drop=True)

def boot(vals, seed=SEED, reps=REPS):
    v = np.asarray(vals, float); v = v[np.isfinite(v)]
    rng = np.random.default_rng(seed); n = len(v)
    est = np.array([v[rng.integers(0, n, n)].mean() for _ in range(reps)])
    return dict(n=n, mean=float(v.mean()), ci90=[float(np.percentile(est, 5)), float(np.percentile(est, 95))])

def boot_ratio(a, b, seed=SEED, reps=REPS):
    a = np.asarray(a, float); b = np.asarray(b, float)
    rng = np.random.default_rng(seed)
    r = np.empty(reps)
    for i in range(reps):
        r[i] = a[rng.integers(0, len(a), len(a))].mean() / b[rng.integers(0, len(b), len(b))].mean()
    return dict(ratio=float(a.mean() / b.mean()), ci90=[float(np.percentile(r, 5)), float(np.percentile(r, 95))],
                p_ge_05=float((r >= 0.5).mean()))

def boot_day(t, v, seed=SEED, reps=REPS):
    day = (np.asarray(t) + TZ) // D
    v = np.asarray(v, float)
    u = np.unique(day); g = {k: v[day == k] for k in u}
    rng = np.random.default_rng(seed); est = np.empty(reps)
    for i in range(reps):
        pk = rng.choice(u, len(u), replace=True)
        est[i] = np.concatenate([g[k] for k in pk]).mean()
    return dict(n=int(len(v)), days=int(len(u)), mean=float(v.mean()),
                ci90=[float(np.percentile(est, 5)), float(np.percentile(est, 95))])

def main():
    out = {}
    d = load_pd(PDF)
    out["pd_levels_lt_cut"] = d["level"].value_counts().to_dict()
    w = pd.read_parquet(SW + "/out/waves_pass.parquet")
    g = np.load(SW + "/tmp/gate_A1_all.npz")
    gts = g["ts"].astype(np.int64); gpm = g["n_pass_min"].astype(np.int8); gnp = g["n_pass"].astype(np.int32)
    # --- per-quarter minute match gate pass minutes vs PST minutes
    pst = d[d["level"] == "PREDICT_SYMBOL_TRADE"]
    big = d[d["level"] == "BIG_DOWN"]
    dca = d[d["level"].str.startswith("DCA")]
    pm_pd = np.unique(pst["s_ms"].to_numpy(np.int64))
    pm_g = gts[gpm > 0]
    q = lambda t: pd.to_datetime(t + TZ, unit="ms").to_period("Q").astype(str)
    s1 = pd.Series(1, index=pm_pd); s2 = pd.Series(1, index=pm_g)
    qq = {}
    for name, arr in (("pd", pm_pd), ("gate", pm_g)):
        for k, c in pd.Series(q(arr)).value_counts().items():
            qq.setdefault(k, {})[name] = int(c)
    both = np.intersect1d(pm_pd, pm_g)
    for k, c in pd.Series(q(both)).value_counts().items():
        qq.setdefault(k, {})["both"] = int(c)
    out["pass_minutes_by_quarter"] = dict(sorted(qq.items()))
    out["pass_minutes_total"] = dict(pd=int(len(pm_pd)), gate=int(len(pm_g)), both=int(len(both)))
    # PST minutes not on gate grid
    out["pst_min_not_in_grid"] = int((~np.isin(pm_pd, gts)).sum())
    # --- BIG_DOWN nature: open PST same sym at that time?
    bd_in = 0
    for r in big.itertuples():
        x = pst[(pst["sym"] == r.sym) & (pst["s_ms"] < r.s_ms) & (pst["e_ms"] >= r.s_ms)]
        bd_in += int(len(x) > 0)
    out["big_down"] = dict(n=int(len(big)), with_open_pst_same_sym=bd_in,
                          n_minutes=int(big["s_ms"].nunique()))
    # --- wave classification
    st = w["start"].to_numpy(np.int64); en = w["end"].to_numpy(np.int64)
    lo = st - 15 * M; hi = en + 60 * M
    def cnt(times):
        t = np.sort(times)
        return np.searchsorted(t, hi, "right") - np.searchsorted(t, lo, "left")
    w["pd_pst"] = cnt(pst["s_ms"].to_numpy(np.int64))
    w["pd_big"] = cnt(big["s_ms"].to_numpy(np.int64))
    w["pd_dca"] = cnt(dca["s_ms"].to_numpy(np.int64))
    w["pd_zero"] = w["pd_pst"] == 0
    w["pd_zero_any"] = (w["pd_pst"] + w["pd_big"]) == 0
    cz = w["zero_A1"].astype(bool)
    cm = pd.crosstab(cz.rename("claw_zero"), w["pd_zero"].rename("pd_zero"))
    out["confusion_claw_vs_pd_PST"] = {f"claw_zero={a}|pd_zero={b}": int(cm.loc[a, b]) for a in cm.index for b in cm.columns}
    cm2 = pd.crosstab(cz.rename("claw_zero"), w["pd_zero_any"].rename("pd_zero_any"))
    out["confusion_claw_vs_pd_PST_or_BIGDOWN"] = {f"claw_zero={a}|pd_zero_any={b}": int(cm2.loc[a, b]) for a in cm2.index for b in cm2.columns}
    dis = w[cz != w["pd_zero"]]
    out["disagree_by_period"] = dis["period"].value_counts().to_dict()
    out["disagree_ids"] = dis[["id", "start_local", "period", "bac", "zero_A1", "pd_pst", "pass_legs_A1"]].head(60).to_dict("records")
    sa = w["bac"].isin(["Q2", "Q3", "Q4"])
    out["S_a"] = dict(claw=float(cz[sa].mean()), pd_PST=float(w.loc[sa, "pd_zero"].mean()),
                      pd_any=float(w.loc[sa, "pd_zero_any"].mean()), n=int(sa.sum()))
    out["n_zero"] = dict(claw=int(cz.sum()), pd=int(w["pd_zero"].sum()), pd_any=int(w["pd_zero_any"].sum()), n_waves=len(w))
    w[["id", "start", "end", "bac", "period", "zero_A1", "pd_pst", "pd_big", "pd_dca", "pd_zero", "pd_zero_any"]].to_parquet(AU + "/a1_wave_class.parquet", index=False)
    # --- claw ROI (from claw engine legs) by period, top-10 removal
    e2 = pd.read_parquet(SW + "/out/engine_p02.parquet"); e3 = pd.read_parquet(SW + "/out/engine_p03.parquet")
    c2 = e2[e2["ok"]].groupby("wave").agg(roi=("roi", "mean"), n=("roi", "size"), period=("period", "first")).reset_index()
    c3 = e3[e3["ok"]].groupby("wave").agg(roi=("roi", "mean"), n=("roi", "size"), period=("period", "first")).reset_index()
    out["claw_recalc"] = dict(p02=boot(c2["roi"]), p03=boot(c3["roi"]), ratio=boot_ratio(c2["roi"], c3["roi"]))
    per = {}
    for p in ["2021H2", "2022", "2023", "2024H1"]:
        a = c2[c2.period == p]["roi"]; b = c3[c3.period == p]["roi"]
        per[p] = dict(p02_n=int(len(a)), p02=float(a.mean()) if len(a) else None,
                      p03_n=int(len(b)), p03=float(b.mean()) if len(b) else None,
                      ratio=float(a.mean() / b.mean()) if len(a) and len(b) and b.mean() != 0 else None)
    out["claw_by_period"] = per
    top = c2.sort_values("roi", ascending=False)
    out["top10_p02"] = dict(top10_mean=float(top["roi"].head(10).mean()),
                           share_of_sum=float(top["roi"].head(10).sum() / c2["roi"].sum()),
                           p02_wo_top10=float(top["roi"].iloc[10:].mean()),
                           ratio_wo_top10=float(top["roi"].iloc[10:].mean() / c3["roi"].mean()),
                           ci_wo_top10=boot(top["roi"].iloc[10:])["ci90"])
    # --- re-split P0.2/P0.3 using PD classification, using claw legs where available
    pdz = dict(zip(w["id"], w["pd_zero"]))
    c2["pd_zero"] = c2["wave"].map(pdz); c3["pd_zero"] = c3["wave"].map(pdz)
    a = c2[c2["pd_zero"]]["roi"]; b = c3[~c3["pd_zero"]]["roi"]
    out["resplit_available_legs"] = dict(p02_keep=boot(a), p03_keep=boot(b), ratio=boot_ratio(a, b),
                                        p02_moved_out=int((~c2["pd_zero"]).sum()), p03_moved_out=int(c3["pd_zero"].sum()))
    # --- P0.4 from tsx printDone (lenh that), leg = PST row; ROI = pnl/margin; + DCA attached
    rows = []
    ps = pst.sort_values("s_ms")
    for r in w[~w["pd_zero"]].itertuples():
        x = ps[(ps["s_ms"] >= r.start - 15 * M) & (ps["s_ms"] <= r.end + 60 * M)]
        mins = np.unique(x["s_ms"].to_numpy(np.int64))
        for k, t in enumerate(mins):
            grp = "1" if k == 0 else ("2-5" if k < 5 else "6+")
            for y in x[x["s_ms"] == t].itertuples():
                ad = dca[(dca["sym"] == y.sym) & (dca["s_ms"] > y.s_ms) & (dca["s_ms"] <= y.e_ms)]
                rows.append(dict(wave=r.id, t=int(t), grp=grp, sym=y.sym, roi_leg=y.pnl / y.margin,
                                 roi_cl=(y.pnl + ad["pnl"].sum()) / (y.margin + ad["margin"].sum()),
                                 profit_pct=y.profit))
    p4 = pd.DataFrame(rows)
    p4.to_parquet(AU + "/a1_p04_pd.parquet", index=False)
    out["p04_pd"] = {gname: dict(leg=boot_day(gg["t"], gg["roi_leg"]), cluster=boot_day(gg["t"], gg["roi_cl"]))
                     for gname, gg in p4.groupby("grp")}
    out["p04_pd_check_profit_eq_pnl_over_margin"] = float((p4["roi_leg"] * 100 - p4["profit_pct"]).abs().max())
    # --- tsx printDone vs r1a3 ledger (V2 source check)
    cl = pd.read_parquet("/home/ubuntu/claude_master/w3/opt/b/out/clusters_r1a3_a1.parquet")
    cl = cl[cl["t_first_utc"] < CUT]
    k1 = set(zip(pst["sym"], pst["s_ms"])); k2 = set(zip(cl["sym"].astype(str), cl["t_first_utc"].astype(np.int64)))
    out["tsx_vs_r1a3"] = dict(tsx_pst=len(k1), r1a3_clusters=len(k2), common=len(k1 & k2),
                             only_tsx=len(k1 - k2), only_r1a3=len(k2 - k1))
    m = pst.merge(cl.assign(sym=cl["sym"].astype(str)), left_on=["sym", "s_ms"], right_on=["sym", "t_first_utc"])
    m1 = m[m["n_legs"] == 1]
    out["tsx_vs_r1a3_matched_1leg"] = dict(n=int(len(m1)),
        pnl_absdiff_med=float((m1["pnl_x"] - m1["pnl_y"]).abs().median()) if "pnl_x" in m1 else None,
        frac_ret_le_1e4=float(((m1["pnl_x"] / m1["margin"]) - m1["ret"]).abs().le(1e-4).mean()),
        frac_end_equal=float((m1["e_ms"] == m1["t_end_utc"]).mean()))
    # entry price convention: ledger leg_entry vs res1109 close (bar start ts)
    json.dump(out, open(AU + "/a1_v1.json", "w"), indent=1, default=str, ensure_ascii=False)
    print(json.dumps(out, indent=1, default=str, ensure_ascii=False))

if __name__ == "__main__":
    main()
