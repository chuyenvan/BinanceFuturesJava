#!/usr/bin/env python3
"""A1 audit SW0 - target doc lap: lock tu printDone (tu viet), SP/SY tu wg0_cand (du lieu goc gate),
t* claw (TSTAR, de doi chieu), F (phut dau dot, nhan qua), R (phut dau max_rq>=0.5, nhan qua),
P03X (6 dot bi phan loai sai -> phut PST that dau tien). Kiem symbolPred == SP, sp asc."""
import json, os, glob
import numpy as np, pandas as pd
SW = "/home/ubuntu/claude_master/w3/swave"; AU = SW + "/audit"
CUT = 1719792000000; M = 60000; D = 86400000; TZ = 7 * 3600000
import importlib.util
spec = importlib.util.spec_from_file_location("a1v", AU + "/a1_v1.py"); a1v = importlib.util.module_from_spec(spec); spec.loader.exec_module(a1v)

def main():
    out = {}
    B = np.load("/home/ubuntu/claude_master/w3/wave/tmp/wg0_cand.npz")
    mts = B["mts"].astype(np.int64); fi = B["fi"].astype(np.int64)
    g = np.load(SW + "/tmp/gate_A1_all.npz")
    gts = g["ts"].astype(np.int64)
    j = np.searchsorted(mts, gts); assert np.all(mts[j] == gts)
    SP = B["SP15"][fi[j]][:, :24]; SY = B["SY15"][fi[j]][:, :24]
    max_rq = g["max_rq"].astype(np.float32)
    mp = pd.read_csv("/home/ubuntu/selector_pred_out/symbol_map.csv")
    s2id = dict(zip(mp.symbol.astype(str).str.replace("USDT$", "", regex=True), mp.symId.astype(int)))
    id2s = {v: k for k, v in s2id.items()}
    d = a1v.load_pd(a1v.PDF)
    d["sid"] = d["sym"].map(s2id)
    out["pd_rows_no_sid"] = int(d["sid"].isna().sum())
    # own lock: held at t iff s_ms < t < e_ms (any level)
    lock = np.zeros(SY.shape, bool)
    for sid, s, e in zip(d["sid"], d["s_ms"], d["e_ms"]):
        if not np.isfinite(sid): continue
        a = np.searchsorted(gts, s, "right"); b = np.searchsorted(gts, e, "left")
        if b > a: lock[a:b] |= SY[a:b] == int(sid)
    # check symbolPred == SP at entry minute for PST
    pst = d[d["level"] == "PREDICT_SYMBOL_TRADE"]
    ok = tot = rk_ok = 0
    for r in pst.itertuples():
        k = np.searchsorted(gts, r.s_ms)
        if k >= len(gts) or gts[k] != r.s_ms or not np.isfinite(r.sid): continue
        tot += 1
        hit = np.nonzero(SY[k] == int(r.sid))[0]
        if len(hit) and abs(float(SP[k, hit[0]]) - float(pd.to_numeric(r.symbolPred, errors="coerce"))) < 1e-5:
            ok += 1
    out["symbolPred_eq_SP"] = dict(n=tot, match=ok)
    wc = pd.read_parquet(AU + "/a1_wave_class.parquet")
    rows = []
    def top5(k, wave, var, extra):
        sp = SP[k]; c = np.nonzero(np.isfinite(sp) & ~lock[k])[0]
        if len(c) == 0: return 0
        o = c[np.lexsort((c, sp[c]))][:5]
        for rk, cc in enumerate(o):
            rows.append(dict(wave=int(wave), var=var, t=int(gts[k]), rank=rk + 1, sym=id2s.get(int(SY[k, cc])),
                             sp=float(sp[cc]), max_rq=float(max_rq[k]), **extra))
        return len(o)
    nR_none = 0
    for r in wc.itertuples():
        lo = np.searchsorted(gts, r.start, "left"); hi = np.searchsorted(gts, r.end, "right")
        ex = dict(period=r.period, bac=r.bac)
        if r.pd_zero:
            if hi <= lo: continue
            seg = max_rq[lo:hi]
            top5(lo + int(np.argmax(seg)), r.id, "TSTAR", ex)
            top5(lo, r.id, "F", ex)
            ok5 = np.nonzero(seg >= 0.5)[0]
            if len(ok5): top5(lo + int(ok5[0]), r.id, "R", ex)
            else: nR_none += 1
        if r.zero_A1 and not r.pd_zero:
            x = pst[(pst["s_ms"] >= r.start - 15 * M) & (pst["s_ms"] <= r.end + 60 * M)]
            t1 = int(x["s_ms"].min()); k = np.searchsorted(gts, t1)
            assert gts[k] == t1
            top5(k, r.id, "P03X", ex)
    T = pd.DataFrame(rows)
    T.to_parquet(AU + "/a1_targets.parquet", index=False)
    out["n_by_var"] = T.groupby("var").agg(waves=("wave", "nunique"), legs=("sym", "size")).to_dict("index")
    out["R_waves_never_ge_05"] = nR_none
    # compare TSTAR with claw targets_p02
    c2 = pd.read_parquet(SW + "/out/targets_p02.parquet")
    a = set(zip(T[T["var"] == "TSTAR"]["wave"], T[T["var"] == "TSTAR"]["t"], T[T["var"] == "TSTAR"]["sym"]))
    b = set(zip(c2["wave"], c2["t"], c2["sym"]))
    out["tstar_vs_claw"] = dict(mine=len(a), claw=len(b), common=len(a & b))
    # F / R: same minute as t*?
    tt = T[T["rank"] == 1].pivot_table(index="wave", columns="var", values="t", aggfunc="first")
    out["t_lag_min_tstar_minus_F_quantiles"] = ((tt["TSTAR"] - tt["F"]) / M).quantile([.25, .5, .75, .9]).to_dict()
    out["frac_tstar_eq_F"] = float(((tt["TSTAR"] - tt["F"]) == 0).mean())
    out["frac_tstar_eq_R"] = float(((tt["TSTAR"] - tt["R"]) == 0).dropna().mean())
    # OHLC need: sym-month not in claw cache
    have = {}
    for f in glob.glob(SW + "/tmp/ohlc/*.npz"):
        z = np.load(f); have[os.path.basename(f)[:7]] = set(str(x) for x in z["bases"])
    need = {}
    for r in T.itertuples():
        t0 = r.t; t1 = min(t0 + 22 * D, CUT)
        for ym in pd.period_range(pd.to_datetime(t0, unit="ms"), pd.to_datetime(t1 - 1, unit="ms"), freq="M").astype(str):
            if r.sym not in have.get(ym, set()):
                need.setdefault(ym, set()).add(r.sym)
    out["need_missing_sym_months"] = {k: sorted(v) for k, v in sorted(need.items())}
    out["need_missing_count"] = sum(len(v) for v in need.values())
    json.dump(out, open(AU + "/a1_targets.json", "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in out.items() if k != "need_missing_sym_months"}, indent=1, default=str))
    print("missing months:", {k: len(v) for k, v in need.items()})

if __name__ == "__main__":
    main()
