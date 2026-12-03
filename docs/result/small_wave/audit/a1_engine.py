#!/usr/bin/env python3
"""A1 audit SW0 - chay engine NEN (exit_engine_b goc opt/b, chi import) cho target A1:
TSTAR (mau 300 chan doi chieu claw + chan khac claw), F, R, P03X. OHLC: doc cache claw tmp/ohlc (chi doc).
Chan thieu du lieu => ghi no_data (khong tai them). PnL: entry=close(t)*(1+bucket), fee+1 slip+funding (nhu claw [MO-SW0-5])."""
import sys, os, json, datetime as dt, collections
import numpy as np, pandas as pd
sys.path.insert(0, "/home/ubuntu/claude_master/w3/opt/b/code")
import exit_engine_b as E
SW = "/home/ubuntu/claude_master/w3/swave"; AU = SW + "/audit"
CUT = 1719792000000; D = 86400000; F = np.float32
_MC = collections.OrderedDict()

def month(ym):
    if ym in _MC:
        _MC.move_to_end(ym); return _MC[ym]
    p = SW + "/tmp/ohlc/%s.npz" % ym
    if not os.path.exists(p): v = None
    else:
        z = np.load(p); v = dict(ts=z["ts"].astype(np.int64), i={str(x): k for k, x in enumerate(z["bases"])},
                                 O=z["O"], H=z["H"], L=z["L"], C=z["C"])
    _MC[ym] = v
    while len(_MC) > 3: _MC.popitem(last=False)
    return v

def bars(sym, t0, t1):
    yms = pd.period_range(pd.to_datetime(t0, unit="ms"), pd.to_datetime(t1 - 1, unit="ms"), freq="M").astype(str)
    parts = []
    for ym in yms:
        m = month(ym)
        if m is None or sym not in m["i"]: return None, ym
        i = m["i"][sym]; s = (m["ts"] >= t0) & (m["ts"] < t1) & np.isfinite(m["C"][i])
        parts.append((m["ts"][s], m["O"][i][s], m["H"][i][s], m["L"][i][s], m["C"][i][s]))
    t, o, h, l, c = [np.concatenate([p[k] for p in parts]) for k in range(5)]
    return dict(ts=t, o=o, h=h, l=l, c=c), None

def ext_days():
    days, hours = set(), 0
    for ln in open("/home/ubuntu/kaggle_sim/out/tsx-x14-a1/prof_run.properties"):
        if ln.startswith("SIM_LOSER_TS_EXT_HOURS="): hours = int(ln.split("=")[1])
        if ln.startswith("SIM_LOSER_TS_EXT_DAYS="):
            for part in ln.split("=", 1)[1].strip().split(","):
                if not part.strip(): continue
                a, b = part.strip().split("-")[0], part.strip().split("-")[-1]
                d0 = dt.date(int(a[:4]), int(a[4:6]), int(a[6:8])); d1 = dt.date(int(b[:4]), int(b[4:6]), int(b[6:8]))
                for k in range((d1 - d0).days + 1):
                    days.add((d0 + dt.timedelta(k) - dt.date(1970, 1, 1)).days)
    return days, hours

def funding(base):
    p = SW + "/tmp/funding/%s.npz" % base
    if not os.path.exists(p): return None
    z = np.load(p); return z["ts"].astype(np.int64), z["rate"].astype(np.float32)

def bucket(o, c):
    r = (F(c) - F(o)) / F(o)
    return 0.0007 if r > -0.01 else 0.0018 if r > -0.02 else 0.0019 if r > -0.04 else 0.0032

def run_leg(sym, t0, p, ticks):
    t1 = min(t0 + 22 * D, CUT)
    b, miss = bars(sym, t0, t1)
    if b is None: return dict(ok=False, why="no_data:" + str(miss))
    if len(b["ts"]) == 0 or b["ts"][0] != t0: return dict(ok=False, why="no_bar_entry")
    c0, o0 = float(b["c"][0]), float(b["o"][0])
    e = F(c0 * (1.0 + bucket(o0, c0))); q = F(1.0 / e)
    fu = funding(sym)
    res = E.simulate([(t0, float(e), float(q))], b, p, tick=ticks.get(sym + "USDT"), funding=fu, bars_until=t1)
    if not res.get("ok"): return dict(ok=False, why=str(res.get("why")))
    pr = F(res["price"])
    tp = F(F(q * F(pr - e)) - F(F(q * e) * F(0.000982)))
    tp = F(tp - F(F(q * e) * F(0.000067)))
    tp = F(tp - F(res["funding_engine"]))
    return dict(ok=True, roi=float(tp) / float(F(e) * F(q)), status=res["status"], reason=res["reason"],
                t_exit=int(res["t_exit"]), has_fund=fu is not None)

def main():
    days, hours = ext_days()
    p = E.Params(ext_days=days, ext_hours=hours)
    ticks = E.load_tick_sizes()
    T = pd.read_parquet(AU + "/a1_targets.parquet")
    c2 = pd.read_parquet(SW + "/out/engine_p02.parquet")
    claw = {(int(w), int(t), str(s)): r for w, t, s, r in zip(c2.wave, c2.t, c2.sym, c2.roi)}
    ts_ = T[T["var"] == "TSTAR"].copy()
    ts_["key"] = list(zip(ts_.wave.astype(int), ts_.t.astype(int), ts_.sym.astype(str)))
    common = ts_[ts_["key"].isin(claw.keys())]
    rng = np.random.default_rng(20261203)
    samp = common.iloc[rng.choice(len(common), 300, replace=False)]
    diff = ts_[~ts_["key"].isin(claw.keys())]
    jobs = pd.concat([samp.assign(var="TSTAR_VAL"), diff.assign(var="TSTAR_NEW"),
                      T[T["var"].isin(["F", "R", "P03X"])]], ignore_index=True)
    # cache: reuse engine result for identical (sym,t) across variants
    memo = {}; rows = []
    jobs = jobs.sort_values("t").reset_index(drop=True)
    for k, r in enumerate(jobs.itertuples()):
        key = (str(r.sym), int(r.t))
        if key not in memo: memo[key] = run_leg(str(r.sym), int(r.t), p, ticks)
        x = dict(memo[key]); x.update(wave=int(r.wave), var=r.var, t=int(r.t), sym=str(r.sym), rank=int(r.rank),
                                      period=r.period, bac=r.bac)
        if r.var == "TSTAR_VAL": x["roi_claw"] = claw[(int(r.wave), int(r.t), str(r.sym))]
        rows.append(x)
        if k % 1000 == 0: print("leg", k, len(jobs), flush=True)
    R = pd.DataFrame(rows)
    R.to_parquet(AU + "/a1_engine_legs.parquet", index=False)
    v = R[R["var"] == "TSTAR_VAL"]; v = v[v["ok"]]
    out = dict(n_jobs=len(jobs), ok_by_var=R.groupby("var")["ok"].agg(["sum", "size"]).to_dict("index"),
               why_fail=R[~R["ok"]].groupby("var")["why"].agg(lambda s: s.str.split(":").str[0].value_counts().to_dict()).to_dict(),
               val_vs_claw=dict(n=int(len(v)), max_abs=float((v["roi"] - v["roi_claw"]).abs().max()),
                                frac_le_1e6=float((v["roi"] - v["roi_claw"]).abs().le(1e-6).mean())),
               no_funding_legs=int((R["ok"] & ~R.get("has_fund", True).fillna(True).astype(bool)).sum()))
    json.dump(out, open(AU + "/a1_engine.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__":
    main()
