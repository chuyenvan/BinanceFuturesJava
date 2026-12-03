#!/usr/bin/env python3
"""A1 audit SW0 - tong hop: P0.2/P0.3 hieu chinh theo printDone, bien the nhan qua F/R, theo ky, top-10, S-a..S-d."""
import json
import numpy as np, pandas as pd
SW = "/home/ubuntu/claude_master/w3/swave"; AU = SW + "/audit"
SEED = 20261203; REPS = 2000; D = 86400000
YEARS = (1718557140000 - 1638316800000) / (365.25 * D)
PER = ["2021H2", "2022", "2023", "2024H1"]

def boot(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]; rng = np.random.default_rng(SEED); n = len(v)
    e = np.array([v[rng.integers(0, n, n)].mean() for _ in range(REPS)])
    return dict(n=n, mean=round(float(v.mean()), 5), ci90=[round(float(np.percentile(e, 5)), 5), round(float(np.percentile(e, 95)), 5)])

def ratio(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); rng = np.random.default_rng(SEED)
    r = np.array([a[rng.integers(0, len(a), len(a))].mean() / b[rng.integers(0, len(b), len(b))].mean() for _ in range(REPS)])
    return dict(ratio=round(float(a.mean() / b.mean()), 4), ci90=[round(float(np.percentile(r, 5)), 3), round(float(np.percentile(r, 95)), 3)],
                p_ge_05=round(float((r >= 0.5).mean()), 3))

def clus(L):
    return L.groupby("wave").agg(roi=("roi", "mean"), n=("roi", "size"), period=("period", "first"), bac=("bac", "first")).reset_index()

def summ(c, c3, name):
    b = boot(c["roi"]); per = {}
    for p in PER:
        x = c[c.period == p]["roi"]; y = c3[c3.period == p]["roi"]
        per[p] = dict(n=int(len(x)), mean=round(float(x.mean()), 5) if len(x) else None,
                      p03_n=int(len(y)), p03=round(float(y.mean()), 5) if len(y) else None,
                      ratio=round(float(x.mean() / y.mean()), 3) if len(x) and len(y) else None)
    npos = sum(1 for p in PER if per[p]["mean"] is not None and per[p]["mean"] > 0)
    r = ratio(c["roi"], c3["roi"])
    return dict(name=name, **b, ratio_vs_p03=r, per_period=per, S_b=bool(r["ratio"] >= 0.5 and b["ci90"][0] > 0),
                S_c=f"{npos}/4", S_c_ok=npos >= 3, waves_per_year=round(len(c) / YEARS, 1), S_d=len(c) / YEARS >= 20)

def main():
    T = pd.read_parquet(AU + "/a1_targets.parquet")
    R = pd.read_parquet(AU + "/a1_engine_legs.parquet")
    e2 = pd.read_parquet(SW + "/out/engine_p02.parquet"); e3 = pd.read_parquet(SW + "/out/engine_p03.parquet")
    claw = {(int(w), int(t), str(s)): r for w, t, s, r, o in zip(e2.wave, e2.t, e2.sym, e2.roi, e2.ok) if o}
    newm = {(int(w), int(t), str(s)): r for w, t, s, r, o in zip(R.wave, R.t, R.sym, R.roi, R.ok) if o}
    ts_ = T[T["var"] == "TSTAR"].copy()
    ts_["roi"] = [claw.get((int(w), int(t), str(s)), newm.get((int(w), int(t), str(s)), np.nan)) for w, t, s in zip(ts_.wave, ts_.t, ts_.sym)]
    ts_ = ts_[np.isfinite(ts_["roi"])]
    c3 = clus(pd.concat([e3[e3.ok][["wave", "roi", "period", "bac"]],
                         R[(R["var"] == "P03X") & R.ok][["wave", "roi", "period", "bac"]]]))
    c3_claw = clus(e3[e3.ok])
    cT = clus(ts_)
    cF = clus(R[(R["var"] == "F") & R.ok]); cR = clus(R[(R["var"] == "R") & R.ok])
    out = dict(years=YEARS)
    out["P03_corr"] = dict(claw=boot(c3_claw["roi"]), corrected=boot(c3["roi"]))
    out["P02_TSTAR_corr"] = summ(cT, c3, "P0.2 t* (printDone-classified)")
    out["P02_F_causal_first_minute"] = summ(cF, c3, "F: phut dau dot")
    out["P02_R_causal_first_ge05"] = summ(cR, c3, "R: phut dau max r/q>=0.5")
    # paired bias TSTAR - F on same waves
    m = cT.merge(cF, on="wave", suffixes=("_T", "_F"))
    dlt = (m["roi_T"] - m["roi_F"]).to_numpy()
    out["bias_TSTAR_minus_F_paired"] = dict(**boot(dlt), frac_same_minute=None)
    m2 = cT.merge(cR, on="wave", suffixes=("_T", "_R"))
    out["bias_TSTAR_minus_R_paired_on_R_waves"] = dict(**boot((m2["roi_T"] - m2["roi_R"]).to_numpy()),
                                                       tstar_mean_on_R_waves=round(float(m2["roi_T"].mean()), 5))
    # waves where t*==F: identical legs -> difference arises only from other half
    tt = T[T["rank"] == 1].pivot_table(index="wave", columns="var", values="t", aggfunc="first")
    same = set(tt.index[(tt["TSTAR"] == tt["F"])])
    mm = m[~m["wave"].isin(same)]
    out["bias_on_waves_tstar_ne_F"] = dict(n=int(len(mm)), tstar=boot(mm["roi_T"]), F=boot(mm["roi_F"]))
    top = cT.sort_values("roi", ascending=False)
    out["top10_corr"] = dict(share=round(float(top.roi.head(10).sum() / cT.roi.sum()), 4),
                            wo_top10=boot(top.roi.iloc[10:]), ratio_wo_top10=ratio(top.roi.iloc[10:], c3["roi"]))
    topF = cF.sort_values("roi", ascending=False)
    out["top10_F"] = dict(wo_top10=boot(topF.roi.iloc[10:]), ratio_wo_top10=ratio(topF.roi.iloc[10:], c3["roi"]))
    # S-a
    wc = pd.read_parquet(AU + "/a1_wave_class.parquet")
    sa = wc["bac"].isin(["Q2", "Q3", "Q4"])
    out["S_a_pd"] = round(float(wc.loc[sa, "pd_zero"].mean()), 4)
    json.dump(out, open(AU + "/a1_agg.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__":
    main()
