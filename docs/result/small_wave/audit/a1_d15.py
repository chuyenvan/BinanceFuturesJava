#!/usr/bin/env python3
"""A1 audit SW0 muc 4/5: tinh lai DOC LAP D15 + phut nong + dot (khong import code claw).
Kiem quy uoc ts res1109 vs Aerospike cache claw (OHLC) va vs gia entry printDone."""
import json, glob, os
import numpy as np, pandas as pd
KL = "/home/ubuntu/claude_master/res1109/r1_s1/kl"
SW = "/home/ubuntu/claude_master/w3/swave"; AU = SW + "/audit"
CUT = 1719792000000; M = 60000; H = 3600000; D = 86400000; TZ = 7 * H
ENTRY_CUT = 1718557140000
STABLE = {"USDC", "BUSD", "TUSD", "DAI", "USDP", "FDUSD", "USDD", "GUSD"}
INDEX = {"BTCDOM", "DEFI", "FOOTBALL", "BLUEBIRD"}

def main():
    out = {}
    files = sorted(f for f in glob.glob(KL + "/kline1m-*.parquet") if os.path.basename(f)[8:15] <= "2024-06")
    out["files"] = [os.path.basename(files[0]), os.path.basename(files[-1]), len(files)]
    allsym = set(); prev = None; TS = []; DV = []
    pd_rows = None
    for f in files:
        t = pd.read_parquet(f, columns=["ts", "sym", "close"])
        t = t[t["ts"] < CUT]; assert len(t) == 0 or t["ts"].max() < CUT
        allsym |= set(t["sym"].unique())
        base = t["sym"].astype(str).str.replace("USDT$", "", regex=True)
        t = t[~base.isin(STABLE | INDEX) & (t["close"] > 0)]
        pv = t.pivot_table(index="ts", columns="sym", values="close", aggfunc="last")
        y, m = int(os.path.basename(f)[8:12]), int(os.path.basename(f)[13:15])
        a = int(pd.Timestamp(year=y, month=m, day=1, tz="UTC").value // 10**6)
        b = int((pd.Timestamp(year=y, month=m, day=1, tz="UTC") + pd.offsets.MonthBegin(1)).value // 10**6)
        grid = np.arange(a, min(b, CUT), M, dtype=np.int64)
        pv = pv.reindex(grid)
        lag = pv.copy(); lag.index = lag.index + 15 * M      # close[t-15] dat tai t
        if prev is not None:
            p2 = prev.copy(); p2.index = p2.index + 15 * M
            lag = pd.concat([p2[p2.index >= a], lag])
        lag = lag[~lag.index.duplicated(keep="last")].reindex(grid)
        lag = lag.reindex(columns=pv.columns)
        r = pv.to_numpy(np.float64) / lag.to_numpy(np.float64) - 1.0
        with np.errstate(all="ignore"):
            d15 = np.nanmedian(np.where(np.isfinite(r), r, np.nan), axis=1)
        TS.append(grid); DV.append(d15)
        prev = pv.iloc[-15:]
    ts = np.concatenate(TS); d15 = np.concatenate(DV)
    assert np.all(np.diff(ts) == M)
    out["excluded_present"] = sorted(s for s in allsym if s.replace("USDT", "") in STABLE | INDEX or "USTC" in s)
    np.savez(AU + "/a1_d15.npz", ts=ts, d15=d15)
    # hourly causal threshold
    first = ts[0]; hrs = np.arange(ts[0] // H * H, ts[-1] // H * H + H, H)
    fin = np.isfinite(d15)
    thr = {m_: np.full(len(hrs), np.nan) for m_ in ("lower", "linear")}
    for k, hh in enumerate(hrs):
        if hh - first < 7 * D: continue
        lo = np.searchsorted(ts, hh - 90 * D); hi = np.searchsorted(ts, hh)
        x = d15[lo:hi]; x = x[np.isfinite(x)]
        if len(x) < 100: continue
        for m_ in thr: thr[m_][k] = np.quantile(x, 0.005, method=m_)
    hidx = (ts - hrs[0]) // H
    res = {}
    for m_ in thr:
        th = thr[m_][hidx]
        hot = fin & np.isfinite(th) & (d15 <= th) & (d15 <= -0.01)
        idx = np.nonzero(hot)[0]
        for gapdef, G in (("claw_diff_le15", 15), ("silence_le15", 16)):
            newd = np.concatenate([[True], np.diff(idx) > G])
            st = idx[newd]; en = idx[np.append(np.nonzero(newd)[0][1:] - 1, len(idx) - 1)]
            S = ts[st]; Eend = ts[en]
            keep = S <= ENTRY_CUT
            res[f"{m_}|{gapdef}"] = dict(hot=int(hot.sum()), waves_all=int(len(S)), waves_kept=int(keep.sum()))
            if m_ == "lower" and gapdef == "claw_diff_le15":
                W = pd.DataFrame(dict(start=S[keep], end=Eend[keep]))
    out["recompute"] = res
    cw = pd.read_parquet(SW + "/out/waves.parquet")
    a = set(zip(cw.start, cw.end)); b = set(zip(W.start, W.end))
    out["match_claw_waves_lower_claw"] = dict(claw=len(a), mine=len(b), exact=len(a & b))
    # causal check: thresholds at hour h use only ts < h (by construction) -> verify claw d15 equality
    z = np.load(SW + "/tmp/d15.npz"); cts = z["ts"].astype(np.int64); cd = z["d15"].astype(np.float64)
    j = np.searchsorted(ts, cts); okj = (j < len(ts)) & (ts[np.minimum(j, len(ts)-1)] == cts)
    dd = np.abs(cd[okj] - d15[j[okj]])
    out["d15_vs_claw"] = dict(n=int(okj.sum()), max_abs=float(np.nanmax(dd)), frac_le_1e5=float(np.nanmean(dd <= 1e-5)))
    # ts convention: res1109 close vs Aerospike cache claw C (same ts, +-1)
    ex = []
    for ym, sym, tq in (("2022-05", "BTC", 1652400000000), ("2023-03", "ETH", 1678406400000), ("2024-01", "SOL", 1704801600000)):
        fpath = SW + "/tmp/ohlc/%s.npz" % ym
        if not os.path.exists(fpath): ex.append(dict(ym=ym, miss=True)); continue
        zz = np.load(fpath); bases = [str(x) for x in zz["bases"]]
        if sym not in bases: sym = bases[0]
        i = bases.index(sym); k = np.searchsorted(zz["ts"], tq)
        kl = pd.read_parquet(KL + "/kline1m-%s.parquet" % ym, columns=["ts", "sym", "close"])
        kl = kl[(kl["sym"] == sym + "USDT") & (kl["ts"] >= tq - 2 * M) & (kl["ts"] <= tq + 2 * M)]
        ex.append(dict(sym=sym, ts=tq, key_p7=pd.to_datetime(tq + TZ, unit="ms").strftime("%Y%m%d-%H%M"),
                       aero_C_tm1_t_tp1=[float(zz["C"][i][k - 1]), float(zz["C"][i][k]), float(zz["C"][i][k + 1])],
                       res1109=dict(zip(((kl["ts"] - tq) // M).astype(int).tolist(), kl["close"].astype(float).tolist()))))
    out["ts_examples"] = ex
    # printDone PST entry vs res1109 close at s_ms (bar-start)
    d = pd.read_csv("/home/ubuntu/kaggle_sim/out/tsx-x14-a1/storage/printDone.csv", on_bad_lines="skip")
    d.columns = [c.strip() for c in d.columns]
    d = d[d["level"].astype(str).str.strip() == "PREDICT_SYMBOL_TRADE"].copy()
    d["s_ms"] = pd.to_datetime(d["start"].astype(str).str.strip(), format="%Y%m%d %H:%M").values.astype("datetime64[ms]").astype(np.int64) - TZ
    d = d[(d["s_ms"] < CUT) & (d["s_ms"] >= 1638316800000)]
    d["sym2"] = d["sym"].astype(str).str.strip() + "USDT"
    hits = {-1: 0, 0: 0, 1: 0}; n = 0
    for ym, g in d.groupby(pd.to_datetime(d["s_ms"], unit="ms").dt.strftime("%Y-%m")):
        kl = pd.read_parquet(KL + "/kline1m-%s.parquet" % ym, columns=["ts", "sym", "close"])
        kl = kl[kl["sym"].isin(set(g["sym2"]))].set_index(["sym", "ts"])["close"]
        for r in g.itertuples():
            n += 1
            for o in (-1, 0, 1):
                v = kl.get((r.sym2, r.s_ms + o * M))
                if v is not None and abs(float(v) - float(r.entry)) <= 1e-6 * abs(float(r.entry)): hits[o] += 1
    out["pd_entry_eq_res1109_close"] = dict(n=n, at_t_minus1=hits[-1], at_t=hits[0], at_t_plus1=hits[1])
    json.dump(out, open(AU + "/a1_d15.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__":
    main()
