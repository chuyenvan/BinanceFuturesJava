#!/usr/bin/env python3
"""sw0_engine.py -- P0.2/P0.3 cluster ROI via baseline X14 exit engine on Aerospike 1m OHLC.

P0.2: 0-PASS waves, buy top-5 S1 at t* (equal 1 USDT/leg, lev 1).
P0.3: PASS waves, buy top-5 S1 at first PASS minute.
Entry price = close(bar t*) * (1 + bucket cost) with EXEC bucket table
  NC 0.0007 (bar_ret > -1%), C1 0.0018 (-2% < ret <= -1%), C2 0.0019 (-4% < ret <= -2%),
  C4 0.0032 (ret <= -4%); bar_ret=(close-open)/open of bar t*.
Exit via exit_engine_b baseline (arm .07, giveback 1.0, cap .03, TS 168h, X14 336h);
PnL after fee + ONE exit-side slip (bucket semantics) + engine funding.
Window = [t*, min(t*+22d, CUT)). Delist guard via bars_until.
Outputs: out/engine_p02.parquet, out/engine_p03.parquet, out/engine_summary.json
"""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sw0_ohlc as O  # noqa: E402
import exit_engine_b as E  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
M = 60000
D = 86400000
CUT = 1719792000000
BUCKET = [(0.0007, -0.01), (0.0018, -0.02), (0.0019, -0.04), (0.0032, -1e9)]  # (cost, lower bar_ret bound)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.engine")


def bucket_cost(o, c):
    r = np.float32((np.float32(c) - np.float32(o)) / np.float32(o))
    if not np.isfinite(r):
        return 0.0, r
    if r > -0.01:
        return 0.0007, float(r)
    if r > -0.02:
        return 0.0018, float(r)
    if r > -0.04:
        return 0.0019, float(r)
    return 0.0032, float(r)


def pnl_bucket(legs, price, funding, fee=0.000982, slip=0.000067):
    """Java calTp in bucket mode: fee + 1 slip (entry cost already in priceEntry). float32 order."""
    F = np.float32
    out = []
    pr = F(price)
    for k, (_, e, q) in enumerate(legs):
        e = F(e)
        q = F(q)
        tp = F(F(q * F(pr - e)) - F(F(q * e) * F(fee)))
        tp = F(tp - F(F(q * e) * F(slip)))
        if k == 0:
            tp = F(tp - F(funding))
        out.append(float(tp))
    return out


def one_set(df, tag, ticks, days, hours, p):
    rows = []
    for i, r in enumerate(df.itertuples(index=False)):
        base = str(r.sym)
        t0 = int(r.t)
        t1 = min(t0 + 22 * D, CUT)
        b = O.bars(base, t0, t1)
        if b is None or len(b["ts"]) == 0 or int(b["ts"][0]) != t0:
            rows.append(dict(wave=r.wave, rank=r.rank, sym=base, t=t0, ok=False, why="no_bar_entry"))
            continue
        j0 = int(np.searchsorted(b["ts"], t0))
        c0 = float(b["c"][j0])
        o0 = float(b["o"][j0])
        bc, br = bucket_cost(o0, c0)
        entry = np.float32(c0 * (1.0 + bc))
        qty = np.float32(1.0 / entry)
        legs = [(t0, float(entry), float(qty))]
        fu = O.fetch_funding(base)
        res = E.simulate(legs, b, p, tick=ticks.get(base + "USDT"), funding=fu, bars_until=t1)
        if not res.get("ok"):
            rows.append(dict(wave=r.wave, rank=r.rank, sym=base, t=t0, ok=False,
                             why=str(res.get("why"))))
            continue
        pn = pnl_bucket(legs, res["price"], res["funding_engine"])
        cap = float(np.float32(entry) * np.float32(qty))
        roi = float(sum(pn) / cap) if cap > 0 else np.nan
        rows.append(dict(wave=r.wave, rank=r.rank, sym=base, t=t0, ok=True, why="",
                         status=res["status"], reason=res["reason"], t_exit=int(res["t_exit"]),
                         px_in=float(entry), px_out=float(res["price"]), bar_ret=br, bucket=bc,
                         funding=float(res["funding_engine"]), pnl=float(sum(pn)), cap=cap, roi=roi,
                         held=bool(r.held), sp=float(r.sp), depth=float(r.depth), bac=str(r.bac),
                         period=str(r.period), t_first_ledger=int(r.t_first_ledger) if hasattr(r, "t_first_ledger") else -1))
        if (i + 1) % 200 == 0:
            log.info("%s %d/%d legs, last ok=%s rss=%.2fGB", tag, i + 1, len(df), res["ok"], 0)
    out = pd.DataFrame(rows)
    log.info("%s: legs rows %d ok %d (%.3f)", tag, len(out), int(out["ok"].sum()),
             out["ok"].mean() if len(out) else 0)
    return out


def main():
    ticks = E.load_tick_sizes()
    days, hours = O.ext_days_a1()
    p = E.Params(ext_days=days, ext_hours=hours)
    t2 = pd.read_parquet(WS + "/out/targets_p02.parquet")
    t3 = pd.read_parquet(WS + "/out/targets_p03.parquet")
    # ledger leg ROI check for P0.3 (same sym & t_first == t)
    cl = pd.read_parquet("/home/ubuntu/claude_master/w3/opt/b/out/clusters_r1a3_a1.parquet")
    cl = cl[(cl.t_first_utc < CUT)]
    led = {(str(r.sym), int(r.t_first_utc)): float(r.ret) for r in cl.itertuples()}
    t3 = t3.assign(t_first_ledger=[int(t) if (str(s), int(t)) in led else -1 for s, t in zip(t3.sym, t3.t)])
    t3["ledger_roi"] = [led.get((str(s), int(t)), np.nan) for s, t in zip(t3.sym, t3.t)]
    out2 = one_set(t2, "P0.2", ticks, days, hours, p)
    out2.to_parquet(WS + "/out/engine_p02.parquet", index=False)
    out3 = one_set(t3, "P0.3", ticks, days, hours, p)
    # attach ledger ROI for matched legs
    out3["ledger_roi"] = [led.get((str(s), int(t)), np.nan) for s, t in zip(out3.sym, out3.t)]
    out3.to_parquet(WS + "/out/engine_p03.parquet", index=False)
    summ = {}
    for tag, o in (("p02", out2), ("p03", out3)):
        ok = o[o["ok"]]
        summ[tag] = dict(legs=len(o), ok=int(len(ok)),
                         waves=int(ok["wave"].nunique()) if len(ok) else 0,
                         roi_mean=float(ok["roi"].mean()) if len(ok) else None,
                         roi_median=float(ok["roi"].median()) if len(ok) else None,
                         status=ok["status"].value_counts().to_dict() if len(ok) else {})
        if tag == "p03" and len(ok):
            m = ok.dropna(subset=["ledger_roi"])
            summ["p03_ledger_match"] = dict(n=len(m),
                                            mean_abs_diff=float((m["roi"] - m["ledger_roi"]).abs().mean()) if len(m) else None,
                                            corr=float(m["roi"].corr(m["ledger_roi"])) if len(m) > 2 else None)
    with open(WS + "/out/engine_summary.json", "w") as f:
        json.dump(summ, f, indent=1, ensure_ascii=False)
    log.info("summary %s", json.dumps(summ, ensure_ascii=False))


if __name__ == "__main__":
    main()
