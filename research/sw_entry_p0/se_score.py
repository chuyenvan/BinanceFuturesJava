#!/usr/bin/env python3
"""SW_ENTRY_P0 buoc 3 - cham 9 o theo prereg (nhu D4 SW_SLEEVE_D0, s = 0,25 co dinh).
Danh muc = nen tsx-x14-<seed> (khong doi) + nhanh SW o (E,X); leg0 notional = s * 0.0225 * E_nen(t_vao - 1') (E_nen = equity
MTM phut cua nen); chan DCA con (X0) cung he so. Khong chiem K24/U/q_t (CAN TREN). MTM phut (d0: gvz_mtm + nguon score_p1,
gia >= C loc) -> chi so NGAY (d0.metrics == score_p1.DevState). Nhanh dung o s=1 roi ghep = nen + s*(nhanh - CAP0) (tuyen tinh).
Cua moi o: (a) dCalmar > 0 o >= 7/8 seed VA CI90 bootstrap (2 000, seed 20261203) can duoi > 0 VA Holm 9 (alpha 0,10 mot phia);
(b) trung vi dmaxDD >= -1 pp; (c) trung vi PnL nhanh 2022 >= 0; (d) PnL nhanh > 0 o >= 3/4 ky (trung vi 8 seed; bao them doc
theo tung seed). Sanity: E0X0 phai tai lap D4 s=0,25 (trung vi dCalmar -0,311 +-0,03) - lech => DUNG.
Ra: OUT/P0.json."""
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402
sys.path.insert(0, C.REPO + "/research/sw_sleeve_d0")
import d0  # noqa: E402  (patch R: ArrState, nguon gia score_p1)

R = d0.R
SP = d0.SP
log = logging.getLogger("se_score")

# [MO-3] sym-ngay THIEU TRON ca o nguon MTM (score_p1) lan Aerospike (se_diag_miss -> WORK/miss_symday.json; 05/12: WAVES
# 2022-04-01, 2022-04-02, chi chan E2 cham). Engine khong thay nen => gia dung yen; MTM bu 1 diem/ngay = close Aerospike cuoi
# cung truoc ngay do (flat). Chi them sym-ngay vang mat hoan toan => nen/o khac khong doi (missing 0 truoc khi bu).
_MISS = C.WORK + "/miss_symday.json"
_FILLX = {}
if os.path.exists(_MISS):
    import se_ohlc as O  # noqa: E402
    for m in json.load(open(_MISS)):
        t0d = int(pd.Timestamp(m["day"]).value // 10 ** 6)
        b = O.bars(m["sym"], t0d - 5 * C.DAY, t0d)
        if b is not None and len(b["ts"]):
            _FILLX.setdefault(m["day"][:7], []).append((m["sym"] + "USDT", t0d, float(b["c"][-1])))
_mc_prev = SP.MT.month_close


def _mc_fillx(ym):
    d = _mc_prev(ym)
    for key, t, px in _FILLX.get(ym, []):
        ts, cl = d.get(key, (np.zeros(0, np.int64), np.zeros(0, np.float32)))
        assert not ((ts >= t) & (ts < t + C.DAY)).any()
        ts2 = np.concatenate([ts, [t]]).astype(np.int64)
        o = np.argsort(ts2, kind="mergesort")
        d[key] = (ts2[o], np.concatenate([cl, np.array([px], np.float32)])[o])
    return d


SP.MT.month_close = _mc_fillx
DAY0_MS = int(pd.Timestamp(R.DAY0).value // 10 ** 6)
PER = ("2021", "2022", "2023", "2024")
PN = d0.PNAME
D4_REF = -0.311
D4_TOL = 0.03
BOOT_N, BOOT_SEED, ALPHA = 2000, 20261203, 0.10


def boot(x):
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(x), size=(BOOT_N, len(x)))
    mb = x[idx].mean(axis=1)
    return float(np.percentile(mb, 5)), float(np.percentile(mb, 95)), float(np.mean(mb <= 0.0))


def branch_legs(sim, barr):
    """sim (1 seed, 1 o) -> DataFrame chan cho R.run_mtm (s = 1)."""
    l0 = sim[sim["leg_no"] == 0][["ev_id", "t_leg"]]
    m_e = ((l0["t_leg"].to_numpy() - DAY0_MS) // C.M).astype(np.int64)
    e_nen = barr[np.clip(m_e - 1, 0, d0.N_MIN - 1)]
    n1 = pd.Series(C.F_LEG0 * e_nen, index=l0["ev_id"].to_numpy())
    k = sim["ev_id"].map(n1).to_numpy(float)
    d = pd.DataFrame(dict(sym=sim["sym"].to_numpy(),
                          ts=pd.to_datetime(sim["t_leg"].to_numpy() + C.TZ, unit="ms"),
                          te=pd.to_datetime(sim["t_exit"].to_numpy() + C.TZ, unit="ms"),
                          entry=sim["entry"].to_numpy(float), quantity=sim["qty_unit"].to_numpy(float) * k,
                          pnl=sim["pnl_unit"].to_numpy(float) * k))
    d["margin"] = d["quantity"] * d["entry"]
    d["notional"] = d["margin"]
    assert (d["ts"] < SP.CUT_LOCAL).all() and (d["te"] <= SP.CUT_LOCAL).all()
    return d.sort_values("ts", kind="mergesort").reset_index(drop=True), float(np.median(n1))


def describe(sim, ev, stats_drop, n_events):
    l0 = sim[sim["leg_no"] == 0]
    g = sim.assign(cap=sim["entry"] * sim["qty_unit"]).groupby("ev_id").agg(pnl=("pnl_unit", "sum"), cap=("cap", "sum"))
    roi = (g["pnl"] / g["cap"] * 100.0)
    x = np.sort(roi.to_numpy())
    k5 = max(1, int(round(0.05 * len(x))))
    first = l0.set_index("ev_id")
    hold = (first["t_exit"] - first["t_leg"]) / C.H
    yr = pd.to_datetime(first["t0"] + C.TZ, unit="ms").dt.year.astype(str)
    byp = {}
    for p in PER:
        r = roi[yr.reindex(roi.index) == p]
        byp[PN[p]] = dict(n=int(len(r)), roi_mean=float(r.mean()) if len(r) else None, win=float((r > 0).mean()) if len(r) else None)
    rs = first["reason"].value_counts().to_dict()
    delay = (first["t_leg"] - first["t0"]) / C.M
    return dict(n_clusters=int(len(g)), n_events=int(n_events), kept_pct=float(len(g) / n_events * 100.0),
                drop=stats_drop, roi_mean=float(roi.mean()), roi_med=float(roi.median()), win=float((roi > 0).mean()),
                roi_p5=float(np.percentile(x, 5)), roi_worst5_mean=float(x[:k5].mean()), roi_min=float(x[0]),
                hold_h_med=float(hold.median()), hold_h_p90=float(hold.quantile(0.9)),
                delay_min_med=float(delay.median()), delay_min_mean=float(delay.mean()),
                reason={k: int(v) for k, v in rs.items()}, n_open_c=int(first["open_c"].sum()),
                n_dca_merged=int((sim["leg_no"] > 0).sum()), by_period=byp)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    t0 = time.time()
    assert C.sha256(C.PREREG) == C.PREREG_SHA
    par = json.load(open(C.WORK + "/parity.json"))
    if not par["PASS"]:
        log.error("PARITY E0X0 KHONG DAT -> DUNG")
        return 6
    ev = pd.read_parquet(C.WORK + "/events.parquet")
    ev["ev_id"] = np.arange(len(ev))
    stats = {}
    for e in ("E0", "E1", "E2"):
        stats.update(json.load(open(C.WORK + "/sim_stats_%s.json" % e)))
        stats["drop_" + e] = json.load(open(C.WORK + "/sim_stats_%s.json" % e))["drop"][e]
        stats["fail_" + e] = json.load(open(C.WORK + "/sim_stats_%s.json" % e))["fail"]
    # ---- nen
    p1 = {"base-" + s: d0.legs_dev("tsx-x14-%s" % s) for s in C.SEEDS}
    r1 = R.run_mtm(p1, workers=3, chunk=30)
    barr = {s: r1["base-" + s]["arr"] for s in C.SEEDS}
    d0j = json.load(open(C.REPO + "/docs/result/sw_sleeve_d0/D0.json"))
    for s in C.SEEDS:
        assert r1["base-" + s]["legacy"]["missing"] == 0
        mb = d0.metrics(barr[s])
        ref = d0j["D4"]["0.25"]["rows"][s]["calmar_base"]
        assert abs(mb["calmar"] - ref) < 1e-9, "nen khong khop D0 %s" % s
    log.info("nen 8 seed khop D0 (Calmar nen)")
    # ---- nhanh
    sims, legs, n1med = {}, {}, {}
    for (e, x) in C.CELLS:
        c = e + x
        sims[c] = pd.read_parquet(C.WORK + "/sim_%s.parquet" % c)
        for s in C.SEEDS:
            d, nm = branch_legs(sims[c][sims[c]["seed"] == s], barr[s])
            legs["%s-%s" % (c, s)] = d
            n1med["%s-%s" % (c, s)] = nm
    log.info("MTM nhanh: %d tag", len(legs))
    r2 = R.run_mtm(legs, workers=3, chunk=30)
    miss = {t: int(r2[t]["legacy"]["missing"]) for t in r2}
    if any(miss.values()):
        log.error("MTM thieu gia: %s", {t: v for t, v in miss.items() if v})
        json.dump(dict(missing=miss), open(C.OUT + "/P0_MISSING.json", "w"), indent=1)
        return 7
    log.info("MTM nhanh xong %.0fs (missing 0)", time.time() - t0)
    # ---- cua
    res = {}
    for (e, x) in C.CELLS:
        c = e + x
        rows = {}
        for s in C.SEEDS:
            br = r2["%s-%s" % (c, s)]["arr"]
            comb = barr[s] + C.S_SIZE * (br - d0.CAP0)
            mb, mc = d0.metrics(barr[s]), d0.metrics(comb)
            bry = {PN[y]: C.S_SIZE * v for y, v in d0.comp_year(br).items()}
            rows[s] = dict(calmar_base=mb["calmar"], calmar_comb=mc["calmar"], d_calmar=mc["calmar"] - mb["calmar"],
                           cagr_base=mb["cagr"], cagr_comb=mc["cagr"], dd_base=mb["maxdd"], dd_comb=mc["maxdd"],
                           d_dd=mc["maxdd"] - mb["maxdd"], branch_pnl=bry, branch_total=float(sum(bry.values())),
                           leg0_n1_med=n1med["%s-%s" % (c, s)])
        dc = np.array([rows[s]["d_calmar"] for s in C.SEEDS])
        ddd = np.array([rows[s]["d_dd"] for s in C.SEEDS])
        bmed = {PN[y]: float(np.median([rows[s]["branch_pnl"][PN[y]] for s in C.SEEDS])) for y in PER}
        lo, hi, p = boot(dc)
        npos = int((dc > 0).sum())
        dseed = {s: int(sum(1 for y in PER if rows[s]["branch_pnl"][PN[y]] > 0)) for s in C.SEEDS}
        res[c] = dict(rows=rows, n_pos=npos, dcalmar_med=float(np.median(dc)), dcalmar_mean=float(dc.mean()), ci90=[lo, hi],
                      p_boot=p, calmar_comb_med=float(np.median([rows[s]["calmar_comb"] for s in C.SEEDS])),
                      d_dd_med=float(np.median(ddd)), branch_med=bmed,
                      a_partial=bool(npos >= 7 and lo > 0), b=bool(np.median(ddd) >= -1.0), c=bool(bmed["2022"] >= 0),
                      d=bool(sum(1 for v in bmed.values() if v > 0) >= 3), d_per_seed=dseed,
                      d_alt_all_seeds_ge3=bool(all(v >= 3 for v in dseed.values())),
                      desc=describe(sims[c], ev, stats.get("drop_" + e, {}), len(ev)))
    order = sorted(res, key=lambda c: res[c]["p_boot"])
    stop = False
    for i, c in enumerate(order):
        al = ALPHA / (len(order) - i)
        rej = (not stop) and res[c]["p_boot"] <= al
        stop = stop or not rej
        res[c]["holm_alpha"] = al
        res[c]["holm_reject"] = bool(rej)
        res[c]["a"] = bool(res[c]["a_partial"] and rej)
        res[c]["PASS"] = bool(res[c]["a"] and res[c]["b"] and res[c]["c"] and res[c]["d"])
    # ---- 5 dot DD sau nhat cua nen: cum mo + dong gop nhanh (pp dinh)
    epi = {}
    for (e, x) in C.CELLS:
        c = e + x
        per_s = {}
        for s in C.SEEDS:
            br = r2["%s-%s" % (c, s)]["arr"]
            sm = sims[c][(sims[c]["seed"] == s) & (sims[c]["leg_no"] == 0)]
            out = []
            for (pi, ti, ri, depth, peak) in d0.episodes(barr[s]):
                pdy = d0.DAY_DATES[pi] + pd.Timedelta(days=1) if pi >= 0 else d0.DAY0
                tdy = d0.DAY_DATES[ti] + pd.Timedelta(days=1)
                a_ms, b_ms = int(pdy.value // 10 ** 6), int(tdy.value // 10 ** 6)
                nopen = int(((sm["t_leg"] < b_ms) & (sm["t_exit"] > a_ms)).sum())
                dbr = d0.at_day(br, ti) - d0.at_day(br, pi)
                out.append(dict(peak=d0.dname(pi), trough=d0.dname(ti), depth=depth, open=nopen,
                                branch_pp=C.S_SIZE * dbr / peak * 100.0))
            per_s[s] = out
        epi[c] = dict(per_seed=per_s,
                      med_open_by_rank=[float(np.median([per_s[s][k]["open"] for s in C.SEEDS])) for k in range(5)],
                      med_pp_by_rank=[float(np.median([per_s[s][k]["branch_pp"] for s in C.SEEDS])) for k in range(5)])
    san = res["E0X0"]["dcalmar_med"]
    sanity = dict(ref=D4_REF, tol=D4_TOL, got=san, ok=bool(abs(san - D4_REF) <= D4_TOL),
                  per_seed_vs_d0={s: res["E0X0"]["rows"][s]["d_calmar"] - d0j["D4"]["0.25"]["rows"][s]["d_calmar"] for s in C.SEEDS})
    passed = [c for c in res if res[c]["PASS"]]
    pick = max(passed, key=lambda c: res[c]["calmar_comb_med"]) if passed else None
    verdict = "DUNG_SANITY" if not sanity["ok"] else ("GO_P1 (%s)" % pick if pick else "DONG")
    out = dict(prereg="PREREG_SW_ENTRY_P0_1205.md @ 80b9f12d sha256 e07ce322", cut_local=str(SP.CUT_LOCAL), s=C.S_SIZE,
               fillx={k: [list(x) for x in v] for k, v in _FILLX.items()},
               check_entry=json.load(open(C.WORK + "/check_entry.json")),
               f_leg0=C.F_LEG0, seeds=list(C.SEEDS), parity=par, sanity=sanity, sim_stats=stats, result=res,
               holm_order=order, episodes=epi, pick=pick, VERDICT=verdict)
    os.makedirs(C.OUT, exist_ok=True)
    json.dump(out, open(C.OUT + "/P0.json", "w"), indent=1, default=float)
    log.info("SANITY E0X0 %s", sanity)
    for c in C.CELLS:
        c = c[0] + c[1]
        r = res[c]
        log.info("%s PASS=%s a=%s(n_pos=%d ci=[%.3f,%.3f] p=%.4f holm=%s) b=%s(%.2f) c=%s(%.0f) d=%s dcal_med=%.3f",
                 c, r["PASS"], r["a"], r["n_pos"], r["ci90"][0], r["ci90"][1], r["p_boot"], r["holm_reject"], r["b"],
                 r["d_dd_med"], r["c"], r["branch_med"]["2022"], r["d"], r["dcalmar_med"])
    log.info("VERDICT %s | %.0fs", verdict, time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
