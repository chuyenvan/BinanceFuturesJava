#!/usr/bin/env python3
"""SW_SLEEVE_D0 — chan doan VA/VB + can tren nhanh SW song song (offline). Theo PREREG_SW_SLEEVE_D0_1205.md (e1b8d225,
sha256 c8bee568). CHI DEV: chan start < 2024-07-01 00:00 +07; chan mo qua C cat te = C, pnl = 0; gia >= C loc truoc MTM
(dung lai score_p1: gvz_mtm + nguon k2021/res1109 kl + FILL v3). KHONG chay sim moi.

MTM: equity theo PHUT (legacy) cho tung "tag" (tap chan) tren truc [DAY0, C); cac chi so ngay/nam lay tu mang phut nay,
dinh nghia GIONG score_p1.DevState (kiem bang assert tren nen + VA so voi DevState va P1_SCORE).

Nhanh D4 (can tren "nhanh doc lap"): chan SW = chan level SMALLWAVE cua VA + chan DCA_LEVEL1 con cua chung (cung sym, mo
trong luc chan SW dang mo). Size: leg0 SW notional = s * 0.0225 * E_nen(t-1') (E_nen = equity MTM phut cua NEN ngay truoc
phut vao; 0.0225 = F_BASE/ladder = size leg0 danh nghia khi U = 0, tierMultiplier = 1); chan con cung he so k voi leg0.
k = s * 0.0225 * E_nen / notional_leg0_VA; quantity/pnl/notional nhan k (PnL tuyen tinh theo quantity: cung entry/exit/
phi theo notional/funding theo notional). Danh muc ghep = nen + s * (nhanh_don_vi - CAP0) (MTM tuyen tinh theo quantity).
Nhanh khong chiem slot K24, khong doi U nen, khong nap q_t, khong anh huong C cua nen (bo qua xung dot symbol/margin).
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

sys.path.insert(0, "/home/ubuntu/claude_master/vz_e1_wt/research/swave_p1")
import score_p1 as SP  # noqa: E402  (patch MT/R: nguon gia + FILL + cat C, DevState)

R = SP.R
log = logging.getLogger("sw_d0")
SEEDS = SP.SEEDS
CAP0 = float(R.CAP0)
N_MIN = int(SP.MIN_C)
F_LEG0 = 0.0225
S_LIST = (0.25, 0.5)
PERIODS = ("2021", "2022", "2023", "2024")
PNAME = {"2021": "2021H2", "2022": "2022", "2023": "2023", "2024": "2024H1"}
OUT_DIR = "/home/ubuntu/claude_master/vz_e1_wt/docs/result/sw_sleeve_d0"
P1_JSON = "/home/ubuntu/claude_master/w3/swave_p1/score/SCORE_P1.json"
DAY0 = pd.Timestamp(R.DAY0)
YEARS_SPAN = (SP.C_UTC - SP.SIM0_UTC) / pd.Timedelta(days=365.25)
RX_WS = re.compile(r"SWAVE_WAVE_START id=(\d+) t=(\d{8} \d\d:\d\d) d15=(-?[\d.eE-]+) thr=(-?[\d.eE-]+)")
RX_AD = re.compile(r"SWAVE_ADMIT t=(\d{8} \d\d:\d\d) wave=(\d+) .*?opened=(\d+)")
RX_WE = re.compile(r"SWAVE_WAVE_END end=(\d{8} \d\d:\d\d)")

# ------------------------------------------------------------------ MTM theo phut
DAY_END = np.concatenate([np.arange(1439, N_MIN, 1440), [N_MIN - 1]])
DAY_END = np.unique(DAY_END)
DAY_DATES = [(DAY0 + pd.Timedelta(minutes=int(i))).normalize() for i in DAY_END]


class ArrState(SP.DevState):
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


_res_prev = SP._res_dev


def _res_arr(st):
    out = _res_prev(st)
    out["arr"] = _ffill(st.arr)
    return out


R.MTMState = ArrState
R._mtm_result = _res_arr


def metrics(arr):
    daily = arr[DAY_END]
    pk = np.maximum.accumulate(np.concatenate(([CAP0], daily)))[1:]
    dd = (daily / pk - 1.0) * 100.0
    mdd = float(min(0.0, dd.min()))
    cagr = ((arr[-1] / CAP0) ** (1.0 / YEARS_SPAN) - 1.0) * 100.0
    yp, prev = {}, CAP0
    for y in SP.YEARS:
        e = float(arr[-1]) if y == 2024 else float(arr[SP.MIN_YB[y] - 1])
        yp[str(y)] = e - prev
        prev = e
    return dict(eq_end=float(arr[-1]), cagr=cagr, maxdd=mdd, calmar=(cagr / abs(mdd) if mdd < 0 else float("inf")),
                year_pnl=yp)


def comp_year(arr):
    """PnL nam cua mot thanh phan (mang equity CAP0 + PnL thanh phan)."""
    out, prev = {}, CAP0
    for y in SP.YEARS:
        e = float(arr[-1]) if y == 2024 else float(arr[SP.MIN_YB[y] - 1])
        out[str(y)] = e - prev
        prev = e
    return out


# ------------------------------------------------------------------ chan
def legs_dev(tag):
    d = R.load_legs(tag)
    d = d[d["ts"] < SP.CUT_LOCAL].copy()
    over = d["te"] >= SP.CUT_LOCAL
    d.loc[over, "te"] = SP.CUT_LOCAL
    d.loc[over, "pnl"] = 0.0
    d["level"] = d["level"].astype(str).str.strip()
    d["start_s"] = d["start"].astype(str).str.strip()
    d["open_at_c"] = over.to_numpy()
    d = d.reset_index(drop=True)
    return d


def add_keys(d):
    k = d["sym"] + "|" + d["start_s"] + "|" + d["level"]
    d["key"] = k + "|" + d.groupby(k).cumcount().astype(str)
    return d


def sw_parent(d):
    """index chan SMALLWAVE cha cho moi chan (chinh no neu SMALLWAVE; DCA con => cha; con lai -1)."""
    par = np.full(len(d), -1, np.int64)
    sw = (d["level"] == "SMALLWAVE").to_numpy()
    par[sw] = np.where(sw)[0]
    nchild_te_eq = 0
    for sym, g in d.groupby("sym"):
        nd = g[g["level"] != "DCA_LEVEL1"]
        for i, row in g[g["level"] == "DCA_LEVEL1"].iterrows():
            c = nd[(nd["ts"] <= row["ts"]) & (nd["te"] >= row["ts"])]
            if len(c) == 0:
                continue
            j = c.index[int(np.argmax(c["ts"].to_numpy()))]
            if d.at[j, "level"] == "SMALLWAVE":
                par[i] = j
                nchild_te_eq += int(d.at[j, "te"] == row["te"])
    return par, nchild_te_eq


def period_of(ts):
    y = ts.dt.year.astype(str)
    return y


def roi(d):
    return (d["pnl"] / d["margin"] * 100.0).to_numpy(float)


def wave_info(tag):
    p = os.path.join(R.tagdir(tag), "logs", "sim.out")
    ws, ad, cur, wend = {}, {}, None, {}
    with open(p, errors="ignore") as fh:
        for ln in fh:
            if "SWAVE_" not in ln:
                continue
            m = RX_WS.search(ln)
            if m:
                if m.group(2)[:8] >= "20240701":
                    continue
                ws[int(m.group(1))] = dict(t=m.group(2), d15=float(m.group(3)), thr=float(m.group(4)))
                cur = int(m.group(1))
                continue
            m = RX_AD.search(ln)
            if m:
                if m.group(1)[:8] >= "20240701":
                    continue
                ad[m.group(1)] = int(m.group(2))
                continue
            m = RX_WE.search(ln)
            if m and cur is not None and m.group(1)[:8] < "20240701":
                wend[cur] = m.group(1)
    for w, e in wend.items():
        if w in ws:
            ws[w]["end"] = e
    return ws, ad


def episodes(arr, k=5):
    daily = arr[DAY_END]
    eps, peak, pi, in_dd, tr, ti = [], CAP0, -1, False, None, None
    for i, v in enumerate(daily):
        if v >= peak:
            if in_dd:
                eps.append((pi, ti, i, (tr / peak - 1) * 100.0, peak))
                in_dd = False
            peak, pi = v, i
        else:
            if not in_dd:
                in_dd, tr, ti = True, v, i
            elif v < tr:
                tr, ti = v, i
    if in_dd:
        eps.append((pi, ti, None, (tr / peak - 1) * 100.0, peak))
    eps.sort(key=lambda e: e[3])
    return eps[:k]


def at_day(arr, i):
    return CAP0 if i < 0 else float(arr[DAY_END[i]])


def dname(i):
    return "start" if i is None or i < 0 else DAY_DATES[i].strftime("%Y-%m-%d")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="*", default=list(SEEDS))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--base", default="tsx-x14")
    ap.add_argument("--va", default="swp1-va")
    ap.add_argument("--vb", default="swp1b-vb")
    ap.add_argument("--out", default=OUT_DIR)
    a = ap.parse_args()
    t0 = time.time()
    p1 = json.load(open(P1_JSON))
    P = {}
    pass1 = {}
    for s in a.seeds:
        tb, tv, tw = "%s-%s" % (a.base, s), "%s-%s" % (a.va, s), "%s-%s" % (a.vb, s)
        b = add_keys(legs_dev(tb))
        v = add_keys(legs_dev(tv))
        w = add_keys(legs_dev(tw))
        par, n_te_eq = sw_parent(v)
        v["sw_par"] = par
        swm = par >= 0
        lost_vb = ~b["key"].isin(set(w["key"]))
        P[s] = dict(tb=tb, tv=tv, tw=tw, b=b, v=v, w=w, swm=swm, lost_vb=lost_vb.to_numpy(), n_child_te_eq=n_te_eq)
        log.info("%s: nen %d chan | VA %d (SMALLWAVE %d, con DCA %d, te con==te cha %d) | VB %d, nen bi cat %d",
                 s, len(b), len(v), int((v["level"] == "SMALLWAVE").sum()), int(swm.sum() - (v["level"] == "SMALLWAVE").sum()),
                 n_te_eq, len(w), int(lost_vb.sum()))
        pass1["base-" + s] = b
        pass1["va-" + s] = v
        pass1["swf-" + s] = v[swm].copy()
        pass1["vbl-" + s] = b[lost_vb.to_numpy()].copy()
    log.info("PASS 1 MTM: %d tag", len(pass1))
    r1 = R.run_mtm(pass1, workers=a.workers, chunk=30)
    for t in r1:
        assert r1[t]["legacy"]["missing"] == 0, "MTM thieu gia %s: %d" % (t, r1[t]["legacy"]["missing"])
    log.info("PASS 1 xong %.0fs", time.time() - t0)

    # ---- kiem: metrics(mang phut) == DevState == P1_SCORE (nen + VA)
    chk = {}
    for s in a.seeds:
        for kind, tag in (("base", P[s]["tb"]), ("va", P[s]["tv"])):
            m = metrics(r1["%s-%s" % (kind, s)]["arr"])
            dv = r1["%s-%s" % (kind, s)]["dev"]
            e1 = max(abs(m["calmar"] - dv["calmar"]), abs(m["maxdd"] - dv["maxdd"]), abs(m["eq_end"] - dv["eq_end"]),
                     max(abs(m["year_pnl"][y] - dv["year_pnl"][y]) for y in PERIODS))
            if kind == "base":
                ref = p1["result"]["VA"]["rows"][s]
                pb = ref["base_pnl"]
                e2 = max(abs(m["year_pnl"][y] - pb[y]) for y in PERIODS)
            else:
                ref = p1["result"]["VA"]["rows"][s]
                bm = metrics(r1["base-" + s]["arr"])
                e2 = max(abs((m["calmar"] - bm["calmar"]) - ref["d_calmar"]), abs((m["maxdd"] - bm["maxdd"]) - ref["d_dd"]),
                         max(abs((m["year_pnl"][y] - bm["year_pnl"][y]) - ref["d_pnl"][y]) for y in PERIODS))
            chk["%s-%s" % (kind, s)] = dict(vs_devstate=e1, vs_p1=e2)
            assert e1 < 1e-6, "metrics != DevState %s %s %g" % (kind, s, e1)
            assert e2 < 1e-3, "khong tai lap P1 %s %s %g" % (kind, s, e2)
    log.info("KIEM tai lap: nen + VA khop DevState va P1_SCORE (max |d| %.2e)",
             max(max(c.values()) for c in chk.values()))

    # ---- PASS 2: nhanh don vi (s = 1)
    pass2 = {}
    kinfo = {}
    for s in a.seeds:
        v = P[s]["v"]
        swm = P[s]["swm"]
        barr = r1["base-" + s]["arr"]
        sub = R.load_legs_minute(v[swm])
        k = pd.Series(np.nan, index=sub.index)
        par = v.loc[swm, "sw_par"]
        is_l0 = sub.index.to_numpy() == par.to_numpy()
        m0 = np.clip(sub.loc[is_l0, "m0"].to_numpy() - 1, 0, N_MIN - 1)
        e_nen = barr[m0]
        k.loc[is_l0] = F_LEG0 * e_nen / sub.loc[is_l0, "notional"].to_numpy()
        k = k.to_numpy()
        kmap = dict(zip(sub.index[is_l0], k[is_l0]))
        k = np.array([kmap[p] for p in par.to_numpy()])
        br = v[swm].copy()
        br["quantity"] = br["quantity"] * k
        br["pnl"] = br["pnl"] * k
        br["margin"] = br["margin"] * k
        br["notional"] = br["quantity"] * br["entry"]
        pass2["br1-" + s] = br
        kinfo[s] = dict(k_med=float(np.median(k)), k_mean=float(np.mean(k)), leg0_nominal_med=float(np.median(F_LEG0 * e_nen)),
                        va_leg0_notional_med=float(np.median(sub.loc[is_l0, "notional"])), n_legs=int(len(br)))
    log.info("PASS 2 MTM: %d tag", len(pass2))
    r2 = R.run_mtm(pass2, workers=a.workers, chunk=30)
    for t in r2:
        assert r2[t]["legacy"]["missing"] == 0, "MTM thieu gia %s" % t
    log.info("PASS 2 xong %.0fs", time.time() - t0)

    res = dict(prereg="PREREG_SW_SLEEVE_D0_1205.md @ e1b8d225 sha256 c8bee568", cut_local=str(SP.CUT_LOCAL),
               f_leg0=F_LEG0, s_list=list(S_LIST), seeds=a.seeds, check=chk, kinfo=kinfo)

    # ================= D1
    allsw = []
    wave_rows = []
    for s in a.seeds:
        v = P[s]["v"]
        ws, ad = wave_info(P[s]["tv"])
        sw = v[v["level"] == "SMALLWAVE"].copy()
        sw["seed"] = s
        sw["wave"] = sw["start_s"].map(ad)
        sw["d15"] = sw["wave"].map(lambda w: ws.get(int(w), {}).get("d15") if pd.notna(w) else np.nan)
        sw["roi"] = roi(sw)
        sw["hold_h"] = (sw["te"] - sw["ts"]) / pd.Timedelta(hours=1)
        allsw.append(sw)
        for t, w in ad.items():
            if w in ws:
                wave_rows.append(dict(seed=s, wave=w, d15=ws[w]["d15"]))
    A = pd.concat(allsw, ignore_index=True)
    WV = pd.DataFrame(wave_rows)
    qe = np.quantile(WV["d15"], [0.2, 0.4, 0.6, 0.8])
    # Q1 nong nhat ... Q5 sau nhat (d15 am nhat)
    A["tier"] = A["d15"].map(lambda x: np.nan if pd.isna(x) else "Q%d" % (5 - int(np.searchsorted(qe, x, "right"))))
    A["period"] = A["ts"].dt.year.astype(str)

    def exitr(r):
        if r["open_at_c"]:
            return "OPEN_AT_C"
        if r["status"].strip() == "STOP_MARKET_DONE":
            return "TP_TRAIL"
        return "TIME_STOP_168h" if r["time_order"] >= 168 else "STOP_LOSS"
    A["exit"] = A.apply(exitr, axis=1)

    def summ(g):
        x = g["roi"].to_numpy(float)
        return dict(n=int(len(g)), roi_mean=float(x.mean()) if len(x) else None, roi_med=float(np.median(x)) if len(x) else None,
                    win=float((x > 0).mean()) if len(x) else None, pnl_sum=float(g["pnl"].sum()),
                    hold_h_med=float(g["hold_h"].median()) if len(g) else None)
    d1 = dict(all=summ(A), n_unmapped_wave=int(A["wave"].isna().sum()),
              per_seed={s: summ(A[A["seed"] == s]) for s in a.seeds},
              by_period={PNAME[p]: summ(A[A["period"] == p]) for p in PERIODS},
              by_tier={q: summ(A[A["tier"] == q]) for q in ("Q1", "Q2", "Q3", "Q4", "Q5")},
              tier_edges_d15=[float(x) for x in qe], n_waves_admitted=int(len(WV)),
              by_exit={e: summ(A[A["exit"] == e]) for e in sorted(A["exit"].unique())},
              hold_h=dict(mean=float(A["hold_h"].mean()), med=float(A["hold_h"].median()),
                          p90=float(A["hold_h"].quantile(0.9))),
              by_period_tier={PNAME[p]: {q: summ(A[(A["period"] == p) & (A["tier"] == q)]) for q in ("Q1", "Q3", "Q5")}
                              for p in PERIODS})
    res["D1"] = d1

    # ================= D2 phan ra (thuc hien) + chenh unrealized tai C
    d2 = {}
    for s in a.seeds:
        b, v, swm = P[s]["b"], P[s]["v"], P[s]["swm"]
        vn = v[~swm]
        mb = b.set_index("key")
        mv = vn.set_index("key")
        com = mb.index.intersection(mv.index)
        lost = mb.index.difference(mv.index)
        new = mv.index.difference(mb.index)
        pb, pv = mb.loc[com, "pnl"].to_numpy(float), mv.loc[com, "pnl"].to_numpy(float)
        qr = mv.loc[com, "quantity"].to_numpy(float) / mb.loc[com, "quantity"].to_numpy(float)
        i_sw = float(v.loc[swm, "pnl"].sum())
        ii = -float(mb.loc[lost, "pnl"].sum())
        iii = float((pb * (qr - 1.0)).sum())
        iv_new = float(mv.loc[new, "pnl"].sum())
        iv_res = float((pv - pb * qr).sum())
        mbm, mvm = metrics(r1["base-" + s]["arr"]), metrics(r1["va-" + s]["arr"])
        d_mtm = mvm["eq_end"] - mbm["eq_end"]
        unr_b = mbm["eq_end"] - CAP0 - float(b["pnl"].sum())
        unr_v = mvm["eq_end"] - CAP0 - float(v["pnl"].sum())
        vv = unr_v - unr_b
        tot = i_sw + ii + iii + iv_new + iv_res + vv
        te_chg = int((mv.loc[com, "te"].to_numpy() != mb.loc[com, "te"].to_numpy()).sum())
        # theo nam dong lenh (+07)
        yr = {}
        for p in PERIODS:
            yy = int(p)
            ci = com[(mb.loc[com, "te"].dt.year == yy).to_numpy()]
            qri = mv.loc[ci, "quantity"].to_numpy(float) / mb.loc[ci, "quantity"].to_numpy(float)
            pbi, pvi = mb.loc[ci, "pnl"].to_numpy(float), mv.loc[ci, "pnl"].to_numpy(float)
            yr[PNAME[p]] = dict(i_sw=float(v.loc[swm & (v["te"].dt.year == yy).to_numpy(), "pnl"].sum()),
                                ii_lost=-float(mb.loc[lost[(mb.loc[lost, "te"].dt.year == yy).to_numpy()], "pnl"].sum()),
                                iii_size=float((pbi * (qri - 1)).sum()),
                                iv=float(mv.loc[new[(mv.loc[new, "te"].dt.year == yy).to_numpy()], "pnl"].sum()) + float((pvi - pbi * qri).sum()),
                                d_real=float(v.loc[(v["te"].dt.year == yy).to_numpy(), "pnl"].sum()) - float(b.loc[(b["te"].dt.year == yy).to_numpy(), "pnl"].sum()))
        d2[s] = dict(d_mtm=d_mtm, i_sw=i_sw, ii_lost=ii, iii_size=iii, iv_new=iv_new, iv_resid=iv_res, iv=iv_new + iv_res,
                     v_unreal_c=vv, sum=tot, err_abs=tot - d_mtm, err_pct=(abs(tot - d_mtm) / abs(d_mtm) * 100 if d_mtm else 0.0),
                     n_matched=int(len(com)), n_lost=int(len(lost)), n_new=int(len(new)), n_sw_legs=int(swm.sum()),
                     matched_te_changed=te_chg, qratio_med=float(np.median(qr)), qratio_mean=float(np.mean(qr)),
                     by_year=yr)
    keys = ("d_mtm", "i_sw", "ii_lost", "iii_size", "iv_new", "iv_resid", "iv", "v_unreal_c")
    res["D2"] = dict(per_seed=d2, median={k: float(np.median([d2[s][k] for s in a.seeds])) for k in keys},
                     max_err_pct=float(max(d2[s]["err_pct"] for s in a.seeds)))

    # ================= D3 + D-VB (5 dot DD sau nhat cua nen, equity ngay)
    d3, dvb = {}, {}
    for s in a.seeds:
        barr = r1["base-" + s]["arr"]
        swf = r1["swf-" + s]["arr"]
        vbl = r1["vbl-" + s]["arr"]
        br1 = r2["br1-" + s]["arr"]
        swl = P[s]["v"][P[s]["swm"]]
        cut = P[s]["b"][P[s]["lost_vb"]]
        rows, rows_b = [], []
        for (pi, ti, ri, depth, peak) in episodes(barr):
            pd_, td_ = (DAY_DATES[pi] + pd.Timedelta(days=1) if pi >= 0 else DAY0), DAY_DATES[ti] + pd.Timedelta(days=1)
            # chan mo trong [peak, trough] (truc UTC ngay; ts/te printDone +07 -> UTC)
            tsu, teu = swl["ts"] - pd.Timedelta(hours=7), swl["te"] - pd.Timedelta(hours=7)
            nopen = int(((tsu < td_) & (teu > pd_)).sum())
            dsw = at_day(swf, ti) - at_day(swf, pi)
            dbr = at_day(br1, ti) - at_day(br1, pi)
            dbase = at_day(barr, ti) - at_day(barr, pi)
            rows.append(dict(peak=dname(pi), trough=dname(ti), recover=dname(ri) if ri is not None else None,
                             depth_pct=depth, base_drop_usd=dbase, sw_legs_open=nopen,
                             va_sw_full_usd=dsw, va_sw_full_pp=dsw / peak * 100,
                             **{"d4_s%s_pp" % sv: sv * dbr / peak * 100 for sv in S_LIST},
                             **{"d4_s%s_usd" % sv: sv * dbr for sv in S_LIST}))
            tsc, tec = cut["ts"] - pd.Timedelta(hours=7), cut["te"] - pd.Timedelta(hours=7)
            dcut = at_day(vbl, ti) - at_day(vbl, pi)
            rows_b.append(dict(peak=dname(pi), trough=dname(ti), depth_pct=depth, base_drop_usd=dbase,
                               cut_legs_open=int(((tsc < td_) & (tec > pd_)).sum()), cut_usd=dcut,
                               cut_pp=dcut / peak * 100, cut_share_of_drop=(dcut / dbase if dbase else None)))
        d3[s] = rows
        c = cut.copy()
        c["roi"] = roi(c)
        kept = P[s]["b"][~P[s]["lost_vb"]].copy()
        kept["roi"] = roi(kept)
        byp = {}
        for p in PERIODS:
            cc, kk = c[c["ts"].dt.year == int(p)], kept[kept["ts"].dt.year == int(p)]
            byp[PNAME[p]] = dict(n_cut=int(len(cc)), roi_cut_mean=float(cc["roi"].mean()) if len(cc) else None,
                                 roi_cut_med=float(cc["roi"].median()) if len(cc) else None, pnl_cut=float(cc["pnl"].sum()),
                                 n_kept=int(len(kk)), roi_kept_mean=float(kk["roi"].mean()) if len(kk) else None)
        dvb[s] = dict(n_cut=int(len(c)), n_vb_new=int((~P[s]["w"]["key"].isin(set(P[s]["b"]["key"]))).sum()),
                      roi_cut_mean=float(c["roi"].mean()), roi_kept_mean=float(kept["roi"].mean()),
                      pnl_cut=float(c["pnl"].sum()), by_period=byp, cut_year_mtm=comp_year(vbl), episodes=rows_b)
    res["D3"] = d3
    res["DVB"] = dvb

    # ================= D4
    d4 = {}
    for sv in S_LIST:
        rows = {}
        for s in a.seeds:
            barr = r1["base-" + s]["arr"]
            br1 = r2["br1-" + s]["arr"]
            comb = barr + sv * (br1 - CAP0)
            mb, mc = metrics(barr), metrics(comb)
            bry = {y: sv * x for y, x in comp_year(br1).items()}
            rows[s] = dict(calmar_base=mb["calmar"], calmar_comb=mc["calmar"], d_calmar=mc["calmar"] - mb["calmar"],
                           cagr_base=mb["cagr"], cagr_comb=mc["cagr"], dd_base=mb["maxdd"], dd_comb=mc["maxdd"],
                           d_dd=mc["maxdd"] - mb["maxdd"], branch_pnl={PNAME[y]: bry[y] for y in PERIODS},
                           branch_total=float(sum(bry.values())))
        dc = np.array([rows[s]["d_calmar"] for s in a.seeds])
        ddd = np.array([rows[s]["d_dd"] for s in a.seeds])
        bp = {PNAME[y]: np.array([rows[s]["branch_pnl"][PNAME[y]] for s in a.seeds]) for y in PERIODS}
        med_bp = {k: float(np.median(x)) for k, x in bp.items()}
        ga = bool((dc > 0).sum() >= 7 and np.median(dc) > 0)
        gb = bool(np.median(ddd) >= -2.0)
        gc = bool(med_bp["2022"] >= 0)
        gd = bool(sum(1 for x in med_bp.values() if x > 0) >= 3)
        gd_seed = {s: int(sum(1 for y in PERIODS if rows[s]["branch_pnl"][PNAME[y]] > 0)) for s in a.seeds}
        d4[str(sv)] = dict(rows=rows, n_pos=int((dc > 0).sum()), dcalmar_med=float(np.median(dc)), dcalmar_mean=float(dc.mean()),
                           d_dd_med=float(np.median(ddd)), branch_med=med_bp, a=ga, b=gb, c=gc, d=gd,
                           d_per_seed_periods_pos=gd_seed, d_alt_all_seeds_ge3=bool(all(x >= 3 for x in gd_seed.values())),
                           GO=bool(ga and gb and gc and gd))
    res["D4"] = d4
    res["VERDICT"] = "GO-P2" if any(d4[k]["GO"] for k in d4) else "DONG"
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "D0.json"), "w"), indent=1, default=float)
    log.info("VERDICT %s | D4 %s", res["VERDICT"],
             {k: dict(GO=d4[k]["GO"], a=d4[k]["a"], b=d4[k]["b"], c=d4[k]["c"], d=d4[k]["d"], n_pos=d4[k]["n_pos"],
                      dcal_med=round(d4[k]["dcalmar_med"], 3), ddd_med=round(d4[k]["d_dd_med"], 2),
                      br=dict((p, round(x)) for p, x in d4[k]["branch_med"].items())) for k in d4})
    log.info("D2 median %s | max err %.4f %%", {k: round(x) for k, x in res["D2"]["median"].items()}, res["D2"]["max_err_pct"])
    log.info("D1 all %s", d1["all"])
    log.info("xong %.0fs", time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
