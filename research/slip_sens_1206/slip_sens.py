#!/usr/bin/env python3
"""SLIP_SENS_1206 — do nhay edge DEV voi truot gia VAO kieu live (PREREG_SLIP_SENS_1206 @ 03359303, sha256 7d122ed0).
CHI DEV: chan start < 2024-07-01 00:00 +07 (score_wt.legs_dev: loc ts < C TRUOC khi dung; mo qua C => te = C, pnl = 0).
Khong chay sim, khong in dong chan/printDone/sim.out nao; moi dong sim.out loc ngay < 20240701 TRUOC khi giu.

- Equity phut S0: gvz_mtm v2 (use_fix_midnight(True)) qua bo va nguon gia + DevState cua research/wave_taper/score_wt.py.
- Kich ban S1..S3 (bac 1): E_S(m) = E_S0(m) - sum_{leg: m0 <= m} slip_i * quantity_i * entry_i.
- Dot D15 nhan qua (ERRATA2): dong SWAVE_WAVE_START/END cua sim.out wtp-a-<seed> (output SwavePolicy), regex nhu
  research/sw_sleeve_d0/d0.py::wave_info; kiem khop co active= cua WTAPER_LEG0 (>= 99 %).
- C2 proxy: ngay +07 co >= 3 leg truot > 250 bps trong (t - 24h, t]; S2/S3 hang so + bootstrap 1 000 lan tu 62 fill live.
Usage: slip_sens.py [--workers 3] [--out DIR]
"""
import argparse
import json
import logging
import os
import re
import sys
import time

import numpy as np
import pandas as pd

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
sys.path.insert(0, REPO + "/research/wave_taper")
import score_wt as SW  # noqa: E402  (va MT/R: nguon gia k2021 + res1109 kl + fill kl v3, cat C, DevState)

MT, R = SW.MT, SW.R
log = logging.getLogger("slip_sens")

PREREG = REPO + "/docs/prereg/PREREG_SLIP_SENS_1206.md"
PREREG_SHA = "7d122ed05c95cfa72cc7beeb72dcf52a28383b7ee735b278398bc1112a4e27b1"
WT_JSON = REPO + "/docs/result/wave_taper/WT_SCORE.json"
WT_RAW = REPO + "/docs/result/wave_taper/WT_SCORE_scorewt_raw.json"
WT_V2 = "/home/ubuntu/claude_master/w3/mtm_fix_1206/rs_wt_v2.json"
FILLS = REPO + "/docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv"
OUT = REPO + "/docs/result/slip_sens_1206"
SEEDS = SW.SEEDS
BASE = "tsx-x14"
WAVE_SRC = "wtp-a"
CAP0 = float(R.CAP0)
N_MIN = int(SW.MIN_C)
DAY0 = pd.Timestamp(R.DAY0)
YEARS_SPAN = (SW.C_UTC - SW.SIM0_UTC) / pd.Timedelta(days=365.25)
PERIODS = SW.PERIODS
SCEN = {"S0": (0.0, 0.0, 0.0), "S1": (36.0, 36.0, 36.0), "S2": (127.0, 64.0, 12.0), "S3": (254.0, 128.0, 24.0)}
GROUPS = ("BIG_DOWN", "IN_WAVE", "OUT")
C2_BPS = 250.0
C2_N = 3
C2_WIN = 1440
BOOT_N, BOOT_SEED = 1000, 20261206
LIVE_WAVE = (pd.Timestamp("2026-12-05 05:26"), pd.Timestamp("2026-12-05 06:09"))
SANITY_REL = 1e-3
RX_WS = re.compile(r"SWAVE_WAVE_START id=(\d+) t=(\d{8} \d\d:\d\d) d15=(-?[\d.eE-]+) thr=(-?[\d.eE-]+)")   # = d0.RX_WS
RX_WE = re.compile(r"SWAVE_WAVE_END end=(\d{8} \d\d:\d\d)")                                              # = d0.RX_WE
RX_L0 = re.compile(r"WTAPER_LEG0 sym=(\S+) t=(\d{8} \d\d:\d\d) lvl=(\S+) k=(\d+) m=(\S+) wave=(-?\d+) active=(true|false)")
CUT8 = "20240701"

DAY_END = np.unique(np.concatenate([np.arange(1439, N_MIN, 1440), [N_MIN - 1]]))


# ------------------------------------------------------------------ MTM theo phut (giong d0.ArrState, tren DevState score_wt)
class ArrState(SW.DevState):
    def __init__(self):
        super().__init__()
        self.arr = np.full(N_MIN, np.nan)

    def feed(self, m_global, eq):
        super().feed(m_global, eq)
        v = np.asarray(eq["legacy"], float)
        a = int(m_global)
        b = min(a + len(v), N_MIN)
        if b > a:
            self.arr[a:b] = v[:b - a]


def _ffill(a):
    a = a.copy()
    if np.isnan(a[0]):
        a[0] = CAP0
    idx = np.where(~np.isnan(a), np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    return a[idx]


_res_prev = R._mtm_result


def _res_arr(st):
    out = _res_prev(st)
    out["arr"] = _ffill(st.arr)
    return out


R.MTMState = ArrState
R._mtm_result = _res_arr


def loc_to_min(s):
    """'YYYYMMDD HH:MM' (+07) -> phut UTC tu DAY0."""
    t = pd.to_datetime(s, format="%Y%m%d %H:%M") - pd.Timedelta(hours=7)
    return int((t - DAY0) // pd.Timedelta(minutes=1))


def metrics(arr):
    """Dinh nghia = score_wt.DevState.devres (CHINH: maxDD ngay UTC, dinh tu CAP0; ky +07)."""
    daily = arr[DAY_END]
    pk = np.maximum.accumulate(np.concatenate(([CAP0], daily)))[1:]
    mdd = float(min(0.0, ((daily / pk - 1.0) * 100.0).min()))
    last = float(arr[-1])
    cagr = ((last / CAP0) ** (1.0 / YEARS_SPAN) - 1.0) * 100.0
    ye = {y: float(arr[SW.MIN_YB[y] - 1]) for y in (2021, 2022, 2023)}
    prevy = {"2021H2": None, "2022": 2021, "2023": 2022, "2024H1": 2023}
    per = {}
    for p, (pa, pb) in SW.MIN_P.items():
        e0 = CAP0 if prevy[p] is None else ye[prevy[p]]
        e1 = last if p == "2024H1" else ye[int(p[:4])]
        k = (DAY_END >= pa) & (DAY_END < pb)
        d = daily[k]
        pkp = np.maximum.accumulate(np.concatenate(([e0], d)))[1:]
        dd = float(min(0.0, ((d / pkp - 1.0) * 100.0).min())) if len(d) else 0.0
        days = (pb - pa) / 1440.0
        cg = ((e1 / e0) ** (365.25 / days) - 1.0) * 100.0
        per[p] = dict(cagr=cg, dd=dd, calmar=(cg / abs(dd) if dd < 0 else None))
    return dict(eq_end=last, cagr=cagr, maxdd=mdd, calmar=(cagr / abs(mdd) if mdd < 0 else float("inf")), periods=per)


def crash_share(arr, active):
    daily = arr[DAY_END]
    prev = np.concatenate(([CAP0], daily[:-1]))
    dchg = daily - prev
    day_starts = np.concatenate(([0], DAY_END[:-1] + 1))
    cs = np.concatenate(([0], np.cumsum(active.astype(np.int64))))
    is_crash = (cs[DAY_END + 1] - cs[day_starts]) > 0
    tot = float(arr[-1] - CAP0)
    return dict(share=(float(dchg[is_crash].sum()) / tot if tot else None), pnl_crash_days=float(dchg[is_crash].sum()),
                pnl_total=tot, n_crash_days=int(is_crash.sum()), n_days=int(len(daily)))


# ------------------------------------------------------------------ dot D15 + kiem co active
def waves_of(tag):
    p = os.path.join(R.tagdir(tag), "logs", "sim.out")
    ws, cur, l0 = {}, None, []
    with open(p, errors="ignore") as fh:
        for ln in fh:
            if "SWAVE_WAVE" in ln:
                m = RX_WS.search(ln)
                if m:
                    if m.group(2)[:8] >= CUT8:
                        cur = None
                        continue
                    cur = int(m.group(1))
                    ws[cur] = dict(t=m.group(2), end=None)
                    continue
                m = RX_WE.search(ln)
                if m and cur is not None:
                    if m.group(1)[:8] < CUT8:
                        ws[cur]["end"] = m.group(1)
                    cur = None
                continue
            if "WTAPER_LEG0" in ln:
                m = RX_L0.search(ln)
                if m and m.group(2)[:8] < CUT8:
                    l0.append((m.group(1), m.group(2), m.group(3), m.group(7) == "true"))
    iv = []
    for w in sorted(ws):
        a = loc_to_min(ws[w]["t"])
        b = N_MIN if ws[w]["end"] is None else loc_to_min(ws[w]["end"])
        iv.append((a, b))
    return np.array(iv, np.int64).reshape(-1, 2), l0


def active_array(iv, incl_start=True, incl_end=False):
    act = np.zeros(N_MIN + 1, np.int64)
    for a, b in iv:
        a2 = a if incl_start else a + 1
        b2 = b + 1 if incl_end else b
        a2, b2 = max(0, a2), min(N_MIN, b2)
        if b2 > a2:
            act[a2] += 1
            act[b2] -= 1
    return np.cumsum(act)[:N_MIN] > 0


# ------------------------------------------------------------------ C2
def c2_count(m0, slip):
    """m0: phut UTC (sap xep), slip bps. Tra (so ngay +07 bat, so su kien gom < 24h)."""
    T = m0[slip > C2_BPS]
    if len(T) < C2_N:
        return 0, 0
    T = np.sort(T)
    cnt = np.searchsorted(T, T, "right") - np.searchsorted(T, T - C2_WIN, "right")
    trig = T[cnt >= C2_N]
    if not len(trig):
        return 0, 0
    days = np.unique((trig + 420) // 1440)
    ev = 1 + int((np.diff(trig) >= C2_WIN).sum())
    return int(len(days)), ev


def sha256(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def q(x, p):
    return float(np.percentile(np.asarray(x, float), p))


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    t0 = time.time()
    assert sha256(PREREG) == PREREG_SHA, "prereg sha khong khop"
    MT.use_fix_midnight(True)
    assert R._work is MT._work_vision_v2

    # ---- live fills -> 3 nhom
    f = pd.read_csv(FILLS)
    f["t"] = pd.to_datetime(f["t"])
    f["level"] = f["level"].astype(str).str.strip()
    g = np.where(f["level"] == "BIG_DOWN", 0, np.where((f["t"] >= LIVE_WAVE[0]) & (f["t"] < LIVE_WAVE[1]), 1, 2))
    live = {GROUPS[i]: f.loc[g == i, "slip_bps"].to_numpy(float) for i in range(3)}
    live_desc = {k: dict(n=int(len(v)), mean=float(v.mean()), median=float(np.median(v)), max=float(v.max()),
                         n_gt250=int((v > C2_BPS).sum())) for k, v in live.items()}
    assert sum(len(v) for v in live.values()) == 62
    log.info("live fills: %s", live_desc)

    # ---- chan DEV + dot
    legs, waves, wchk = {}, {}, {}
    for s in SEEDS:
        d = SW.legs_dev("%s-%s" % (BASE, s))
        d["level"] = d["level"].astype(str).str.strip()
        d["m0"] = ((d["ts"] - pd.Timedelta(hours=7) - DAY0) // pd.Timedelta(minutes=1)).astype(np.int64)
        assert (d["m0"] < N_MIN).all() and (d["m0"] >= 0).all()
        iv, l0 = waves_of("%s-%s" % (WAVE_SRC, s))
        waves[s] = iv
        # kiem co active (WTAPER_LEG0) vs luat khoang
        lm = np.array([loc_to_min(x[1]) for x in l0], np.int64)
        fl = np.array([x[3] for x in l0], bool)
        rates = {}
        for nm, (i_s, i_e) in {"[start,end)": (True, False), "[start,end]": (True, True), "(start,end)": (False, False),
                               "(start,end]": (False, True)}.items():
            act = active_array(iv, i_s, i_e)
            rates[nm] = float((act[np.clip(lm, 0, N_MIN - 1)] == fl).mean()) if len(lm) else None
        # khop gio printDone wtp-a vs WTAPER_LEG0 (cung truc +07)
        pdw = SW.legs_dev("%s-%s" % (WAVE_SRC, s))
        keys = set(zip(pdw["sym"].astype(str).str.strip(), pdw["start"].astype(str).str.strip()))
        hit = float(np.mean([(x[0].replace("USDT", ""), x[1]) in keys or (x[0], x[1]) in keys for x in l0])) if l0 else None
        wchk[s] = dict(n_waves_dev=int(len(iv)), n_leg0_lines_dev=int(len(l0)), n_active_true=int(fl.sum()),
                       match_rate=rates, leg0_time_in_printdone=hit)
        legs[s] = d
        log.info("%s: %d chan DEV | %d dot DEV | WTAPER_LEG0 %d (active %d) khop %s | gio leg0 trong printDone %.4f",
                 s, len(d), len(iv), len(l0), int(fl.sum()), rates, hit if hit is not None else float("nan"))
    rule = "[start,end)"
    worst = min(wchk[s]["match_rate"][rule] for s in SEEDS)
    if worst < 0.99:
        alt = max(wchk[SEEDS[0]]["match_rate"], key=lambda k: min(wchk[s]["match_rate"][k] for s in SEEDS))
        if min(wchk[s]["match_rate"][alt] for s in SEEDS) >= 0.99:
            log.warning("luat [start,end) khop %.4f < 0.99 -> dung bien khop co: %s", worst, alt)
            rule = alt
        else:
            log.error("co active khong khop luat khoang nao (>= 0.99) -> DUNG")
            return 4
    i_s, i_e = rule[0] == "[", rule[-1] == "]"
    ref = {tuple(x) for x in waves[SEEDS[0]].tolist()}
    wave_diff = {s: dict(only_this=len({tuple(x) for x in waves[s].tolist()} - ref),
                         only_a1=len(ref - {tuple(x) for x in waves[s].tolist()})) for s in SEEDS}
    log.info("luat dot: %s | khac tap dot so voi a1: %s", rule, wave_diff)

    # ---- MTM S0
    tags = {"%s-%s" % (BASE, s): legs[s].drop(columns=["m0"]) for s in SEEDS}
    res = R.run_mtm(tags, workers=a.workers, chunk=30)
    for t in res:
        assert res[t]["legacy"]["missing"] == 0, "MTM thieu gia %s: %d" % (t, res[t]["legacy"]["missing"])
    log.info("MTM xong %.0fs", time.time() - t0)

    # ---- sanity: mang phut == DevState; S0 == WT_SCORE.json nen
    wt = json.load(open(WT_JSON))["variants"]["TA"]["seeds"]          # WT_SCORE.json (ban A1 doc lap): nen tung seed
    wtr = json.load(open(WT_RAW))["result"]["TA"]["rows"]             # score_wt raw (thuoc v1): Calmar ky nen - CHI BAO
    wv2 = json.load(open(WT_V2))["dev"]                                # MTM_FIX_1206 cham lai WT bang v2: Calmar ky nen (doi chieu)
    assert json.load(open(WT_V2))["work"] == "_work_vision_v2"
    sanity, ok = {}, True
    for s in SEEDS:
        t = "%s-%s" % (BASE, s)
        arr, dv = res[t]["arr"], res[t]["dev"]
        m = metrics(arr)
        e_dev = max(abs(m["calmar"] - dv["calmar"]), abs(m["maxdd"] - dv["maxdd"]), abs(m["cagr"] - dv["cagr"]),
                    max(abs(m["periods"][p]["calmar"] - dv["periods"][p]["calmar"]) for p in PERIODS))
        r = wt[s]
        pairs = [("calmar", m["calmar"], r["calmar_base"]), ("cagr", m["cagr"], r["cagr_base"]), ("maxdd", m["maxdd"], r["maxdd_base"])]
        pairs += [("calmar_" + p, m["periods"][p]["calmar"], wv2[t]["periods"][p]["calmar"]) for p in PERIODS]
        pairs += [("v2ref_" + k, m[k], wv2[t][k]) for k in ("calmar", "cagr", "maxdd")]
        rel = {k: abs(x - y) / max(abs(y), 1e-12) for k, x, y in pairs}
        rel_v1 = {p: abs(m["periods"][p]["calmar"] - wtr[s]["periods"][p]["calmar_base"]) / abs(wtr[s]["periods"][p]["calmar_base"])
                  for p in PERIODS}
        sanity[s] = dict(vs_devstate_abs=e_dev, vs_wt_rel=rel, max_rel=max(rel.values()), info_period_rel_vs_v1_raw=rel_v1)
        if e_dev > 1e-6 or max(rel.values()) > SANITY_REL:
            ok = False
    log.info("SANITY S0 vs WT_SCORE (max rel %.2e) / DevState (max abs %.2e): %s",
             max(v["max_rel"] for v in sanity.values()), max(v["vs_devstate_abs"] for v in sanity.values()), "DAT" if ok else "KHONG DAT")
    os.makedirs(a.out, exist_ok=True)
    if not ok:
        json.dump(dict(sanity=sanity, wave_check=wchk), open(os.path.join(a.out, "SLIP_SENS_SANITY_FAIL.json"), "w"), indent=1, default=float)
        log.error("SANITY KHONG DAT -> DUNG")
        return 3

    # ---- kich ban
    rows, grp_info, c2 = {}, {}, {}
    rng = np.random.default_rng(BOOT_SEED)
    boot_days, boot_ev, boot_seed_med, boot_cost = [], [], {}, {}
    for s in SEEDS:
        t = "%s-%s" % (BASE, s)
        d = legs[s]
        act = active_array(waves[s], i_s, i_e)
        m0 = d["m0"].to_numpy(np.int64)
        grp = np.where(d["level"].to_numpy() == "BIG_DOWN", 0, np.where(act[m0], 1, 2))
        ntl = (d["quantity"] * d["entry"]).to_numpy(float)
        grp_info[s] = {GROUPS[i]: dict(n=int((grp == i).sum()), notional=float(ntl[grp == i].sum())) for i in range(3)}
        grp_info[s]["n_dca"] = int((d["level"] == "DCA_LEVEL1").sum())
        arr0 = res[t]["arr"]
        rows[s] = {}
        order = np.argsort(m0, kind="mergesort")
        m0s, grps, ntls = m0[order], grp[order], ntl[order]
        for sc, bps in SCEN.items():
            slip = np.array(bps)[grp]
            cost = slip / 1e4 * ntl
            cum = np.cumsum(np.bincount(m0, weights=cost, minlength=N_MIN))[:N_MIN]
            arr = arr0 - cum
            mt = metrics(arr)
            mt["crash"] = crash_share(arr, act)
            mt["cost_total"] = float(cost.sum())
            rows[s][sc] = mt
            if sc in ("S2", "S3"):
                nd, ne = c2_count(m0s, np.array(bps)[grps])
                c2.setdefault(sc, {})[s] = dict(days=nd, events=ne, days_per_year=nd / YEARS_SPAN, events_per_year=ne / YEARS_SPAN)
        # bootstrap
        samp = [live[k] for k in GROUPS]
        idx_g = [np.where(grps == i)[0] for i in range(3)]
        dvals, evals = [], []
        for _ in range(BOOT_N):
            sl = np.empty(len(grps))
            for i in range(3):
                if len(idx_g[i]):
                    sl[idx_g[i]] = samp[i][rng.integers(0, len(samp[i]), len(idx_g[i]))]
            nd, ne = c2_count(m0s, sl)
            dvals.append(nd / YEARS_SPAN)
            evals.append(ne / YEARS_SPAN)
        boot_days += dvals
        boot_ev += evals
        boot_seed_med[s] = dict(days_med=float(np.median(dvals)), days_p90=q(dvals, 90), events_med=float(np.median(evals)))
        boot_cost[s] = float(sum(ntls[idx_g[i]].sum() * live[GROUPS[i]].mean() / 1e4 for i in range(3)))
        log.info("%s: S0 Calmar %.4f S2 %.4f S3 %.4f | C2 S2 %s S3 %s | boot ngay/nam med %.2f p90 %.2f",
                 s, rows[s]["S0"]["calmar"], rows[s]["S2"]["calmar"], rows[s]["S3"]["calmar"],
                 c2["S2"][s]["days"], c2["S3"][s]["days"], boot_seed_med[s]["days_med"], boot_seed_med[s]["days_p90"])

    def agg(sc, key):
        x = [rows[s][sc][key] for s in SEEDS]
        return dict(med=float(np.median(x)), min=float(np.min(x)), max=float(np.max(x)))
    summ = {}
    for sc in SCEN:
        summ[sc] = dict(calmar=agg(sc, "calmar"), cagr=agg(sc, "cagr"), maxdd=agg(sc, "maxdd"),
                        cost_total_med=float(np.median([rows[s][sc]["cost_total"] for s in SEEDS])),
                        calmar_ratio_vs_s0_med_seed=float(np.median([rows[s][sc]["calmar"] / rows[s]["S0"]["calmar"] for s in SEEDS])),
                        periods={p: dict(calmar_med=float(np.median([rows[s][sc]["periods"][p]["calmar"] if rows[s][sc]["periods"][p]["calmar"] is not None else np.nan for s in SEEDS])),
                                         cagr_med=float(np.median([rows[s][sc]["periods"][p]["cagr"] for s in SEEDS])))
                                 for p in PERIODS},
                        crash_share_med=float(np.median([rows[s][sc]["crash"]["share"] for s in SEEDS])),
                        n_cagr_pos=int(sum(1 for s in SEEDS if rows[s][sc]["cagr"] > 0)))
    g1 = summ["S2"]["calmar"]["med"] >= 0.75 * summ["S0"]["calmar"]["med"]
    g2 = summ["S3"]["n_cagr_pos"] >= 7
    verdict = "EDGE CON" if (g1 and g2) else "EDGE NGUY CO"
    c2s = {sc: dict(per_seed=c2[sc], days_per_year_med=float(np.median([c2[sc][s]["days_per_year"] for s in SEEDS])),
                    days_per_year_max=float(np.max([c2[sc][s]["days_per_year"] for s in SEEDS])),
                    events_per_year_med=float(np.median([c2[sc][s]["events_per_year"] for s in SEEDS]))) for sc in c2}
    boot = dict(n=BOOT_N, seed=BOOT_SEED, days_per_year_med=float(np.median(boot_days)), days_per_year_p90=q(boot_days, 90),
                events_per_year_med=float(np.median(boot_ev)), events_per_year_p90=q(boot_ev, 90), per_seed=boot_seed_med,
                expected_cost_per_seed=boot_cost, expected_cost_med=float(np.median(list(boot_cost.values()))))
    js = dict(prereg="PREREG_SLIP_SENS_1206 @ 03359303 (sha256 %s)" % PREREG_SHA[:8], cut_local=str(SW.CUT_LOCAL),
              mtm="gvz_mtm v2 (use_fix_midnight True) + score_wt nguon gia/DevState", years_span=YEARS_SPAN,
              wave_rule=rule, wave_src=WAVE_SRC, wave_check=wchk, wave_diff_vs_a1=wave_diff, live_fills=live_desc,
              scenarios_bps={k: dict(zip(GROUPS, v)) for k, v in SCEN.items()}, sanity=sanity, groups=grp_info,
              summary=summ, rows=rows, c2=c2s, c2_boot=boot,
              rule=dict(g1_s2_calmar_ge_075_s0=bool(g1), s2_calmar_med=summ["S2"]["calmar"]["med"],
                        threshold=0.75 * summ["S0"]["calmar"]["med"], g2_s3_cagr_pos_ge7=bool(g2),
                        s3_n_cagr_pos=summ["S3"]["n_cagr_pos"], verdict=verdict))
    json.dump(js, open(os.path.join(a.out, "SLIP_SENS.json"), "w"), indent=1, default=float)
    log.info("VERDICT %s (g1 %s: S2 med %.4f vs %.4f; g2 %s: S3 CAGR>0 %d/8)", verdict, g1, summ["S2"]["calmar"]["med"],
             0.75 * summ["S0"]["calmar"]["med"], g2, summ["S3"]["n_cagr_pos"])
    log.info("xong %.0fs", time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
