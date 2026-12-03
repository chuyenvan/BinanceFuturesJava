#!/usr/bin/env python3
"""A1 audit SW0 - CI90 theo ky cho P0.2 t* (hieu chinh), F, R va P0.3 hieu chinh (bootstrap dot 2000, seed 20261203)."""
import json, numpy as np, pandas as pd
SW = "/home/ubuntu/claude_master/w3/swave"; AU = SW + "/audit"
import importlib.util
sp = importlib.util.spec_from_file_location("ag", AU + "/a1_agg.py"); ag = importlib.util.module_from_spec(sp); sp.loader.exec_module(ag)
T = pd.read_parquet(AU + "/a1_targets.parquet"); R = pd.read_parquet(AU + "/a1_engine_legs.parquet")
e2 = pd.read_parquet(SW + "/out/engine_p02.parquet"); e3 = pd.read_parquet(SW + "/out/engine_p03.parquet")
claw = {(int(w), int(t), str(s)): r for w, t, s, r, o in zip(e2.wave, e2.t, e2.sym, e2.roi, e2.ok) if o}
newm = {(int(w), int(t), str(s)): r for w, t, s, r, o in zip(R.wave, R.t, R.sym, R.roi, R.ok) if o}
ts_ = T[T["var"] == "TSTAR"].copy()
ts_["roi"] = [claw.get(k, newm.get(k, np.nan)) for k in zip(ts_.wave.astype(int), ts_.t.astype(int), ts_.sym.astype(str))]
sets = dict(TSTAR=ag.clus(ts_[np.isfinite(ts_.roi)]), F=ag.clus(R[(R["var"] == "F") & R.ok]), R=ag.clus(R[(R["var"] == "R") & R.ok]),
            P03=ag.clus(pd.concat([e3[e3.ok][["wave", "roi", "period", "bac"]], R[(R["var"] == "P03X") & R.ok][["wave", "roi", "period", "bac"]]])))
out = {}
for k, c in sets.items():
    out[k] = {p: (ag.boot(c[c.period == p]["roi"]) if (c.period == p).sum() > 1 else dict(n=int((c.period == p).sum()), mean=float(c[c.period == p]["roi"].mean()) if (c.period == p).sum() else None)) for p in ag.PER}
    out[k]["excl_2021H2"] = ag.boot(c[c.period != "2021H2"]["roi"])
out["ratio_excl_2021H2_TSTAR"] = ag.ratio(sets["TSTAR"][sets["TSTAR"].period != "2021H2"]["roi"], sets["P03"]["roi"])
json.dump(out, open(AU + "/a1_period_ci.json", "w"), indent=1)
print(json.dumps(out, indent=1))
