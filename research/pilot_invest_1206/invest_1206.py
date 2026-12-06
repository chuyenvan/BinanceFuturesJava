#!/usr/bin/env python3
"""INVEST_1206 — dieu tra CHI-DOC pilot 5.000 (micro-live) truoc quyet dinh mo KILLSW latch.

Nguon (chi doc, da keo ve Oracle): pull242/2026-12-05/logs/full.log (log CONG DON 16/11 -> 06/12 08:23, bot 242),
pull242/<D>/dumps/feat_dump_*.csv.gz (feature live tung phut), v12/pilot_m/D_*.json (PILOT-M da duyet),
~/kaggle_sim/out/tsx-x14-<seed>/storage/printDone.csv (sim nen K24+skipFull+X14, CHI dung dong start < 2024-07-01).
Khong ket noi 242, khong sua code, khong chay sim. Khong in so tien (eq/pnl) — chi ti le.

Usage: invest_1206.py --out <json>
"""
import argparse
import glob
import gzip
import json
import logging
import math
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
log = logging.getLogger("inv1206")

PULL = "/home/ubuntu/claude_master/pull242"
LOGF = glob.glob(PULL + "/2026-12-05/logs/full.log*.gz")[0]
PILOT_M = "/home/ubuntu/claude_master/v12/pilot_m"
SIMOUT = "/home/ubuntu/kaggle_sim/out"
SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
DEV_CUT = "20240701 00:00"          # printDone 'start' +07, dinh dang YYYYMMDD HH:MM
PILOT_ON = datetime(2026, 11, 26, 12, 21)
C2_WARN, C2_SLIP = 0.017, 0.025
GRID = (-0.50, -0.75, -0.90)
PROBE_HDR = ("v,ev,sym,side,lvl,leg,reason,qty,notional,sim_px,bar_open,bar_ret,bucket,t_bar_close,t_dec,t_snap,"
             "lat_dec_ms,lat_snap_ms,ex_lag_ms,bid,ask,mid,spread_bps,l1_bid_ntl,l1_ask_ntl,n_lvl,side_ntl,walk_vwap,"
             "fill_frac,walk_lvls,slip_bps,drift_bps,impact_bps,slip_x025,slip_x4,trig_px,status,src").split(",")

HDR = re.compile(r'^(\d\d)/(\d\d)/(\d{4}) (\d\d):(\d\d):(\d\d)\.(\d{3}) +([A-Z]+) +\[([^\]]*)\] (\S+): ?(.*)$')
RX = {
    "SUBMIT": re.compile(r'^\[C3-LIVE\] SUBMIT (\S+) (\S+) SUBMITTED cid=(c3-\S+-(\d+)-(\d+)) qty=(\S+) budget=(\S+) '
                         r'legIdx=(\d+) notional=(\S+) U_before=(\S+)'),
    "FILLS": re.compile(r'^\[C3-LIVE-FILL\] xac nhan qua stream (\S+) (c3-\S+) qty=(\S+) avg=(\S+) ref=(\S+)'),
    "FILLX": re.compile(r'^\[C3-LIVE-EXEC\] FILL (\S+) (c3-\S+) qty=(\S+) avg=(\S+) ref=(\S+)'),
    "PROBE": re.compile(r'^\[EXEC-PROBE\] (1,(?:ENTRY|DCA),.*)$'),
    "C2W": re.compile(r'^\[KILLSW\] C2_WARN symbol=(\S+) side=BUY adverse=(\S+)'),
    "GATE": re.compile(r'^\[GATE\] scale=\S+ topk=(\d+) base=\S+ thr=\[(\S+)\.\.(\S+)\] n_cand=(\d+) n_rej=(\d+) '
                       r'n_pass=(\d+) n_skipfull=(\d+) u=(\S+)'),
    "GRATIO": re.compile(r'^\[GATE-RATIO\] q_t=(\S+)'),
    "LEVEL": re.compile(r'^Level: (\d{8} \d\d:\d\d) (\S+) -> \[(.*)\]'),
    "BDSEL": re.compile(r'^\[BIG_DOWN-SEL\] (\d{8} \d\d:\d\d) level=(\S+) n=(\d+)'),
    "KSH": re.compile(r'^\[KILLSW\] HOURLY hour=(\S+) .*? open=(\d+) U=(\S+) eq=(\S+)'),
    "LATCH": re.compile(r'^\[KILLSW\] LATCH action=(\S+)'),
    "OIG": re.compile(r'^\[OI-GUARD-2\] oi_feat pipeline STALE age=(\d+)m'),
    "S1SKIP": re.compile(r'^\[S1\] skip tick'),
    "OIREF": re.compile(r'^\[OI-LIVE\] inplace refresh .*? tai freshTs=(\d+) \(stale=(\w+)\)'),
    "AIPASS": re.compile(r'^\S+ AI PASS \[(\S+)\] Reason: (.*) symbolPred: (\S+)'),
    "NOTRADE": re.compile(r'^Not trade because over capital or budget not enough: (\S+) (\S+) (\d{8} \d\d:\d\d) (\S+)'),
    "DCAGRID": re.compile(r'^\[LIVE-DCA-GRID\] site=(\S+) (.*)$'),
    "SHOPEN": re.compile(r'^\[SHADOW\] open (\S+) entry=(\S+) '),
    "SHADD": re.compile(r'^\[SHADOW\] add-leg (\S+) leg=(\d+) entry=(\S+) '),
    "SHCLOSE": re.compile(r'^\[SHADOW\] closed (\S+) reason='),
    "BOOKCLOSE": re.compile(r'^\[C3-LIVE-BOOK\] dong cum (\S+) ly do=(\S+)'),
    "KSBLOCK": re.compile(r'^\[C3-LIVE\] skip (\S+) (\S+) KS_BLOCKED'),
    "CHKLVL": re.compile(r'^Check level market: (\d{8} \d\d:\d\d) DownAvg: (\S+)% UpAvg:(\S+)% DownAvg15M:(\S+)%\s+'
                         r'btcRate: (\S+)% btcRate15M: (\S+)% (\S+)'),
}


def parse_log():
    ev = defaultdict(list)
    n = 0
    with gzip.open(LOGF, "rt", errors="replace") as fh:
        for ln in fh:
            n += 1
            m = HDR.match(ln.rstrip("\n"))
            if not m:
                continue
            msg = m.group(11)
            if not msg:
                continue
            c0 = msg[0]
            if c0 not in "[LNC\u2705" and "AI PASS" not in msg[:12]:
                continue
            t = datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)), int(m.group(4)), int(m.group(5)),
                         int(m.group(6)), int(m.group(7)) * 1000)
            lg = m.group(10)
            for k, rx in RX.items():
                mm = rx.match(msg)
                if mm:
                    if k == "C2W" and not lg.endswith("OpsHooks"):
                        break
                    ev[k].append((t, mm.groups()))
                    break
    log.info("log %s: %d dong; ho: %s", os.path.basename(LOGF), n, {k: len(v) for k, v in ev.items()})
    return ev


def dwin(d):
    s = datetime.strptime(d, "%Y-%m-%d") + timedelta(hours=7)
    return s, s + timedelta(days=1)


def pct_rank(arr, x):
    a = np.asarray(arr, dtype=float)
    a = a[np.isfinite(a)]
    if len(a) == 0:
        return None
    return float((a < x).mean() * 100.0), float((a <= x).mean() * 100.0)


def q(a, p):
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    return float(np.percentile(a, p)) if len(a) else None


# ------------------------------------------------------------------ live tables
def submits_df(ev):
    rows = []
    for t, g in ev["SUBMIT"]:
        rows.append(dict(t=t, sym=g[0], level=g[1], cid=g[2], barmin=int(g[3]), leg=int(g[7]), qty=float(g[5]),
                         budget=float(g[6]), notional=float(g[8]), U=float(g[9])))
    return pd.DataFrame(rows)


def fills_df(ev):
    f = {}
    for t, g in ev["FILLX"]:
        f[g[1]] = dict(t_fill=t, sym=g[0], cid=g[1], avg=float(g[3]), ref=float(g[4]), src="exec")
    for t, g in ev["FILLS"]:
        f[g[1]] = dict(t_fill=t, sym=g[0], cid=g[1], avg=float(g[3]), ref=float(g[4]), src="stream")
    d = pd.DataFrame(list(f.values()))
    d["slip_bps"] = (d["avg"] / d["ref"] - 1.0) * 1e4
    return d


def probe_df(ev):
    rows = []
    for t, g in ev["PROBE"]:
        parts = g[0].split(",")
        if len(parts) < len(PROBE_HDR):
            parts += [""] * (len(PROBE_HDR) - len(parts))
        r = dict(zip(PROBE_HDR, parts[:len(PROBE_HDR)]))
        r["t_probe"] = t
        rows.append(r)
    d = pd.DataFrame(rows)
    for c in ("qty", "notional", "sim_px", "bar_ret", "lat_dec_ms", "spread_bps", "l1_ask_ntl", "side_ntl",
              "slip_bps", "drift_bps", "impact_bps", "slip_x025", "slip_x4", "t_bar_close", "t_dec", "leg"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


# ------------------------------------------------------------------ (a) burst
def section_a(ev, sub):
    out = {}
    s, e = dwin("2026-12-04")
    d = sub[(sub.t >= s) & (sub.t < e)].sort_values("t").reset_index(drop=True)
    out["n_submit_D1204"] = int(len(d))
    out["by_level"] = d.level.value_counts().to_dict()
    out["n_symbol"] = int(d.sym.nunique())
    out["first"], out["last"] = str(d.t.min()), str(d.t.max())
    out["n_before_0548"] = int((d.t < datetime(2026, 12, 5, 5, 48)).sum())
    out["n_0548_0608"] = int(((d.t >= datetime(2026, 12, 5, 5, 48)) & (d.t <= datetime(2026, 12, 5, 6, 8, 59))).sum())
    out["n_D1204_before_0500"] = int((d.t < datetime(2026, 12, 5, 5, 0)).sum())
    # dong theo phut quyet dinh
    d["min"] = d.t.dt.floor("min")
    out["per_minute"] = {str(k): v for k, v in d.groupby("min")[["level"]].apply(
        lambda x: dict(n=int(len(x)), lv=Counter(x.level))).to_dict().items()}
    out["per_minute"] = {k: dict(n=v["n"], lv=dict(v["lv"])) for k, v in out["per_minute"].items()}
    tt = d.t.values.astype("datetime64[s]").astype(np.int64)
    best = (0, None)
    for i in range(len(tt)):
        j = np.searchsorted(tt, tt[i] + 20 * 60, side="left")
        if j - i > best[0]:
            best = (int(j - i), str(d.t[i]))
    out["max_20min"] = dict(n=best[0], start=best[1])
    out["U_before_max"] = float(d.U.max())
    out["U_before_first_last"] = (float(d.U.iloc[0]), float(d.U.iloc[-1]))
    # K24: so leg PREDICT moi phut selector
    pr = d[d.level == "PREDICT_SYMBOL_TRADE"]
    out["predict_per_selector_min_max"] = int(pr.groupby("barmin").size().max()) if len(pr) else 0
    # gate/market lines trong cua so 05:20-06:12
    w0, w1 = datetime(2026, 12, 5, 5, 20), datetime(2026, 12, 5, 6, 12)
    out["gate_lines"] = [dict(t=str(t), topk=int(g[0]), thr_lo=float(g[1]), thr_hi=float(g[2]), n_cand=int(g[3]),
                              n_rej=int(g[4]), n_pass=int(g[5]), n_skipfull=int(g[6]), u=float(g[7]))
                         for t, g in ev["GATE"] if w0 <= t <= w1]
    out["gate_ratio_qt"] = [dict(t=str(t), q_t=float(g[0])) for t, g in ev["GRATIO"] if w0 - timedelta(hours=1) <= t <= w1]
    out["level_lines"] = [dict(t=str(t), bar=g[0], level=g[1], syms=g[2]) for t, g in ev["LEVEL"] if s <= t < e]
    # BIG_DOWN tan suat tu luc pilot (moi phut BIG_DOWN dem 1)
    bd = [t for t, g in ev["LEVEL"] if g[1] == "BIG_DOWN" and t >= PILOT_ON]
    out["big_down_minutes_since_pilot"] = Counter(str((t - timedelta(hours=7)).date()) for t in bd)
    out["big_down_minutes_since_pilot"] = {k: int(v) for k, v in sorted(out["big_down_minutes_since_pilot"].items())}
    out["kshourly"] = []
    for t, g in ev["KSH"]:
        if datetime(2026, 12, 5, 3, 0) <= t <= datetime(2026, 12, 5, 7, 5):
            out["kshourly"].append(dict(t=str(t), open=int(g[1]), U=float(g[2])))
    # sizing: b / C so voi cong thuc (dung eq gio gan nhat, KHONG in eq)
    ks = sorted([(t, float(g[3])) for t, g in ev["KSH"]])
    kt = [x[0] for x in ks]
    rat = []
    for _, r in d.iterrows():
        i = np.searchsorted(np.array(kt, dtype="datetime64[ns]"), np.datetime64(r.t), side="right") - 1
        if i < 0:
            continue
        C = ks[i][1]
        base = 0.0225 * C * max(0.0, 1.0 - r.U / 0.6)
        rat.append(dict(sym=r.sym, level=r.level, leg=int(r.leg), b_over_C=r.budget / C,
                        b_over_formula=(r.budget / base) if base > 0 else None))
    rr = pd.DataFrame(rat)
    out["sizing_check"] = dict(
        b_over_C_max=float(rr.b_over_C.max()), b_over_C_med=float(rr.b_over_C.median()),
        leg0_b_over_formula_counts=Counter(np.round(rr[rr.leg == 0].b_over_formula.dropna(), 2)).most_common(8),
        dca_b_over_formula=[float(x) for x in rr[rr.leg > 0].b_over_formula.dropna()])
    # so lenh / ngay D tu pilot
    per = {}
    for k in pd.date_range("2026-11-26", "2026-12-05").strftime("%Y-%m-%d"):
        a, b = dwin(k)
        x = sub[(sub.t >= a) & (sub.t < b) & (sub.t >= PILOT_ON)]
        per[k] = dict(n=int(len(x)), lv=dict(x.level.value_counts()))
        if len(x):
            xt = x.sort_values("t").t.values.astype("datetime64[s]").astype(np.int64)
            per[k]["max20"] = int(max(np.searchsorted(xt, v + 1200, side="left") - i for i, v in enumerate(xt)))
    out["per_D_since_pilot"] = per
    return out, d


def market_context(ev):
    """Dong 'Check level market' (moi phut, bot 242): DownAvg/UpAvg = TB ti le doi 1' cua ~100 coin giam/tang manh nhat,
    DownAvg15M = TB drawdown 15' cua ~100 coin giam manh nhat (MarketBigChangeDetector.calRateChangeAvg(.., 100)),
    btcRate/btcRate15M = BTC 1'/15'. So sanh voi MOI phut live tu 16/11."""
    rows = []
    for t, g in ev["CHKLVL"]:
        rows.append(dict(t=t, bar=g[0], down1=float(g[1]), up1=float(g[2]), down15=float(g[3]), btc1=float(g[4]),
                         btc15=float(g[5]), level=g[6]))
    m = pd.DataFrame(rows).drop_duplicates("bar").sort_values("t").reset_index(drop=True)
    m["bar_t"] = pd.to_datetime(m.bar, format="%Y%m%d %H:%M")
    w = m[(m.bar_t >= "2026-12-05 05:15") & (m.bar_t <= "2026-12-05 06:15")]
    out = dict(n_minutes_all=int(len(m)), from_=str(m.bar_t.min()), to=str(m.bar_t.max()),
               window=[dict(bar=r.bar, down1=r.down1, up1=r.up1, down15=r.down15, btc1=r.btc1, btc15=r.btc15,
                            level=r.level) for _, r in w.iterrows()])
    for c in ("down1", "down15", "btc1", "btc15"):
        x = float(w[c].min())
        out[c + "_min_0515_0615"] = x
        out[c + "_pctrank_vs_live"] = pct_rank(m[c].values, x)
        out[c + "_n_live_minutes_le"] = int((m[c] <= x).sum())
    # BTC tich luy tu chuoi btcRate 1'
    ww = m[(m.bar_t >= "2026-12-05 05:00") & (m.bar_t <= "2026-12-05 06:30")].copy()
    ww["cum"] = (1 + ww.btc1 / 100).cumprod()
    hi = ww[ww.bar_t <= "2026-12-05 05:30"].cum.max()
    lo = ww.cum.min()
    out["btc_cum_peak0500_0530_to_trough"] = float((lo / hi - 1) * 100)
    out["btc_trough_bar"] = str(ww.loc[ww.cum.idxmin(), "bar"])
    out["big_down_minutes_all_live"] = m[m.level == "BIG_DOWN"].bar.tolist()
    # cac phut co down15 <= -8 % trong toan bo log live
    out["live_minutes_down15_le_m8"] = m[m.down15 <= -8].bar.tolist()[:40]
    return out


def backtest_bursts(live_max20, live_ep):
    res = {}
    allday = []
    ep_all = []
    for s in SEEDS:
        p = f"{SIMOUT}/tsx-x14-{s}/storage/printDone.csv"
        d = pd.read_csv(p, on_bad_lines="skip", usecols=["sym", "start", "level"])
        d["start"] = d["start"].astype(str).str.strip()
        d = d[d["start"] < DEV_CUT].copy()            # CHI DEV (< 2024-07-01 +07)
        t = pd.to_datetime(d["start"], format="%Y%m%d %H:%M")
        d["t"] = t
        d = d.sort_values("t").reset_index(drop=True)
        assert d.t.max() < pd.Timestamp("2024-07-01"), "lo dong sau DEV"
        ts = d.t.values.astype("datetime64[m]").astype(np.int64)
        n20 = np.searchsorted(ts, ts + 20, side="left") - np.arange(len(ts))
        d["n20"] = n20
        day = d.t.dt.floor("D")
        dmax = d.groupby(day).n20.max()
        days = pd.date_range(d.t.min().floor("D"), pd.Timestamp("2024-06-30"), freq="D")
        dmax = dmax.reindex(days, fill_value=0)
        allday.append(dmax.values)
        # dot: chuoi leg cach nhau <= 30', idle truoc dot
        gap = np.diff(ts, prepend=ts[0] - 10 ** 6)
        epi = np.cumsum(gap > 30)
        eps = []
        for k, grp in d.groupby(epi):
            i0 = grp.index[0]
            eps.append(dict(size=len(grp), dur=int((grp.t.max() - grp.t.min()).total_seconds() // 60),
                            idle_before_h=float(gap[i0] / 60.0), lv=dict(Counter(grp.level))))
        e = pd.DataFrame(eps)
        ep_all.append(e)
        res[s] = dict(n_dev_legs=int(len(d)), dev_from=str(d.t.min()), n_days=int(len(dmax)),
                      day_max20_p50=q(dmax, 50), day_max20_p90=q(dmax, 90), day_max20_p99=q(dmax, 99),
                      day_max20_max=int(dmax.max()),
                      pct_days_max20_ge_live=float((dmax >= live_max20).mean() * 100),
                      days_per_year_ge_live=float((dmax >= live_max20).sum() / (len(dmax) / 365.25)),
                      ep_n=int(len(e)), ep_size_p90=q(e["size"], 90), ep_size_max=int(e["size"].max()),
                      pct_ep_ge_live=float((e["size"] >= live_ep).mean() * 100),
                      pct_ep_idle12h_ge_live=float((e[e.idle_before_h >= 12]["size"] >= live_ep).mean() * 100)
                      if (e.idle_before_h >= 12).any() else None,
                      legs_in_n20_ge_live_pct=float((n20 >= live_max20).mean() * 100))
    A = np.concatenate(allday)
    E = pd.concat(ep_all, ignore_index=True)
    pooled = dict(day_max20_pctrank_of_live=pct_rank(A, live_max20), day_max20_p50=q(A, 50), day_max20_p90=q(A, 90),
                  day_max20_p95=q(A, 95), day_max20_p99=q(A, 99), day_max20_max=float(A.max()),
                  pct_days_ge_live=float((A >= live_max20).mean() * 100),
                  ep_size_pctrank_of_live=pct_rank(E["size"], live_ep), ep_size_p90=q(E["size"], 90),
                  ep_size_p99=q(E["size"], 99),
                  ep_idle12h_size_pctrank_of_live=pct_rank(E[E.idle_before_h >= 12]["size"], live_ep),
                  ep_idle12h_n=int((E.idle_before_h >= 12).sum()))
    return dict(per_seed=res, pooled=pooled)


def live_episode(sub):
    s, e = dwin("2026-12-04")
    d = sub[(sub.t >= s) & (sub.t < e)].sort_values("t")
    ts = d.t.values.astype("datetime64[m]").astype(np.int64)
    gap = np.diff(ts, prepend=ts[0] - 10 ** 6)
    epi = np.cumsum(gap > 30)
    sizes = d.groupby(epi).size()
    prev = sub[sub.t < d.t.min()].t.max()
    return dict(episodes=[int(x) for x in sizes.values], idle_before_h=float((d.t.min() - prev).total_seconds() / 3600),
                prev_submit=str(prev))


# ------------------------------------------------------------------ (b) slippage
def section_b(ev, sub, fil, prb):
    out = {}
    m = sub.merge(fil[["cid", "t_fill", "avg", "ref", "slip_bps", "src"]], on="cid", how="left")
    # ghep probe: cung sym + ev (ENTRY leg0 / DCA), |t_probe - t_submit| <= 30 s, gan nhat
    pe = prb.copy()
    pe["evk"] = np.where(pe.ev == "DCA", "DCA", "ENTRY")
    feats = []
    for _, r in m.iterrows():
        k = "DCA" if r.level == "DCA_LEVEL1" else "ENTRY"
        c = pe[(pe.sym == r.sym) & (pe.evk == k)]
        if len(c):
            dt = (c.t_probe - r.t).abs()
            j = dt.idxmin()
            if dt[j] <= pd.Timedelta(seconds=30):
                x = c.loc[j]
                feats.append(dict(cid=r.cid, spread_bps=x.spread_bps, l1_ask_ntl=x.l1_ask_ntl, side_ntl=x.side_ntl,
                                  probe_notional=x.notional, probe_slip_x025=x.slip_x025, probe_slip=x.slip_bps,
                                  bar_ret=x.bar_ret, bucket=x.bucket, lat_dec_ms=x.lat_dec_ms,
                                  probe_drift=x.drift_bps, probe_impact=x.impact_bps))
                continue
        feats.append(dict(cid=r.cid))
    m = m.merge(pd.DataFrame(feats), on="cid", how="left")
    m["sub_lag_s"] = (m.t - (pd.to_datetime(m.barmin * 60, unit="s") + pd.Timedelta(hours=7, minutes=1))).dt.total_seconds()
    m["ntl_over_depth"] = m.notional / m.side_ntl
    c2 = defaultdict(list)
    for t, g in ev["C2W"]:
        c2[g[0]].append((t, float(g[1])))
    m["c2_adverse"] = [next((a for (tt, a) in c2.get(r.sym, []) if abs((tt - r.t).total_seconds()) < 30), np.nan)
                       for _, r in m.iterrows()]
    w = m[(m.t >= datetime(2026, 12, 3, 7)) & (m.t < datetime(2026, 12, 6, 7))].copy()
    allp = m[m.t >= PILOT_ON].copy()

    def stats(x):
        s = x.slip_bps.dropna()
        return dict(n=int(len(s)), med=q(s, 50), mean=float(s.mean()) if len(s) else None, p90=q(s, 90),
                    max=float(s.max()) if len(s) else None, n_gt_c2warn=int((s > C2_WARN * 1e4).sum()),
                    n_gt_c2slip=int((s > C2_SLIP * 1e4).sum()), n_neg=int((s < 0).sum()))
    out["win_0312_0612"] = stats(w)
    out["all_since_pilot"] = stats(allp)
    out["win_by_level"] = {k: stats(g) for k, g in w.groupby("level")}
    out["win_by_D"] = {}
    for D in ("2026-12-03", "2026-12-04", "2026-12-05"):
        a, b = dwin(D)
        out["win_by_D"][D] = stats(w[(w.t >= a) & (w.t < b)])
    # khop voi C2_WARN adverse (cung dinh nghia?)
    k = w.dropna(subset=["c2_adverse"])
    out["c2_vs_slip"] = [dict(sym=r.sym, adverse_bps=r.c2_adverse * 1e4, slip_bps=round(r.slip_bps, 1)) for _, r in k.iterrows()]
    # tuong quan Spearman
    cor = {}
    for f in ("spread_bps", "l1_ask_ntl", "side_ntl", "probe_slip_x025", "bar_ret", "lat_dec_ms", "sub_lag_s",
              "ntl_over_depth", "notional"):
        for nm, x in (("win", w), ("all", allp)):
            z = x[["slip_bps", f]].dropna()
            if len(z) >= 8:
                cor[f"{nm}:{f}"] = dict(n=int(len(z)), rho=float(z.slip_bps.rank().corr(z[f].rank())))
    out["spearman"] = cor
    big = w[w.slip_bps > C2_WARN * 1e4].sort_values("slip_bps", ascending=False)
    keep = ["t", "sym", "level", "leg", "notional", "slip_bps", "spread_bps", "l1_ask_ntl", "side_ntl",
            "probe_slip_x025", "probe_drift", "probe_impact", "bar_ret", "bucket", "lat_dec_ms", "sub_lag_s", "U"]
    out["gt_c2warn"] = [{kk: (str(v) if kk == "t" else (None if (isinstance(v, float) and not math.isfinite(v)) else
                                                        (round(v, 3) if isinstance(v, float) else v)))
                         for kk, v in r[keep].items()} for _, r in big.iterrows()]
    # so sanh nhom > c2Warn vs con lai
    grp = {}
    w["is_gt"] = w.slip_bps > C2_WARN * 1e4
    for f in ("spread_bps", "side_ntl", "l1_ask_ntl", "bar_ret", "probe_slip_x025", "probe_drift", "probe_impact", "sub_lag_s"):
        grp[f] = dict(gt_med=q(w[w.is_gt][f], 50), rest_med=q(w[~w.is_gt][f], 50))
    out["gt_vs_rest_median"] = grp
    out["burst_vs_rest"] = dict(
        burst=stats(w[(w.t >= datetime(2026, 12, 5, 5, 20)) & (w.t <= datetime(2026, 12, 5, 6, 10))]),
        rest=stats(w[~((w.t >= datetime(2026, 12, 5, 5, 20)) & (w.t <= datetime(2026, 12, 5, 6, 10)))]))
    # mo ta (KHONG chon nguong): bo leg theo nguong tron
    expl = []
    for thr in (10000, 25000, 50000, 100000):
        keepm = allp.side_ntl >= thr
        expl.append(dict(side_ntl_min=thr, frac_kept=float(keepm.mean()), kept=stats(allp[keepm]),
                         dropped=stats(allp[~keepm & allp.side_ntl.notna()])))
    for thr in (10, 20, 30):
        keepm = allp.spread_bps <= thr
        expl.append(dict(spread_max_bps=thr, frac_kept=float(keepm.mean()), kept=stats(allp[keepm]),
                         dropped=stats(allp[~keepm & allp.spread_bps.notna()])))
    out["exploratory_filters_since_pilot"] = expl
    out["n_probe_matched_win"] = int(w.side_ntl.notna().sum())
    out["sub_lag_s"] = dict(med=q(allp.sub_lag_s, 50), p90=q(allp.sub_lag_s, 90), max=q(allp.sub_lag_s, 100))
    out["lat_dec_ms"] = dict(med=q(allp.lat_dec_ms, 50), p90=q(allp.lat_dec_ms, 90))
    # doi chieu PILOT-M M-X
    mx = {}
    for D in ("20261203", "20261204", "20261205"):
        p = f"{PILOT_M}/D_{D}.json"
        if os.path.exists(p):
            j = json.load(open(p))
            it = j["muc"].get("M-X", {})
            mx[D] = dict(trang_thai=it.get("trang_thai"), mau=it.get("mau"), so_vi_pham=it.get("so_vi_pham"),
                         truot_vao_ngay=it.get("mo_ta", {}).get("truot_vao_ngay"))
    out["pilot_m_MX"] = mx
    return out, w


# ------------------------------------------------------------------ (c) DCA grid
def section_c(ev, sub, fil):
    out = {}
    f = fil.set_index("cid")
    # moi leg DCA live tu pilot: so voi gia leg0 (gia khop) cua cum dang mo
    s = sub[sub.t >= datetime(2026, 11, 16)].sort_values("t")
    first = {}
    rows = []
    closes = sorted([(t, g[0]) for t, g in ev["BOOKCLOSE"]])
    ci = 0
    for _, r in s.iterrows():
        while ci < len(closes) and closes[ci][0] <= r.t:
            first.pop(closes[ci][1], None)
            ci += 1
        if r.leg == 0:
            px = f.avg.get(r.cid, np.nan)
            first[r.sym] = (px if np.isfinite(px) else np.nan, r.cid)
        else:
            fe = first.get(r.sym, (np.nan, None))
            ref = f.ref.get(r.cid, np.nan)
            lvl = GRID[r.leg - 1] if 1 <= r.leg <= 3 else None
            drop = ref / fe[0] - 1 if np.isfinite(fe[0]) and np.isfinite(ref) else np.nan
            rows.append(dict(t=str(r.t), sym=r.sym, leg=int(r.leg), leg0_cid=fe[1], first_px=fe[0], ref=ref,
                             drop=round(float(drop), 5) if np.isfinite(drop) else None, grid_level=lvl,
                             due=bool(np.isfinite(drop) and lvl is not None and drop <= lvl)))
    out["live_dca_legs"] = rows
    out["live_dca_all_due"] = all(r["due"] for r in rows) if rows else None
    # HUSDT ngu canh 05/12 05:40-05:51
    w0, w1 = datetime(2026, 12, 5, 5, 40), datetime(2026, 12, 5, 5, 51)
    out["husdt_aipass"] = [dict(t=str(t), reason=g[1][:40], symbolPred=g[2]) for t, g in ev["AIPASS"]
                           if g[0] == "HUSDT" and w0 <= t <= w1]
    out["husdt_notrade"] = [dict(t=str(t), level=g[1], bar=g[2]) for t, g in ev["NOTRADE"]
                            if g[0] == "HUSDT" and w0 <= t <= w1]
    out["dcagrid_lines_0450_0551"] = [dict(t=str(t), site=g[0], rest=g[1]) for t, g in ev["DCAGRID"]
                                      if datetime(2026, 12, 5, 4, 50) <= t <= w1]
    out["dcagrid_lines_total"] = len(ev["DCAGRID"])
    out["ks_blocked_dca_after_latch"] = len([1 for t, g in ev["KSBLOCK"] if g[1] == "DCA_LEVEL1"])
    out["ks_blocked_dca_syms_sample"] = sorted({g[0] for t, g in ev["KSBLOCK"] if g[1] == "DCA_LEVEL1"})[:20]
    # SO GIAY (ShadowBookC3): add-leg co dat bac grid khong
    opens = {}
    shadd = []
    evs = sorted([(t, "O", g) for t, g in ev["SHOPEN"]] + [(t, "A", g) for t, g in ev["SHADD"]] +
                 [(t, "C", g) for t, g in ev["SHCLOSE"]], key=lambda x: x[0])
    for t, k, g in evs:
        if k == "O":
            opens[g[0]] = float(g[1])
        elif k == "C":
            opens.pop(g[0], None)
        else:
            fe = opens.get(g[0])
            if fe:
                shadd.append(dict(t=t, sym=g[0], leg=int(g[1]), dd=float(g[2]) / fe - 1))
    sa = pd.DataFrame(shadd)
    if len(sa):
        out["paper_addleg"] = dict(n=int(len(sa)), n_drop_gt_m50=int((sa.dd > -0.50).sum()),
                                   n_since_pilot=int((sa.t >= PILOT_ON).sum()),
                                   n_since_pilot_drop_gt_m50=int(((sa.t >= PILOT_ON) & (sa.dd > -0.50)).sum()),
                                   drop_med=q(sa.dd, 50),
                                   examples=[dict(t=str(r.t), sym=r.sym, leg=int(r.leg), drop=round(r.dd, 4))
                                             for _, r in sa[sa.t >= datetime(2026, 12, 3)].head(8).iterrows()])
    return out


# ------------------------------------------------------------------ (d) oi_feat
def section_d(ev):
    out = {}
    out["oiguard_by_day"] = dict(Counter(str(t.date()) for t, g in ev["OIG"]))
    out["s1skip_by_day"] = dict(Counter(str(t.date()) for t, g in ev["S1SKIP"]))
    og = [(t, int(g[0])) for t, g in ev["OIG"]]
    if og:
        out["oiguard_first_last"] = [str(og[0][0]), og[0][1], str(og[-1][0]), og[-1][1]]
    rows = []
    for t, g in ev["OIREF"]:
        fts = datetime.utcfromtimestamp(int(g[0]) / 1000) + timedelta(hours=7)
        rows.append(dict(t=t, fresh=fts, age_min=(t - fts).total_seconds() / 60, stale=g[1]))
    r = pd.DataFrame(rows)
    if len(r):
        r["day"] = r.t.dt.date.astype(str)
        g = r.groupby("day").age_min
        out["oi_refresh_age_by_day"] = {k: dict(n=int(len(v)), med=round(float(v.median()), 1), max=round(float(v.max()), 1))
                                        for k, v in g}
        out["oi_refresh_0512"] = [dict(t=str(x.t), fresh=str(x.fresh), age_min=round(x.age_min, 1), stale=x.stale)
                                  for _, x in r[(r.t >= datetime(2026, 12, 5, 5)) & (r.t <= datetime(2026, 12, 5, 11))].iterrows()]
        out["oi_refresh_age_overall"] = dict(med=q(r.age_min, 50), p95=q(r.age_min, 95), max=q(r.age_min, 100),
                                             n_gt_90=int((r.age_min > 90).sum()))
    out["latch_events"] = [dict(t=str(t), action=g[0]) for t, g in ev["LATCH"]]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ev = parse_log()
    sub, fil, prb = submits_df(ev), fills_df(ev), probe_df(ev)
    log.info("submit %d, fill %d, probe %d", len(sub), len(fil), len(prb))
    res = dict(meta=dict(log=LOGF, dev_cut=DEV_CUT, pilot_on=str(PILOT_ON), c2Warn=C2_WARN, c2Slip=C2_SLIP))
    A, dA = section_a(ev, sub)
    le = live_episode(sub)
    A["live_episode"] = le
    log.info("A: n=%d lv=%s max20=%s ep=%s", A["n_submit_D1204"], A["by_level"], A["max_20min"], le)
    A["market"] = market_context(ev)
    live_ep = max(le["episodes"])
    A["backtest"] = backtest_bursts(A["max_20min"]["n"], live_ep)
    log.info("A backtest pooled: %s", A["backtest"]["pooled"])
    res["a"] = A
    B, w = section_b(ev, sub, fil, prb)
    res["b"] = B
    log.info("B: %s | by_D %s", B["win_0312_0612"], B["win_by_D"])
    res["c"] = section_c(ev, sub, fil)
    log.info("C: live_dca_all_due=%s paper=%s", res["c"]["live_dca_all_due"], res["c"].get("paper_addleg", {}).get("n_drop_gt_m50"))
    res["d"] = section_d(ev)
    log.info("D: %s %s", res["d"]["oiguard_by_day"], res["d"].get("oi_refresh_age_overall"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    w.drop(columns=["t_fill"], errors="ignore").to_csv(a.out.replace(".json", "_fills.csv"), index=False)
    log.info("ghi %s", a.out)


if __name__ == "__main__":
    main()
