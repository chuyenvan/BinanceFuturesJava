#!/usr/bin/env python3
"""WAVE_TAPER — cham theo PREREG_WAVE_TAPER_1205 (vz_e1_wt d3267296) muc "Cua". CHI DEV (< 2024-07-01 +07).
Phong theo research/swave_p1/score_p1.py (d19d8852): MTM gvz_mtm, nguon gia k2021 + res1109 kl + bu fill kl v3
(swave_p1/state/fill_kl.parquet), chan mo qua C: te = C, pnl = 0, gia >= C bi loc truoc MTM, missing = 0 bat buoc.

- Calmar CHINH = CAGR / |maxDD MTM theo NGAY| (equity phut cuoi moi ngay UTC; ngay cuoi = phut cuoi < C; dinh tu CAP0).
- M7 (truoc khi cham): tai lap nen 2024Q1/Q2 (+ ret 2024H1) tung seed khop quarterly_x14_by_seed.csv; lech => DUNG (exit 3).
- Cua (moi bien the TA/TB/TC; prereg):
  (a) dCalmar > 0 o >= 7/8 seed VA can duoi CI90 bootstrap ghep cap (2 000 lan, seed 20261205, trung binh 8 hieu) > 0
      VA Holm 3 bien the (alpha 0,10 mot phia: 0,10/3, 0,10/2, 0,10; p = ti le trung binh bootstrap <= 0);
  (b) trung vi dmaxDD (MTM ngay; bien the - nen, so am) >= 0;
  (c) trung vi(CAGR bien the) >= 0,75 x trung vi(CAGR nen) (bao them trung vi ti so tung seed);
  (d) trung vi dCalmar_ky > 0 o >= 3/4 ky (2021H2 / 2022 / 2023 / 2024H1; moc ky +07). Calmar_ky = CAGR_ky (nam hoa
      theo so ngay cua ky, tu equity MTM tai moc dau/cuoi ky) / |maxDD MTM NGAY trong ky (dinh tu equity dau ky)|.
  PASS = (a)(b)(c)(d). Chon 1 bien the: trung vi Calmar bien the cao nhat trong cac bien the PASS.
- Bao them (khong phai cua): so chan DEV, leg0 bi giam (sim.out WTAPER_LEG0, DEV), von dung u (sim.out, DEV), dPnL nam.

Usage:
  score_wt.py --selftest [--seeds ...]                       nen vs chinh no => moi delta = 0 (kiem script)
  score_wt.py --var TA=wtp-a TB=wtp-b TC=wtp-c [--base tsx-x14] [--out DIR]   cham that (CHI khi MASTER mo luoi)
"""
import argparse
import json
import logging
import math
import os
import re
import sys

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
log = logging.getLogger("score_wt")

GVZ = "/home/ubuntu/claude_master/gvz"
K2021 = "/home/ubuntu/claude_master/gvz/k2021"
KL = "/home/ubuntu/claude_master/res1109/r1_s1/kl"
W = "/home/ubuntu/claude_master/w3/wave_taper"
FILL_DIR = "/home/ubuntu/claude_master/w3/swave_p1/state"   # fill kl v3 (SMALL_WAVE P1 cham 04/12), chi doc
MTM_REF = "/home/ubuntu/claude_master/tsx/mtm_vision.json"
SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
CUT_LOCAL = pd.Timestamp("2024-07-01 00:00")              # +07 (truc printDone)
C_UTC = CUT_LOCAL - pd.Timedelta(hours=7)                  # 2024-06-30 17:00 UTC
C_MS = int(C_UTC.tz_localize("UTC").value // 10 ** 6)
SIM0_UTC = pd.Timestamp("2021-07-01 00:00")                # dau sim (TIME_RUN 20210701 + 7h, JVM +07)
YEARS = (2021, 2022, 2023, 2024)
QUARTERS = [("2021Q3", "2021-07-01", "2021-10-01"), ("2021Q4", "2021-10-01", "2022-01-01"), ("2022Q1", "2022-01-01", "2022-04-01"),
            ("2022Q2", "2022-04-01", "2022-07-01"), ("2022Q3", "2022-07-01", "2022-10-01"), ("2022Q4", "2022-10-01", "2023-01-01"),
            ("2023Q1", "2023-01-01", "2023-04-01"), ("2023Q2", "2023-04-01", "2023-07-01"), ("2023Q3", "2023-07-01", "2023-10-01"),
            ("2023Q4", "2023-10-01", "2024-01-01"), ("2024Q1", "2024-01-01", "2024-04-01"), ("2024Q2", "2024-04-01", "2024-07-01")]
M7_REF = "/home/ubuntu/claude_master/vz_e1_wt/docs/result/golive_quarterly/quarterly_x14_by_seed.csv"
M7_Q = ("2024Q1", "2024Q2")
M7_TOL_PP = 1e-4          # dd, ret (diem %)
M7_TOL_CALMAR = 1e-3
BOOT_N, BOOT_SEED = 2000, 20261205
ALPHA = 0.10
NPOS_MIN = 7
CAGR_RATIO = 0.75
PERIODS_MIN = 3
PERIODS = ("2021H2", "2022", "2023", "2024H1")
RX_DAY = re.compile(r"Update (\d{8}) \d\d:\d\d => b:\s*(-?\d+)\s+pD:\s*-?\d+\s+m:\s*(-?\d+).*?unP:\s*(-?\d+)")
RX_T = re.compile(r"t=(\d{8}) (\d\d:\d\d)")

sys.path.insert(0, GVZ)
import gvz_mtm as MT  # noqa: E402  (patch R: _work_vision, MTMStateD, MTM_COSTS legacy)
R = MT.R
assert R._work is MT._work_vision
assert R.CAP0 == 35000.0 and R.DAY0 == "20210701"


def kp(ym):
    return os.path.join(K2021 if ym < "2021-12" else KL, "kline1m-%s.parquet" % ym)


_orig_mc = MT.month_close


FILL = os.path.join(FILL_DIR, "fill_kl.parquet")
_FILL = []


def _fill_month(ym):
    """[score_p1, giu nguyen] res1109 kl THIEU TRON NGAY cho 14 sym-day (02/2022: IMX, MASK, PEOPLE, UNFI; 04/2022: LUNA, SKL, ZIL)
    ma chan VA/VAB can (nen + VB khong cham) -> MTM missing 12-14. Bu bang Vision DAILY klines 1m (sha256 OK; monthly Vision
    cung thieu cac ngay nay); ngay doi chung trung close 3/3. Chi bu sym-day vang mat hoan toan => nen/VB khong doi."""
    if not _FILL:
        _FILL.append(pd.read_parquet(FILL) if os.path.exists(FILL) else pd.DataFrame(columns=["ts", "sym", "close"]))
    f = _FILL[0]
    a = pd.Timestamp(ym + "-01")
    lo, hi = int(a.value // 10 ** 6), int((a + pd.offsets.MonthBegin(1)).value // 10 ** 6)
    return f[(f["ts"] >= lo) & (f["ts"] < hi) & (f["ts"] < C_MS)]


def month_close_cut(ym):
    """close 1m cua thang, CHI ts < C (khong de gia VALIDATION vao MTM, ke ca qua ffill/bfill) + bu sym-day thieu (FILL)."""
    d = _orig_mc(ym)
    out = {}
    for s, (ts, cl) in d.items():
        k = ts < C_MS
        out[s] = (ts[k], cl[k])
    for s, g in _fill_month(ym).groupby("sym"):
        fts = g["ts"].to_numpy(np.int64)
        fcl = g["close"].to_numpy(np.float32)
        ts, cl = out.get(s, (np.zeros(0, np.int64), np.zeros(0, np.float32)))
        assert not np.isin(fts, ts).any(), "FILL trung ts co san %s %s" % (s, ym)
        ts2 = np.concatenate([ts, fts])
        o = np.argsort(ts2, kind="mergesort")
        out[s] = (ts2[o], np.concatenate([cl, fcl])[o])
    return out


MT.kp = kp
MT.month_close = month_close_cut
DAY0 = pd.Timestamp(R.DAY0)
YB = {y: pd.Timestamp("%d-01-01 00:00" % (y + 1)) - pd.Timedelta(hours=7) for y in YEARS}   # moc cuoi nam +07 (UTC)
MIN_C = int((C_UTC - DAY0) // pd.Timedelta(minutes=1))
MIN_YB = {y: int((t - DAY0) // pd.Timedelta(minutes=1)) for y, t in YB.items()}
MIN_P = {"2021H2": (0, MIN_YB[2021]), "2022": (MIN_YB[2021], MIN_YB[2022]), "2023": (MIN_YB[2022], MIN_YB[2023]),
         "2024H1": (MIN_YB[2023], MIN_C)}
MIN_Q = {q: (int((pd.Timestamp(a) - pd.Timedelta(hours=7) - DAY0) // pd.Timedelta(minutes=1)),
             int((pd.Timestamp(b) - pd.Timedelta(hours=7) - DAY0) // pd.Timedelta(minutes=1))) for q, a, b in QUARTERS}


class DevState(MT.MTMStateD):
    """MTMStateD + chi so DEV: phut trong [dau sim, C): peak/maxDD, equity cuoi, equity tai moc cuoi nam +07, DD ngay."""

    def __init__(self):
        super().__init__()
        self.peak = R.CAP0
        self.mdd = 0.0
        self.last = R.CAP0
        self.ye = {}
        self.dpeak = R.CAP0
        self.dmdd = 0.0
        self.nmin = 0
        self.q = {}                                  # quy -> [peak tu dau quy, dd, eq cuoi]
        self.pd = {}                                 # ky -> [peak ngay tu equity dau ky, dd ngay]

    def feed(self, m_global, eq):
        super().feed(m_global, eq)
        v = np.asarray(eq["legacy"], float)
        m = int(m_global) + np.arange(len(v))
        k = m < MIN_C
        if not k.any():
            return
        v, m = v[k], m[k]
        self.nmin += len(v)
        rp = np.maximum.accumulate(np.concatenate(([self.peak], v)))[1:]
        self.mdd = min(self.mdd, float((v / rp - 1.0).min() * 100.0))
        self.peak = float(rp[-1])
        for y, my in MIN_YB.items():
            if m[0] < my:                       # phut cuoi < moc cuoi nam y (ngay sau ghi de => gia tri cuoi cung dung)
                self.ye[y] = float(v[int(np.searchsorted(m, my, "left")) - 1])
        for q, (qa, qb) in MIN_Q.items():
            k2 = (m >= qa) & (m < qb)
            if not k2.any():
                continue
            w = v[k2]
            st = self.q.setdefault(q, [float(w[0]), 0.0, None])
            rq = np.maximum.accumulate(np.concatenate(([st[0]], w)))[1:]
            st[1] = min(st[1], float((w / rq - 1.0).min() * 100.0))
            st[0] = float(rq[-1])
            st[2] = float(w[-1])
        self.last = float(v[-1])
        d = float(v[-1])
        self.dpeak = max(self.dpeak, d)
        self.dmdd = min(self.dmdd, (d / self.dpeak - 1.0) * 100.0)
        md = int(m[-1])                              # diem ngay thuoc ky chua phut cuoi cua no
        for p, (pa, pb) in MIN_P.items():
            if pa <= md < pb:
                if p not in self.pd:
                    e0 = R.CAP0 if p == "2021H2" else self.ye.get(int(p[:4]) - 1)
                    assert e0 is not None, "thieu equity dau ky %s" % p
                    self.pd[p] = [float(e0), 0.0]
                st = self.pd[p]
                st[0] = max(st[0], d)
                st[1] = min(st[1], (d / st[0] - 1.0) * 100.0)

    def devres(self):
        years = (C_UTC - SIM0_UTC) / pd.Timedelta(days=365.25)
        cagr = ((self.last / R.CAP0) ** (1.0 / years) - 1.0) * 100.0
        prev = R.CAP0
        yp = {}
        for y in YEARS:
            e = self.last if y == 2024 else self.ye.get(y)
            yp[str(y)] = None if e is None else e - prev
            prev = e if e is not None else prev
        inf = float("inf")
        per = {}
        prevy = {"2021H2": None, "2022": 2021, "2023": 2022, "2024H1": 2023}
        for p, (pa, pb) in MIN_P.items():
            e0 = R.CAP0 if prevy[p] is None else self.ye.get(prevy[p])
            e1 = self.last if p == "2024H1" else self.ye.get(int(p[:4]))
            dd = self.pd.get(p, [None, 0.0])[1]
            days = (pb - pa) / 1440.0
            if e0 is None or e1 is None:
                per[p] = None
                continue
            cg = ((e1 / e0) ** (365.25 / days) - 1.0) * 100.0
            per[p] = dict(eq0=e0, eq1=e1, days=days, cagr=cg, dd=dd, calmar=(cg / abs(dd) if dd < 0 else None))
        return dict(eq_end=self.last, cagr=cagr, periods=per,
                    maxdd=self.dmdd, calmar=(cagr / abs(self.dmdd) if self.dmdd < 0 else inf),          # CHINH: theo ngay
                    maxdd_min=self.mdd, calmar_min=(cagr / abs(self.mdd) if self.mdd < 0 else inf),     # phu: theo phut
                    year_pnl=yp, n_min=self.nmin, quarters={q: dict(dd=v[1], eq_end=v[2]) for q, v in self.q.items()})


_res_prev = R._mtm_result


def _res_dev(st):
    out = _res_prev(st)
    out["dev"] = st.devres()
    return out


R.MTMState = DevState
R._mtm_result = _res_dev


def legs_dev(tag):
    d = R.load_legs(tag)
    n_all = len(d)
    d = d[d["ts"] < CUT_LOCAL].copy()
    over = d["te"] >= CUT_LOCAL
    d.loc[over, "te"] = CUT_LOCAL
    d.loc[over, "pnl"] = 0.0
    log.info("%s: %d chan, DEV %d (mo qua C: %d, cat te=C, pnl=0)", tag, n_all, len(d), int(over.sum()))
    return d


def sim_out(tag):
    return os.path.join(R.tagdir(tag), "logs", "sim.out")


RX_L0 = re.compile(r"WTAPER_LEG0 sym=\S+ t=(\d{8}) \d\d:\d\d lvl=\S+ k=(\d+) m=(\S+)")


def extras(tag, d):
    keys = set(zip(d["sym"], d["start"].astype(str).str.strip()))
    u, n0, nred, kmax = [], 0, 0, 0
    p = sim_out(tag)
    if os.path.exists(p):
        day = {}
        with open(p, errors="ignore") as fh:
            for ln in fh:
                mm = RX_DAY.search(ln)
                if mm and mm.group(1) < "20240701":
                    day[mm.group(1)] = (int(mm.group(3)), int(mm.group(2)) + int(mm.group(4)))
                    continue
                if "WTAPER_LEG0" in ln:
                    ml = RX_L0.search(ln)
                    if ml and ml.group(1) < "20240701":
                        n0 += 1
                        kmax = max(kmax, int(ml.group(2)))
                        if float(ml.group(3)) < 1.0:
                            nred += 1
        u = [m / e for m, e in day.values() if e > 0]
    return dict(n_legs_dev=len(d), wt_leg0_dev=n0, wt_leg0_reduced_dev=nred, wt_kmax_dev=kmax,
                u_mean=(float(np.mean(u)) if u else None), u_max=(float(np.max(u)) if u else None)), keys


def q_realized(d):
    """ROI quy thuc hien (+07, theo gio DONG) nhu GOLIVE_QUARTERLY: sum pnl dong trong quy / (CAP0 + sum pnl dong truoc quy)."""
    out = {}
    for q, a, b in QUARTERS:
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        bal0 = R.CAP0 + float(d.loc[d["te"] < a, "pnl"].sum())
        pnl = float(d.loc[(d["te"] >= a) & (d["te"] < b), "pnl"].sum())
        out[q] = dict(bal0=bal0, pnl=pnl, roi=pnl / bal0 * 100.0)
    return out


def m7_check(base_tags, out):
    """ERRATA3 M7: nen 2024Q1/Q2 (dd_q, ret_mtm, calmar quy) + ret 2024H1 khop quarterly_x14_by_seed.csv tung seed."""
    import csv
    ref = {(r["seed"], r["period"]): r for r in csv.DictReader(open(M7_REF)) if r["phase"] == "DEV"}
    rows, worst = {}, 0.0
    ok = True
    for s, t in base_tags.items():
        dv, qr = out[t]["mtm"]["dev"], out[t]["q_realized"]
        qs = dv["quarters"]
        r = {}
        prev = qs["2023Q4"]["eq_end"]
        h1 = 1.0
        for q in M7_Q:
            rr = ref.get((s.upper(), q))
            if rr is None:
                ok = False
                r[q] = "thieu tham chieu"
                continue
            ret = (qs[q]["eq_end"] / prev - 1.0) * 100.0
            prev = qs[q]["eq_end"]
            h1 *= 1.0 + ret / 100.0
            cagr_ann = ((1.0 + qr[q]["roi"] / 100.0) ** 4 - 1.0) * 100.0
            cal = cagr_ann / abs(qs[q]["dd"]) if qs[q]["dd"] < 0 else float("inf")
            dd_d = abs(qs[q]["dd"] - float(rr["dd_q_legacy"]))
            rt_d = abs(ret - float(rr["ret_mtm_legacy"]))
            ca_d = abs(cal - float(rr["calmar"]))
            r[q] = dict(dd=qs[q]["dd"], dd_ref=float(rr["dd_q_legacy"]), ret=ret, ret_ref=float(rr["ret_mtm_legacy"]),
                        calmar=cal, calmar_ref=float(rr["calmar"]), d_dd=dd_d, d_ret=rt_d, d_calmar=ca_d)
            worst = max(worst, dd_d, rt_d)
            if dd_d > M7_TOL_PP or rt_d > M7_TOL_PP or ca_d > M7_TOL_CALMAR:
                ok = False
        h1_ref = (1 + float(ref[(s.upper(), "2024Q1")]["ret_mtm_legacy"]) / 100) * \
                 (1 + float(ref[(s.upper(), "2024Q2")]["ret_mtm_legacy"]) / 100) - 1
        r["2024H1_ret"] = dict(ret=(h1 - 1) * 100, ret_ref=h1_ref * 100, d=abs((h1 - 1) - h1_ref) * 100)
        if r["2024H1_ret"]["d"] > M7_TOL_PP:
            ok = False
        rows[s] = r
    return dict(ok=ok, worst_abs_pp=worst, tol_pp=M7_TOL_PP, tol_calmar=M7_TOL_CALMAR, rows=rows)


def score_tags(tags, workers):
    cache_p = os.path.join(W, "state", "score_mtm_cache.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    out, keys = {}, {}
    need = {}
    for t in sorted(set(tags)):
        md5 = R.md5_of(t)
        d = legs_dev(t)
        ex, keys[t] = extras(t, d)
        out[t] = dict(md5=md5, **ex)
        out[t]["q_realized"] = q_realized(d)
        ck = "wt1|%s|%s|cut%s" % (t, md5, CUT_LOCAL.strftime("%Y%m%d"))
        if ck in cache:
            out[t]["mtm"] = cache[ck]
        else:
            need[t] = (d, ck)
    if need:
        res = R.run_mtm({t: v[0] for t, v in need.items()}, workers=workers, chunk=30)
        for t, (d, ck) in need.items():
            r = dict(dev=res[t]["dev"], missing=int(res[t]["legacy"]["missing"]),
                     dd_year={str(k): v for k, v in res[t]["legacy"]["dd_year"].items()})
            cache[ck] = r
            out[t]["mtm"] = r
        os.makedirs(os.path.dirname(cache_p), exist_ok=True)
        json.dump(cache, open(cache_p, "w"), indent=1)
    for t in out:
        assert out[t]["mtm"]["missing"] == 0, "MTM thieu gia %s: %d" % (t, out[t]["mtm"]["missing"])
    return out, keys


def ref_check(base_tags, out):
    """dd_year 2021-2023 cua nen (nguon gia moi) == mtm_vision.json (nguon Vision cu)."""
    if not os.path.exists(MTM_REF):
        return {"ref": "khong co"}
    ref = json.load(open(MTM_REF))
    rows = {}
    for s, t in base_tags.items():
        k = "X14_" + s.upper()
        if k not in ref or ref[k].get("md5") != out[t]["md5"]:
            rows[s] = "khong co ban tham chieu cung md5"
            continue
        a = {y: round(float(ref[k]["legacy"]["dd_year"][str(y)]), 6) for y in (2021, 2022, 2023)}
        b = {y: round(float(out[t]["mtm"]["dd_year"][str(y)]), 6) for y in (2021, 2022, 2023)}
        rows[s] = dict(ref=a, new=b, max_abs_diff=max(abs(a[y] - b[y]) for y in a))
    return rows


def boot(d):
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(d), size=(BOOT_N, len(d)))
    mb = d[idx].mean(axis=1)
    return float(np.percentile(mb, 5)), float(np.percentile(mb, 95)), float(np.mean(mb <= 0.0))


def _med(x):
    x = [v for v in x if v is not None and np.isfinite(v)]
    return float(np.median(x)) if x else float("nan")


def evaluate(base_tags, var_tags, out, keys):
    res = {}
    cb = {s: out[base_tags[s]]["mtm"]["dev"]["cagr"] for s in base_tags}
    for v, tags in var_tags.items():
        rows = {}
        for s in tags:
            b, x = out[base_tags[s]]["mtm"]["dev"], out[tags[s]]["mtm"]["dev"]
            kb, kx = keys[base_tags[s]], keys[tags[s]]
            dper = {}
            for p in PERIODS:
                pb, px = b["periods"].get(p), x["periods"].get(p)
                ok = pb and px and pb["calmar"] is not None and px["calmar"] is not None
                dper[p] = dict(d_calmar=(px["calmar"] - pb["calmar"]) if ok else None,
                               calmar_base=pb["calmar"] if pb else None, calmar_var=px["calmar"] if px else None,
                               d_dd=(px["dd"] - pb["dd"]) if (pb and px) else None,
                               d_cagr=(px["cagr"] - pb["cagr"]) if (pb and px) else None)
            rows[s] = dict(calmar_base=b["calmar"], calmar_var=x["calmar"], d_calmar=x["calmar"] - b["calmar"],
                           maxdd_base=b["maxdd"], maxdd_var=x["maxdd"], d_dd=x["maxdd"] - b["maxdd"],
                           cagr_base=b["cagr"], cagr_var=x["cagr"], cagr_ratio=(x["cagr"] / b["cagr"] if b["cagr"] else None),
                           d_calmar_min=x["calmar_min"] - b["calmar_min"], d_dd_min=x["maxdd_min"] - b["maxdd_min"],
                           d_pnl={y: (None if x["year_pnl"][y] is None or b["year_pnl"][y] is None
                                      else x["year_pnl"][y] - b["year_pnl"][y]) for y in b["year_pnl"]},
                           base_pnl=b["year_pnl"], periods=dper,
                           base_legs_lost=len(kb - kx), base_legs_added=len(kx - kb),
                           n_legs_dev=out[tags[s]]["n_legs_dev"], wt_leg0_dev=out[tags[s]]["wt_leg0_dev"],
                           wt_leg0_reduced_dev=out[tags[s]]["wt_leg0_reduced_dev"], wt_kmax_dev=out[tags[s]]["wt_kmax_dev"],
                           u_mean=out[tags[s]]["u_mean"], u_max=out[tags[s]]["u_max"],
                           u_mean_base=out[base_tags[s]]["u_mean"])
        dc = np.array([rows[s]["d_calmar"] for s in tags], float)
        lo, hi, p = boot(dc)
        npos = int((dc > 0).sum())
        gb_dd = _med([rows[s]["d_dd"] for s in tags])
        med_cv = _med([rows[s]["cagr_var"] for s in tags])
        med_cb = _med([cb[s] for s in tags])
        per = {}
        for pp in PERIODS:
            md = _med([rows[s]["periods"][pp]["d_calmar"] for s in tags])
            nn = sum(1 for s in tags if rows[s]["periods"][pp]["d_calmar"] is None)
            per[pp] = dict(med_dcalmar=md, n_pos=sum(1 for s in tags if (rows[s]["periods"][pp]["d_calmar"] or 0) > 0),
                           n_undefined=nn, ok=bool(np.isfinite(md) and md > 0))
        nper = sum(1 for z in per.values() if z["ok"])
        res[v] = dict(rows=rows, n_seeds=len(tags), dcalmar_med=float(np.median(dc)), dcalmar_mean=float(dc.mean()),
                      calmar_var_med=_med([rows[s]["calmar_var"] for s in tags]),
                      n_pos=npos, ci90=[lo, hi], p_boot=p,
                      gb_med_ddd=gb_dd, gc_med_cagr_var=med_cv, gc_med_cagr_base=med_cb,
                      gc_ratio_of_medians=(med_cv / med_cb if med_cb else None),
                      gc_med_seed_ratio=_med([rows[s]["cagr_ratio"] for s in tags]),
                      gd_periods=per, gd_n_ok=nper,
                      ga_partial=bool(npos >= NPOS_MIN and lo > 0), gb=bool(gb_dd >= 0.0),
                      gc=bool(med_cv >= CAGR_RATIO * med_cb), gd=bool(nper >= PERIODS_MIN))
    order = sorted(res, key=lambda v: res[v]["p_boot"])
    stop = False
    for i, v in enumerate(order):
        a = ALPHA / (len(order) - i)
        rej = (not stop) and res[v]["p_boot"] <= a
        stop = stop or not rej
        res[v]["holm_alpha"] = a
        res[v]["holm_reject"] = bool(rej)
        res[v]["ga"] = bool(res[v]["ga_partial"] and rej)
        res[v]["PASS"] = bool(res[v]["ga"] and res[v]["gb"] and res[v]["gc"] and res[v]["gd"])
    ok = [v for v in res if res[v]["PASS"]]
    pick = max(ok, key=lambda v: res[v]["calmar_var_med"]) if ok else None
    return res, pick


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--base", default="tsx-x14")
    ap.add_argument("--var", nargs="*", default=[])
    ap.add_argument("--seeds", nargs="*", default=list(SEEDS))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    base_tags = {s: "%s-%s" % (a.base, s) for s in a.seeds}
    if a.selftest:
        var_tags = {v: dict(base_tags) for v in ("TA", "TB", "TC")}
        outdir = a.out or os.path.join(W, "score_selftest")
    else:
        if not a.var:
            log.error("can --var hoac --selftest")
            return 2
        var_tags = {}
        for kv in a.var:
            v, pre = kv.split("=", 1)
            var_tags[v] = {s: "%s-%s" % (pre, s) for s in a.seeds}
        outdir = a.out or "/home/ubuntu/claude_master/vz_e1_wt/docs/result/wave_taper"
    tags = list(base_tags.values()) + [t for d in var_tags.values() for t in d.values()]
    out, keys = score_tags(tags, a.workers)
    ref = ref_check(base_tags, out)
    m7 = m7_check(base_tags, out)
    log.info("M7 tai lap nen 2024H1: %s (worst |d| %.2e pp)", "DAT" if m7["ok"] else "KHONG DAT", m7["worst_abs_pp"])
    if not m7["ok"]:
        os.makedirs(outdir, exist_ok=True)
        json.dump(dict(m7=m7, ref_check=ref), open(os.path.join(outdir, "WT_SCORE_M7_FAIL.json"), "w"), indent=1, default=float)
        log.error("M7 KHONG DAT -> DUNG, khong cham (bao MASTER)")
        return 3
    res, pick = evaluate(base_tags, var_tags, out, keys)
    os.makedirs(outdir, exist_ok=True)
    js = dict(prereg="PREREG_WAVE_TAPER_1205 @ d3267296 (sha256 b3249b70)", selftest=a.selftest,
              cut_local=str(CUT_LOCAL), fill=(json.load(open(FILL[:-8] + ".json")) if os.path.exists(FILL[:-8] + ".json") else None),
              base=base_tags, var=var_tags, ref_check=ref, m7=m7, result=res, pick=pick,
              runs={t: {k: v for k, v in o.items() if k != "mtm"} for t, o in out.items()})
    json.dump(js, open(os.path.join(outdir, "WT_SCORE.json"), "w"), indent=1, default=float)
    if a.selftest:
        bad = [(v, s) for v in res for s, r in res[v]["rows"].items()
               if r["d_calmar"] != 0 or r["d_dd"] != 0 or r["d_calmar_min"] != 0 or r["d_dd_min"] != 0 or any(x not in (0, 0.0) for x in r["d_pnl"].values())
               or r["base_legs_lost"] or r["base_legs_added"] or r["cagr_ratio"] != 1.0
               or any(z["d_calmar"] != 0 or z["d_dd"] != 0 or z["d_cagr"] != 0 for z in r["periods"].values())]
        log.info("SELFTEST delta=0: %s (sai %d) | ref_check=%s", "DAT" if not bad else "KHONG DAT", len(bad),
                 json.dumps(ref))
        log.info("SELFTEST cua (ky vong KHONG PASS vi delta=0): %s",
                 {v: dict(PASS=res[v]["PASS"], n_pos=res[v]["n_pos"], ci90=res[v]["ci90"], p=res[v]["p_boot"],
                          gb=res[v]["gb"], gc=res[v]["gc"], gd_n_ok=res[v]["gd_n_ok"]) for v in res})
        log.info("SELFTEST ky nen (trung vi Calmar_ky nen): %s", {pp: _med([out[base_tags[s]]["mtm"]["dev"]["periods"][pp]["calmar"]
                                                                      for s in base_tags]) for pp in PERIODS})
        return 0 if not bad else 1
    for v in res:
        log.info("VAR %s PASS=%s a=%s(n_pos=%d ci90=[%.4f,%.4f] p=%.4f holm=%s) b=%s(med dDD %.3f) c=%s(%.2f/%.2f) d=%s(%d/4)",
                 v, res[v]["PASS"], res[v]["ga"], res[v]["n_pos"], res[v]["ci90"][0], res[v]["ci90"][1], res[v]["p_boot"],
                 res[v]["holm_reject"], res[v]["gb"], res[v]["gb_med_ddd"], res[v]["gc"], res[v]["gc_med_cagr_var"],
                 res[v]["gc_med_cagr_base"], res[v]["gd"], res[v]["gd_n_ok"])
    log.info("PICK %s", pick)
    return 0


if __name__ == "__main__":
    sys.exit(main())
