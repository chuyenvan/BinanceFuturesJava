#!/usr/bin/env python3
"""SW_ENTRY_P0 buoc 2 - mo phong OFFLINE 9 o (E,X) tren nen 1 phut Aerospike, engine thoat exit_engine_b (KHONG sua logic
trailing; chi tham so: ts_hours, ext, legs DCA truyen vao).
Vao (khoa theo prereg):
  E0 = phut goc chan SW cua VA (t0), gia = entry ledger VA (= close nen t0 o ~99 % chan).
  E1 = phut dau t in [t0, t0+120'] co close(t)/close(t-15')-1 >= 0 (chinh coin do; can co ca 2 nen); khong co => bo.
  E2 = phut ket thuc dot D15 (SWAVE_WAVE_END end = lastHot + 15', tu sim.out VA) neu <= t0+240'; khong => bo.
  Gia vao E1/E2 = close nen phut quyet dinh.
Thoat:
  X0 = engine nen X14: arm .07 / giveback 1 / cap .03, time-stop 168h + EXT X14 (SIM_LOSER_TS_EXT_* cua tsx-x14-a1 == swp1-va),
       DCA: chan DCA con LEDGER cua chinh chan VA (thoi diem/gia/ty le USDT so voi leg0), chi khi phut DCA > phut vao moi
       va cum con mo (engine tu bo neu da thoat) [MO-1: engine khong tu quyet DCA; DCA sim chi o tick co tin hieu thi truong].
  X1 = KHONG DCA, trailing nen, time-stop 48h, KHONG EXT.   X2 = nhu X1, time-stop 24h.  [MO-2: X1/X2 tat EXT X14]
Don vi: leg0 notional 1 USDT (qty = 1/entry); chan con qty_unit = qty_VA / notional_leg0_VA. PnL = exit_engine_b.leg_pnl
(phi + 2 slip, funding engine gan leg dau) nhu parity V2. Cum con mo tai C => pnl 0, te = C (nhu score_p1/d0).
Parity (prereg): o E0X0 vs chan VA that, >= 95 % cum khop phut thoat +-1' (khong => DUNG).
Ra: WORK/sim_<E><X>.parquet (1 dong / leg / su kien-seed), WORK/sim_stats_<E>.json."""
import argparse
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402
import se_ohlc as O  # noqa: E402
sys.path.insert(0, C.ENGINE_DIR)
import exit_engine_b as E  # noqa: E402

log = logging.getLogger("se_sim")
F = np.float32


def ext_a1():
    days, hours = set(), 0
    import datetime as dt
    with open("/home/ubuntu/kaggle_sim/out/tsx-x14-a1/prof_run.properties") as fh:
        for ln in fh:
            if not ln.startswith("SIM_LOSER_TS_EXT_"):
                continue
            k, v = ln.strip().split("=", 1)
            if k == "SIM_LOSER_TS_EXT_HOURS":
                hours = int(v.strip())
            elif k == "SIM_LOSER_TS_EXT_DAYS":
                for part in v.strip().split(","):
                    p = part.strip()
                    if not p:
                        continue
                    ab = p.split("-")
                    d0 = dt.date(int(ab[0][:4]), int(ab[0][4:6]), int(ab[0][6:8])).toordinal()
                    d1 = dt.date(int(ab[-1][:4]), int(ab[-1][4:6]), int(ab[-1][6:8])).toordinal()
                    e0 = dt.date(1970, 1, 1).toordinal()
                    days.update(d - e0 for d in range(d0, d1 + 1))
    return days, hours


def params(x, days, hours):
    if x == "X0":
        return E.Params(ext_days=days, ext_hours=hours)
    return E.Params(ts_hours=C.TS_H[x], ext_hours=0, ext_days=None)


def entry_point(e, b, t0, entry_ledger, wave_end):
    """tra (t_e, gia) hoac (None, ly_do)."""
    ts, c = b["ts"], b["c"]
    if e == "E0":
        return t0, float(entry_ledger)
    if e == "E1":
        pos = {int(t): k for k, t in enumerate(ts)}
        for t in range(t0, t0 + C.E1_MAX * C.M + 1, C.M):
            k, k15 = pos.get(t), pos.get(t - 15 * C.M)
            if k is None or k15 is None:
                continue
            if float(c[k]) / float(c[k15]) - 1.0 >= 0.0:
                return t, float(c[k])
        return None, "e1_no_confirm"
    if e == "E2":
        if wave_end < 0:
            return None, "e2_no_wave_end"
        if wave_end - t0 > C.E2_MAX * C.M:
            return None, "e2_gt_240"
        k = int(np.searchsorted(ts, wave_end))
        if k >= len(ts) or int(ts[k]) != wave_end:
            return None, "e2_no_bar"
        return wave_end, float(c[k])
    raise ValueError(e)


def run_one(b, legs, p, tick, fu):
    t_e = legs[0][0]
    t1 = min(t_e + C.WIN, C.CUT)
    k0 = int(np.searchsorted(b["ts"], t_e))
    k1 = int(np.searchsorted(b["ts"], t1))
    bb = {k: v[k0:k1] for k, v in b.items()}
    r = E.simulate(legs, bb, p, tick=tick, funding=fu, bars_until=t1)
    if not r.get("ok"):
        return dict(ok=False, why=str(r.get("why")))
    open_c = bool(r["reason"] == "bars_end" and t1 == C.CUT)
    if open_c:
        pn = [0.0] * len(r["legs_final"])
        t_exit = C.CUT
    else:
        pn = E.leg_pnl(r["legs_final"], r["price"], p, funding_cluster=r["funding_engine"])
        t_exit = int(r["t_exit"])
    return dict(ok=True, status=r["status"], reason=r["reason"], t_exit=t_exit, price=r["price"], open_c=open_c,
                legs=r["legs_final"], pnl=pn, bars_end_not_c=bool(r["reason"] == "bars_end" and not open_c))


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("--e", nargs="*", default=["E0", "E1", "E2"])
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    assert C.sha256(C.PREREG) == C.PREREG_SHA
    C.guard(log)
    ev = pd.read_parquet(C.WORK + "/events.parquet")
    ch = pd.read_parquet(C.WORK + "/children.parquet")
    assert ev["t0"].max() < C.CUT and ch["t"].max() < C.CUT
    chmap = {}
    for r in ch.itertuples(index=False):
        chmap.setdefault((r.seed, int(r.parent_idx)), []).append((int(r.t), float(r.entry), float(r.quantity)))
    ev["ev_id"] = np.arange(len(ev))
    ev = ev.sort_values(["t0", "sym", "seed"], kind="mergesort").reset_index(drop=True)
    if a.limit:
        ev = ev.head(a.limit)
    ticks = E.load_tick_sizes()
    days, hours = ext_a1()
    P = {x: params(x, days, hours) for x in ("X0", "X1", "X2")}
    log.info("EXT X14: %d ngay, %d gio; su kien %d; o E=%s", len(days), hours, len(ev), a.e)
    rows = {(e, x): [] for e in a.e for x in ("X0", "X1", "X2")}
    drop = {e: {} for e in a.e}
    fail = {(e, x): {} for e in a.e for x in ("X0", "X1", "X2")}
    cache = {}
    epc = {}
    t_start = time.time()
    cur_key, b = None, None
    for n, r in enumerate(ev.itertuples(index=False)):
        sym, t0 = str(r.sym), int(r.t0)
        if (sym, t0) != cur_key:
            cur_key = (sym, t0)
            b = O.bars(sym, t0 - 20 * C.M, min(t0 + C.E2_MAX * C.M + C.WIN, C.CUT))
            fu = O.funding(sym)
            tick = ticks.get(sym + "USDT")
        kids = chmap.get((r.seed, int(r.leg_idx)), [])
        n0 = float(r.notional)
        for e in a.e:
            if b is None:
                drop[e]["no_bars"] = drop[e].get("no_bars", 0) + 1
                continue
            ek = (e, sym, t0, float(r.entry) if e == "E0" else 0.0, int(r.wave_end_ms) if e == "E2" else 0)
            if ek not in epc:
                epc[ek] = entry_point(e, b, t0, r.entry, int(r.wave_end_ms))
            t_e, px = epc[ek]
            if t_e is None:
                drop[e][px] = drop[e].get(px, 0) + 1
                continue
            for x in ("X0", "X1", "X2"):
                kk = tuple((t, ep, q / n0) for t, ep, q in kids if t > t_e) if x == "X0" else ()
                ck = (sym, t_e, px, x, kk)
                if ck not in cache:
                    legs = [(t_e, px, float(F(1.0) / F(px)))] + [(t, ep, qu) for t, ep, qu in kk]
                    cache[ck] = run_one(b, legs, P[x], tick, fu)
                res = cache[ck]
                if not res["ok"]:
                    fail[(e, x)][res["why"]] = fail[(e, x)].get(res["why"], 0) + 1
                    continue
                for j, (tl, el, ql) in enumerate(res["legs"]):
                    rows[(e, x)].append((r.ev_id, r.seed, sym, t0, j, int(tl), float(el), float(ql), res["t_exit"],
                                         float(res["pnl"][j]), res["open_c"], res["status"], res["reason"],
                                         res["bars_end_not_c"], len(res["legs"])))
        if (n + 1) % 2000 == 0:
            log.info("%d/%d su kien, cache %d, %.0fs", n + 1, len(ev), len(cache), time.time() - t_start)
    cols = ["ev_id", "seed", "sym", "t0", "leg_no", "t_leg", "entry", "qty_unit", "t_exit", "pnl_unit", "open_c", "status",
            "reason", "bars_end_not_c", "n_legs"]
    st = dict(n_events=int(len(ev)), drop=drop, fail={"%s%s" % k: v for k, v in fail.items()}, n_engine_runs=len(cache),
              sec=time.time() - t_start)
    for (e, x), rr in rows.items():
        d = pd.DataFrame(rr, columns=cols)
        d.to_parquet(C.WORK + "/sim_%s%s%s.parquet" % (e, x, "_lim" if a.limit else ""), index=False)
        st["%s%s" % (e, x)] = dict(n_legs=int(len(d)), n_clusters=int(d["ev_id"].nunique()),
                                   n_open_c=int(d.loc[d["leg_no"] == 0, "open_c"].sum()),
                                   n_bars_end_not_c=int(d.loc[d["leg_no"] == 0, "bars_end_not_c"].sum()),
                                   reason=d.loc[d["leg_no"] == 0, "reason"].value_counts().to_dict())
    json.dump(st, open(C.WORK + "/sim_stats_%s%s.json" % ("".join(a.e), "_lim" if a.limit else ""), "w"), indent=1)
    log.info("XONG %s", json.dumps(st))
    C.guard(log)


if __name__ == "__main__":
    main()
