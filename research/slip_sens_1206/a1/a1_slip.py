#!/usr/bin/env python3
"""A1 SLIP_SENS_1206 -- tinh lai DOC LAP theo PREREG_SLIP_SENS_1206 (03359303, sha256 7d122ed0...).
Viet KHONG doc research/slip_sens_1206/slip_sens.py. Chi dung thu vien duoc phep: research/wave_taper/score_wt.py
(nguon gia + DevState + legs_dev) va research/gvz/gvz_mtm.py voi use_fix_midnight(True).
Moi so lieu tu tinh: phan nhom leg, dot D15 tu sim.out wtp-a-<seed>, chi phi vao, equity ngay, CAGR/maxDD/Calmar,
Calmar ky, ti le lai ngay sap, C2 hang so + bootstrap (seed RNG khac 20261206).
VALIDATION machine-only: chi giu leg start < 2024-07-01 +07, dong sim.out < 20240701; chi log so tong hop.
"""
import argparse
import json
import logging
import os
import re
import sys

import numpy as np
import pandas as pd

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
sys.path.insert(0, os.path.join(REPO, "research", "wave_taper"))
import score_wt as SW  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
log = logging.getLogger("a1slip")

MT, R = SW.MT, SW.R
MT.use_fix_midnight(True)
assert R._work is MT._work_vision_v2

SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
assert tuple(SW.SEEDS) == SEEDS
CUT_LOCAL = pd.Timestamp("2024-07-01 00:00")
CUT_S = "20240701"
DAY0 = pd.Timestamp("2021-07-01 00:00")
CAP0 = 35000.0
C_UTC = CUT_LOCAL - pd.Timedelta(hours=7)
YEARS = (C_UTC - pd.Timestamp("2021-07-01 00:00")) / pd.Timedelta(days=365.25)
MIN_C_UTC = int((C_UTC - DAY0) // pd.Timedelta(minutes=1))
MIN_C_LOC = int((CUT_LOCAL - DAY0) // pd.Timedelta(minutes=1))
SCEN = {"S0": (0.0, 0.0, 0.0), "S1": (36.0, 36.0, 36.0), "S2": (127.0, 64.0, 12.0), "S3": (254.0, 128.0, 24.0)}
C2_THR = 250.0
BOOT_N = 1000
BOOT_SEED_A1 = 771206          # KHAC seed tac gia (20261206)
FILLS = os.path.join(REPO, "docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv")
WT_SCORE = os.path.join(REPO, "docs/result/wave_taper/WT_SCORE.json")            # A1 WAVE_TAPER (99dbb90a)
WT_RAW = os.path.join(REPO, "docs/result/wave_taper/WT_SCORE_scorewt_raw.json")    # score_wt goc (co Calmar ky nen)
PERIODS = ("2021H2", "2022", "2023", "2024H1")

RX_WS = re.compile(r"SWAVE_WAVE_START id=(\d+) t=(\d{8} \d\d:\d\d)")
RX_WE = re.compile(r"SWAVE_WAVE_END end=(\d{8} \d\d:\d\d)")
RX_L0 = re.compile(r"WTAPER_LEG0 sym=(\S+) t=(\d{8} \d\d:\d\d) lvl=(\S+) .*?wave=(-?\d+) active=(\w+)")

STATES = []


class A1State(SW.DevState):
    """DevState + giu chuoi equity PHUT (truc UTC, m < C) de A1 tu tinh moi chi so."""

    def __init__(self):
        super().__init__()
        self.mm, self.vv = [], []
        STATES.append(self)

    def feed(self, m_global, eq):
        super().feed(m_global, eq)
        v = np.asarray(eq["legacy"], float)
        m = int(m_global) + np.arange(len(v))
        k = m < MIN_C_UTC
        if k.any():
            self.mm.append(m[k])
            self.vv.append(v[k].copy())


R.MTMState = A1State


def lmin(s):
    t = pd.to_datetime(pd.Series(s), format="%Y%m%d %H:%M")
    return ((t - DAY0) // pd.Timedelta(minutes=1)).to_numpy(np.int64)


def parse_simout(tag):
    p = os.path.join(R.tagdir(tag), "logs", "sim.out")
    ws, we, l0, cur = {}, {}, [], None
    with open(p, errors="ignore") as fh:
        for ln in fh:
            if "SWAVE_WAVE_" in ln:
                m = RX_WS.search(ln)
                if m:
                    if m.group(2)[:8] >= CUT_S:
                        cur = None
                        continue
                    cur = int(m.group(1))
                    ws[cur] = m.group(2)
                    continue
                m = RX_WE.search(ln)
                if m and cur is not None and m.group(1)[:8] < CUT_S:
                    we[cur] = m.group(1)
            elif "WTAPER_LEG0" in ln:
                m = RX_L0.search(ln)
                if m and m.group(2)[:8] < CUT_S:
                    l0.append((m.group(2), int(m.group(4)), m.group(5).lower() == "true"))
    ids = sorted(ws)
    st = lmin([ws[i] for i in ids])
    noend = [i for i in ids if i not in we]
    en = np.array([lmin([we[i]])[0] if i in we else MIN_C_LOC for i in ids], np.int64)
    return ids, st, en, noend, l0


def active_arr(st, en, rule):
    n = MIN_C_LOC + 2
    a, b = st.copy(), en.copy()
    if rule == "[s,e]":
        b = b + 1
    elif rule == "(s,e]":
        a, b = a + 1, b + 1
    elif rule == "(s,e)":
        a = a + 1
    diff = np.zeros(n + 2, np.int64)
    np.add.at(diff, np.clip(a, 0, n), 1)
    np.add.at(diff, np.clip(b, 0, n), -1)
    return np.cumsum(diff)[:n] > 0


def c2_count(tl, flag, only_flag=False):
    """tl: phut mo leg (truc +07, da sort), flag: truot > 250 bps. Tra (so ngay +07, so cua so)."""
    cs = np.concatenate(([0], np.cumsum(flag.astype(np.int64))))
    hi = np.searchsorted(tl, tl, "right")
    lo = np.searchsorted(tl, tl - 1440, "right")
    trig = (cs[hi] - cs[lo]) >= 3
    if only_flag:
        trig &= flag
    tt = tl[trig]
    if not len(tt):
        return 0, 0
    days = len(np.unique(tt // 1440))
    win = 1 + int((np.diff(tt) >= 1440).sum())
    return days, win


def c2_boot(tl, F, only_flag=False):
    """F: (B, n) bool. Tra so ngay C2 moi lan bootstrap (mac dinh luat nguyen van: kiem tai moi lan mo leg;
    only_flag=True: chi kiem tai lan mo leg truot > 250 bps = thoi diem latch that su bat)."""
    B = F.shape[0]
    cs = np.concatenate((np.zeros((B, 1), np.int64), np.cumsum(F, axis=1, dtype=np.int64)), axis=1)
    hi = np.searchsorted(tl, tl, "right")
    lo = np.searchsorted(tl, tl - 1440, "right")
    T = (cs[:, hi] - cs[:, lo]) >= 3
    if only_flag:
        T &= F
    dd = tl // 1440
    starts = np.concatenate(([0], np.where(np.diff(dd) != 0)[0] + 1))
    return np.logical_or.reduceat(T, starts, axis=1).sum(axis=1)


def metrics(Md, Ed, ye_val, act_days):
    peak = np.maximum.accumulate(np.concatenate(([CAP0], Ed)))[1:]
    mdd = min(0.0, float((Ed / peak - 1.0).min() * 100.0))
    cagr = ((Ed[-1] / CAP0) ** (1.0 / YEARS) - 1.0) * 100.0
    per = {}
    bnd = {"2021H2": (0, SW.MIN_YB[2021]), "2022": (SW.MIN_YB[2021], SW.MIN_YB[2022]),
           "2023": (SW.MIN_YB[2022], SW.MIN_YB[2023]), "2024H1": (SW.MIN_YB[2023], MIN_C_UTC)}
    e0m = {"2021H2": CAP0, "2022": ye_val[2021], "2023": ye_val[2022], "2024H1": ye_val[2023]}
    e1m = {"2021H2": ye_val[2021], "2022": ye_val[2022], "2023": ye_val[2023], "2024H1": float(Ed[-1])}
    for p, (pa, pb) in bnd.items():
        k = (Md >= pa) & (Md < pb)
        e0, e1 = e0m[p], e1m[p]
        w = Ed[k]
        pk = np.maximum.accumulate(np.concatenate(([e0], w)))[1:]
        dd = min(0.0, float((w / pk - 1.0).min() * 100.0)) if len(w) else 0.0
        cg = ((e1 / e0) ** (365.25 / ((pb - pa) / 1440.0)) - 1.0) * 100.0
        per[p] = dict(cagr=cg, dd=dd, calmar=(cg / abs(dd) if dd < 0 else None))
    prev = np.concatenate(([CAP0], Ed[:-1]))
    dday = Md // 1440
    kact = np.isin(dday, act_days)
    share = float((Ed - prev)[kact].sum() / (Ed[-1] - CAP0)) if Ed[-1] != CAP0 else None
    return dict(cagr=cagr, maxdd=mdd, calmar=(cagr / abs(mdd) if mdd < 0 else float("inf")), eq_end=float(Ed[-1]),
                periods=per, crash_day_share=share)


def med(x):
    x = [v for v in x if v is not None and np.isfinite(v)]
    return float(np.median(x)) if x else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default=os.path.join(REPO, "docs/result/slip_sens_1206/A1_SLIP_SENS.json"))
    a = ap.parse_args()
    out = dict(prereg="PREREG_SLIP_SENS_1206 @ 03359303", boot_seed_a1=BOOT_SEED_A1, years=YEARS, seeds={})

    # ---------------- fills live (bootstrap)
    f = pd.read_csv(FILLS)
    f["level"] = f["level"].astype(str).str.strip()
    ft = pd.to_datetime(f["t"])
    fb = (f["level"] == "BIG_DOWN").to_numpy()
    fc = (~fb) & (ft >= pd.Timestamp("2026-12-05 05:26")).to_numpy() & (ft < pd.Timestamp("2026-12-05 06:09")).to_numpy()
    fo = ~fb & ~fc
    sl = f["slip_bps"].to_numpy(float)
    emp = {"big": sl[fb], "crash": sl[fc], "other": sl[fo]}
    out["fills"] = {g: dict(n=int(len(v)), mean=float(np.mean(v)), median=float(np.median(v)),
                            n_gt250=int((v > C2_THR).sum())) for g, v in emp.items()}
    out["fills"]["all"] = dict(n=int(len(sl)), mean=float(np.mean(sl)), median=float(np.median(sl)),
                               n_nan=int(np.isnan(sl).sum()))
    log.info("FILLS %s", json.dumps(out["fills"]))

    # ---------------- legs + dot
    legs, info = {}, {}
    wsets = {}
    for s in SEEDS:
        tb = "tsx-x14-%s" % s
        d = SW.legs_dev(tb)
        assert (d["ts"] < CUT_LOCAL).all()
        d["level"] = d["level"].astype(str).str.strip()
        ml = ((d["ts"] - DAY0) // pd.Timedelta(minutes=1)).to_numpy(np.int64)
        assert ml.min() >= 0
        ids, st, en, noend, l0 = parse_simout("wtp-a-%s" % s)
        wsets[s] = set(zip(st.tolist(), en.tolist()))
        ovl = int((st[1:] < en[:-1]).sum())
        rules = {}
        acts = {}
        for rule in ("[s,e)", "[s,e]", "(s,e]", "(s,e)"):
            act = active_arr(st, en, rule)
            acts[rule] = act
            lt = lmin([x[0] for x in l0])
            fl = np.array([x[2] for x in l0])
            rules[rule] = float((act[lt] == fl).mean()) if len(l0) else None
        act = acts["[s,e)"]
        big = (d["level"] == "BIG_DOWN").to_numpy()
        crash = (~big) & act[ml]
        oth = ~big & ~crash
        notional = (d["quantity"] * d["entry"]).to_numpy(float)
        dup = int(d.duplicated(["sym", "start", "entry", "quantity"]).sum())
        vol_ratio = float(np.median(notional / pd.to_numeric(d["volume"], errors="coerce").to_numpy(float)))
        mar_ratio = float(np.median(notional / d["margin"].to_numpy(float)))
        # ngay UTC co >= 1 phut ACTIVE
        aloc = np.where(act[:MIN_C_LOC])[0]
        act_days = np.unique((aloc - 420) // 1440)
        info[s] = dict(n_legs=int(len(d)), n_big=int(big.sum()), n_crash=int(crash.sum()), n_other=int(oth.sum()),
                       n_waves=len(ids), n_waves_noend=len(noend), n_wave_overlap=ovl, n_leg0=len(l0),
                       leg0_match=rules, dup_legs=dup, notional_over_volume_med=vol_ratio,
                       notional_over_margin_med=mar_ratio, levels=d["level"].value_counts().to_dict(),
                       notional_sum=float(notional.sum()), md5=R.md5_of(tb))
        log.info("SEED %s %s", s, json.dumps({k: v for k, v in info[s].items() if k != "levels"}))
        legs[s] = dict(d=d, ml=ml, big=big, crash=crash, oth=oth, notional=notional, act_days=act_days)
    ref = wsets["a1"]
    for s in SEEDS:
        info[s]["waves_symdiff_vs_a1"] = len(wsets[s] ^ ref)
    out["legs"] = info

    # ---------------- C2 hang so + bootstrap
    rng = np.random.default_rng(BOOT_SEED_A1)
    c2 = {}
    pooled, pooled_f = [], []
    for s in SEEDS:
        L = legs[s]
        o = np.argsort(L["ml"], kind="mergesort")
        tl = L["ml"][o]
        g = np.where(L["big"], 0, np.where(L["crash"], 1, 2))[o]
        r = {}
        for sc in ("S2", "S3"):
            slip = np.array(SCEN[sc])[g]
            dn, wn = c2_count(tl, slip > C2_THR)
            dn2, wn2 = c2_count(tl, slip > C2_THR, only_flag=True)
            r[sc] = dict(days=dn, days_per_year=dn / YEARS, windows=wn, days_only_flag=dn2, windows_only_flag=wn2)
        F = np.zeros((BOOT_N, len(tl)), bool)
        mcost = np.zeros(BOOT_N)
        notl = L["notional"][o]
        for gi, key in enumerate(("big", "crash", "other")):
            k = np.where(g == gi)[0]
            e = emp[key]
            S = e[rng.integers(0, len(e), size=(BOOT_N, len(k)))]
            F[:, k] = S > C2_THR
            mcost += (S * notl[k][None, :]).sum(axis=1) / 1e4
        nd = c2_boot(tl, F) / YEARS
        nf = c2_boot(tl, F, only_flag=True) / YEARS
        pooled.append(nd)
        pooled_f.append(nf)
        r["boot"] = dict(median=float(np.median(nd)), p90=float(np.percentile(nd, 90)), mean_cost=float(mcost.mean()),
                         median_only_flag=float(np.median(nf)), p90_only_flag=float(np.percentile(nf, 90)))
        c2[s] = r
        log.info("C2 %s %s", s, json.dumps(r))
    P = np.concatenate(pooled)
    PF = np.concatenate(pooled_f)
    out["c2"] = dict(seeds=c2, boot_pooled=dict(median=float(np.median(P)), p90=float(np.percentile(P, 90)), n=int(len(P)),
                                                median_only_flag=float(np.median(PF)), p90_only_flag=float(np.percentile(PF, 90))),
                     S3_days_per_year_only_flag_med=med([c2[s]["S3"]["days_only_flag"] / YEARS for s in SEEDS]),
                     S3_days_per_year_med=med([c2[s]["S3"]["days_per_year"] for s in SEEDS]),
                     S2_days_per_year_med=med([c2[s]["S2"]["days_per_year"] for s in SEEDS]))
    log.info("C2 POOLED %s S3 med %.3f/nam S2 med %.3f/nam", json.dumps(out["c2"]["boot_pooled"]),
             out["c2"]["S3_days_per_year_med"], out["c2"]["S2_days_per_year_med"])

    # ---------------- MTM
    tags = ["tsx-x14-%s" % s for s in SEEDS]
    res = R.run_mtm({t: legs[s]["d"] for t, s in zip(tags, SEEDS)}, workers=a.workers, chunk=30)
    assert len(STATES) == len(tags)
    for t, stt in zip(tags, STATES):
        assert int(res[t]["legacy"]["missing"]) == 0, t
        assert abs(res[t]["dev"]["eq_end"] - stt.last) < 1e-9, "thu tu state lech %s" % t
    wt = json.load(open(WT_SCORE))
    rows0 = wt["variants"]["TA"]["seeds"]
    raw = json.load(open(WT_RAW))
    rowsr = raw["result"]["TA"]["rows"]
    scen = {sc: {} for sc in SCEN}
    sanity, sanity_info = {}, {}
    for s, t, stt in zip(SEEDS, tags, STATES):
        M = np.concatenate(stt.mm)
        V = np.concatenate(stt.vv)
        assert (np.diff(M) > 0).all()
        day = M // 1440
        last = np.concatenate((np.where(np.diff(day) != 0)[0], [len(M) - 1]))
        Md, E0 = M[last], V[last]
        L = legs[s]
        m0u = L["ml"] - 420
        o = np.argsort(m0u, kind="mergesort")
        m0s = m0u[o]
        yem = {y: SW.MIN_YB[y] - 1 for y in (2021, 2022, 2023)}
        for sc, (cb, cc, co) in SCEN.items():
            slip = np.where(L["big"], cb, np.where(L["crash"], cc, co))
            cost = (slip / 1e4 * L["notional"])[o]
            cc_ = np.concatenate(([0.0], np.cumsum(cost)))
            Ed = E0 - cc_[np.searchsorted(m0s, Md, "right")]
            yv = {}
            for y, my in yem.items():
                i = int(np.searchsorted(M, my, "right")) - 1
                yv[y] = float(V[i] - cc_[np.searchsorted(m0s, M[i], "right")])
            mt = metrics(Md, Ed, yv, L["act_days"])
            mt["cost_total"] = float(cost.sum())
            scen[sc][s] = mt
        b = rows0[s]
        m0 = scen["S0"][s]
        rel = dict(calmar=abs(m0["calmar"] / b["calmar_base"] - 1), cagr=abs(m0["cagr"] / b["cagr_base"] - 1),
                   maxdd=abs(m0["maxdd"] / b["maxdd_base"] - 1))
        info_rel = {}
        for p in PERIODS:
            cbp = rowsr[s]["periods"][p]["calmar_base"]
            if cbp is not None and m0["periods"][p]["calmar"] is not None:
                info_rel["calmar_" + p + "_vs_raw_v1"] = abs(m0["periods"][p]["calmar"] / cbp - 1)
        info_rel["calmar_vs_raw_v1"] = abs(m0["calmar"] / rowsr[s]["calmar_base"] - 1)
        info_rel["dev_lib_calmar"] = abs(m0["calmar"] / res[t]["dev"]["calmar"] - 1)
        sanity[s] = rel
        sanity_info[s] = info_rel
        log.info("SANITY %s max rel %.2e | info %s", s, max(rel.values()), json.dumps(info_rel))
    out["sanity_S0_vs_WT_SCORE"] = dict(rows=sanity, max_rel=max(max(r.values()) for r in sanity.values()),
                                        info_vs_raw=sanity_info,
                                        wt_md5_match={s: raw["runs"]["tsx-x14-%s" % s]["md5"] == info[s]["md5"] for s in SEEDS},
                                        wt_base=raw["base"])
    log.info("SANITY max rel %.2e md5 %s", out["sanity_S0_vs_WT_SCORE"]["max_rel"], out["sanity_S0_vs_WT_SCORE"]["wt_md5_match"])
    summ = {}
    for sc in SCEN:
        z = scen[sc]
        summ[sc] = dict(
            calmar_med=med([z[s]["calmar"] for s in SEEDS]), calmar_min=min(z[s]["calmar"] for s in SEEDS),
            calmar_max=max(z[s]["calmar"] for s in SEEDS),
            cagr_med=med([z[s]["cagr"] for s in SEEDS]), cagr_min=min(z[s]["cagr"] for s in SEEDS),
            cagr_max=max(z[s]["cagr"] for s in SEEDS),
            maxdd_med=med([z[s]["maxdd"] for s in SEEDS]), maxdd_min=min(z[s]["maxdd"] for s in SEEDS),
            maxdd_max=max(z[s]["maxdd"] for s in SEEDS),
            n_cagr_pos=int(sum(z[s]["cagr"] > 0 for s in SEEDS)),
            periods_calmar_med={p: med([z[s]["periods"][p]["calmar"] for s in SEEDS]) for p in PERIODS},
            crash_day_share_med=med([z[s]["crash_day_share"] for s in SEEDS]),
            cost_total_med=med([z[s]["cost_total"] for s in SEEDS]))
        log.info("SCEN %s %s", sc, json.dumps(summ[sc]))
    r1 = summ["S2"]["calmar_med"] / summ["S0"]["calmar_med"]
    v = dict(ratio_S2_S0=r1, thr=0.75 * summ["S0"]["calmar_med"], rule1=bool(r1 >= 0.75),
             S3_n_cagr_pos=summ["S3"]["n_cagr_pos"], rule2=bool(summ["S3"]["n_cagr_pos"] >= 7))
    v["verdict"] = "EDGE CON" if (v["rule1"] and v["rule2"]) else "EDGE NGUY CO"
    leg_med = {k: med([info[s][k] for s in SEEDS]) for k in ("n_big", "n_crash", "n_other", "n_waves", "n_legs")}
    out.update(scen=scen, summary=summ, verdict=v, leg_med=leg_med)
    log.info("LEG_MED %s", json.dumps(leg_med))
    log.info("VERDICT %s", json.dumps(v))
    json.dump(out, open(a.out, "w"), indent=1, default=float)
    log.info("ghi %s", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
