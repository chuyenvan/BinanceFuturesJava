#!/usr/bin/env python3
"""A1 doc lap WAVE_TAPER — tinh lai tu printDone (chi DEV < 2024-07-01 +07). Khong import code cham cua du an."""
import csv, glob, hashlib, json, logging, math, os, sys
from datetime import date, datetime, timedelta
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.FileHandler("/tmp/m1205/a1wt/a1wt.log", mode="w"), logging.StreamHandler(sys.stdout)])
L = logging.getLogger("a1wt")

OUT = os.path.expanduser("~/kaggle_sim/out")
W = os.path.expanduser("~/claude_master/w3/wave_taper")
K2021 = "/home/ubuntu/claude_master/gvz/k2021"
KL = "/home/ubuntu/claude_master/res1109/r1_s1/kl"
FILL = "/home/ubuntu/claude_master/w3/swave_p1/state/fill_kl.parquet"
QREF = "/home/ubuntu/claude_master/vz_e1_wt/docs/result/golive_quarterly/quarterly_x14_by_seed.csv"
SEEDS = ["a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024"]
ARMS = {"TA": "wtp-a", "TB": "wtp-b", "TC": "wtp-c"}
ARM_FLAG = {"TA": "A", "TB": "B", "TC": "C"}
CAP0 = 35000.0
JAR_SHA = "da1bc1e7c258748e37747aea7a0d2cfcc129032e3a0c12c36f5fba4913b0ce43"
JAR_MD5 = "79b4bd1881c724774e76a65b1e2a14b9"
TZ = 7 * 60  # +07 phut
CUT_LOCAL = "20240701 00:00"
D0 = date(2021, 7, 1)
D1 = date(2024, 6, 30)
DAYS = [D0 + timedelta(i) for i in range((D1 - D0).days + 1)]
EPOCH = date(1970, 1, 1)
CUT_UTC_MIN = int((datetime(2024, 7, 1) - datetime(1970, 1, 1)).total_seconds() // 60) - TZ
SAMPLE_MOD_MS = (16 * 60 + 59) * 60000  # 23:59 +07 = 16:59 UTC
PERIODS = {"2021H2": (date(2021, 7, 1), date(2021, 12, 31)), "2022": (date(2022, 1, 1), date(2022, 12, 31)),
           "2023": (date(2023, 1, 1), date(2023, 12, 31)), "2024H1": (date(2024, 1, 1), date(2024, 6, 30))}


def local_to_utc_min(s):
    dt = datetime.strptime(s.strip(), "%Y%m%d %H:%M")
    return int((dt - datetime(1970, 1, 1)).total_seconds() // 60) - TZ


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_legs(tag):
    """Loc thoi gian TRUOC khi giu dong: chi start < CUT_LOCAL. Khong log noi dung dong."""
    p = os.path.join(OUT, tag, "storage", "printDone.csv")
    legs, n_all, n_cross, qdiff = [], 0, 0, 0.0
    with open(p) as fh:
        rd = csv.reader(fh)
        hdr = next(rd)
        ix = {k: hdr.index(k) for k in ("sym", "side", "entry", "start", "end", "quantity", "margin", "pnl", "level")}
        for row in rd:
            if len(row) < len(hdr) - 1:
                continue
            n_all += 1
            st = row[ix["start"]].strip()
            if not (st < CUT_LOCAL):
                continue
            en = row[ix["end"]].strip()
            s_min = local_to_utc_min(st)
            if en >= CUT_LOCAL:
                e_min, pnl = CUT_UTC_MIN, 0.0
                n_cross += 1
            else:
                e_min, pnl = local_to_utc_min(en), float(row[ix["pnl"]])
            entry = float(row[ix["entry"]]); q = float(row[ix["quantity"]]); mg = float(row[ix["margin"]])
            if entry > 0 and q > 0:
                qdiff = max(qdiff, abs(mg / entry / q - 1))
            legs.append(dict(sym=row[ix["sym"]].strip(), side=row[ix["side"]].strip(), entry=entry, q=q,
                             s=s_min, e=e_min, pnl=pnl, level=row[ix["level"]].strip()))
    return legs, n_all, n_cross, qdiff


def month_path(ym):
    return os.path.join(K2021 if ym < "2021-12" else KL, "kline1m-%s.parquet" % ym)


def load_prices(syms_needed, start_need):
    """Gia mau ngay (close 1m tai 16:59 UTC, ffill trong ngay UTC) + gia phut tai start chan (de map sym)."""
    daily = {}  # (sym, utc_day) -> close tai <=16:59 UTC (23:59 +07)
    dfull = {}  # (sym, utc_day) -> close cuoi ngay UTC (<=23:59 UTC)
    startpx = {}
    months = sorted({"%04d-%02d" % (d.year, d.month) for d in DAYS})
    fill = pd.read_parquet(FILL)
    fill["sym"] = fill["sym"].astype(str)
    max_ts = 0
    for ym in months:
        d = pd.read_parquet(month_path(ym), columns=["ts", "sym", "close"])
        d["sym"] = d["sym"].astype(str)
        d = d[d.sym.isin(syms_needed)]
        f = fill[(fill.ts >= d.ts.min()) & (fill.ts <= d.ts.max())] if len(d) else fill.iloc[0:0]
        if len(f):
            key_d = set(zip(d.sym, d.ts // 86400000))
            f = f[[(s, t // 86400000) not in key_d for s, t in zip(f.sym, f.ts)]]
            d = pd.concat([d, f[["ts", "sym", "close"]]], ignore_index=True)
        d = d[d.ts < CUT_UTC_MIN * 60000]  # gia >= C loai truoc MTM
        if len(d):
            max_ts = max(max_ts, int(d.ts.max()))
        mod = d.ts % 86400000
        dd = d[mod <= SAMPLE_MOD_MS].sort_values("ts").drop_duplicates(["sym", "ts"], keep="last")
        dd = dd.assign(day=dd.ts // 86400000).drop_duplicates(["sym", "day"], keep="last")
        daily.update({(s, int(dy)): float(c) for s, dy, c in zip(dd.sym, dd.day, dd.close)})
        df = d.sort_values("ts").assign(day=d.ts // 86400000).drop_duplicates(["sym", "day"], keep="last") if len(d) else d.assign(day=0)
        dfull.update({(s, int(dy)): float(c) for s, dy, c in zip(df.sym, df.day, df.close)})
        need = start_need.get(ym)
        if need:
            sub = d[d.ts.isin({t for _, t in need})]
            m = {(s, int(t)): float(c) for s, t, c in zip(sub.sym, sub.ts, sub.close)}
            for k in need:
                if k in m:
                    startpx[k] = m[k]
        L.info("gia %s: %d sym-ngay tich luy", ym, len(daily))
    return daily, dfull, startpx, max_ts


def tick(sym):
    return sym if sym.endswith("USDT") else sym + "USDT"


SAMP_ICT = [(int((d - EPOCH).days * 1440 + 16 * 60 + 59), (d - EPOCH).days, "ict") for d in DAYS]
SAMP_UTC = [(int((d - EPOCH).days * 1440 + 23 * 60 + 59), (d - EPOCH).days, "full") for d in DAYS[:-1]] + [SAMP_ICT[-1]]


def equity_daily(legs, tabs, samp):
    n = len(samp)
    E = np.full(n, CAP0)
    miss = 0
    samples = [x[0] for x in samp]
    ends = np.array([l["e"] for l in legs]); pnls = np.array([l["pnl"] for l in legs])
    order = np.argsort(ends); ends_s = ends[order]; cum = np.concatenate([[0.0], np.cumsum(pnls[order])])
    for i, m in enumerate(samples):
        k = np.searchsorted(ends_s, m, side="right")
        E[i] += cum[k]
    uday = [x[1] for x in samp]
    utab = [tabs[x[2]] for x in samp]
    for l in legs:
        sgn = -1.0 if l["side"].upper().startswith("SELL") else 1.0
        t = tick(l["sym"])
        # ngay i: open neu s <= m_i < e
        i0 = np.searchsorted(samples, l["s"], side="left")
        i1 = np.searchsorted(samples, l["e"], side="left")
        for i in range(i0, i1):
            c = utab[i].get((t, uday[i]))
            if c is None:
                miss += 1
                continue
            E[i] += sgn * l["q"] * (c - l["entry"])
    return E, miss


def dd_series(E, peak0):
    pk = np.maximum.accumulate(np.concatenate([[peak0], E]))[1:]
    return float(np.min(E / pk - 1.0) * 100.0)


def metrics(E):
    yrs = len(DAYS) / 365.25
    cagr = ((E[-1] / CAP0) ** (1.0 / yrs) - 1.0) * 100.0
    mdd = dd_series(E, CAP0)
    out = dict(cagr=cagr, maxdd=mdd, calmar=cagr / abs(mdd) if mdd < 0 else float("inf"), e_end=float(E[-1]))
    per = {}
    for p, (a, b) in PERIODS.items():
        ia, ib = DAYS.index(a), DAYS.index(b)
        e0 = CAP0 if ia == 0 else float(E[ia - 1])
        seg = E[ia:ib + 1]
        ret = seg[-1] / e0 - 1.0
        nd = ib - ia + 1
        c1 = ((1 + ret) ** (365.25 / nd) - 1) * 100.0
        c2 = ((1 + ret) ** (1.0 / (0.5 if p.endswith("H") or "H" in p else 1.0)) - 1) * 100.0
        dd = dd_series(seg, e0)
        per[p] = dict(ret=ret * 100, cagr_d=c1, cagr_y=c2, dd=dd, calmar=c1 / abs(dd) if dd < 0 else float("inf"),
                      calmar_y=c2 / abs(dd) if dd < 0 else float("inf"), e0=e0, e1=float(seg[-1]))
    out["per"] = per
    q = {}
    for y in (2021, 2022, 2023, 2024):
        for qi in range(1, 5):
            a = date(y, 3 * qi - 2, 1)
            b = (date(y, 3 * qi + 1, 1) if qi < 4 else date(y + 1, 1, 1)) - timedelta(1)
            if a < D0 or b > D1:
                continue
            ia, ib = DAYS.index(a), DAYS.index(b)
            e0 = CAP0 if ia == 0 else float(E[ia - 1])
            seg = E[ia:ib + 1]
            q["%dQ%d" % (y, qi)] = dict(ret=(seg[-1] / e0 - 1) * 100, dd=dd_series(seg, e0))
    out["q"] = q
    return out


SIM0_MIN = int((D0 - EPOCH).days * 1440)
C_MIN = CUT_UTC_MIN
YB_MIN = {y: int((date(y + 1, 1, 1) - EPOCH).days * 1440) - TZ for y in (2021, 2022, 2023)}
P_MIN = {"2021H2": (SIM0_MIN, YB_MIN[2021]), "2022": (YB_MIN[2021], YB_MIN[2022]), "2023": (YB_MIN[2022], YB_MIN[2023]), "2024H1": (YB_MIN[2023], C_MIN)}


def metrics_utc(Eu, Ei):
    """Quy uoc score_p1/score_wt (doc tu docstring): diem ngay = phut cuoi ngay UTC (ngay cuoi = phut cuoi < C);
    moc ky = cuoi nam +07 (equity tai 23:59 +07 31/12 = Ei); dd ky tren diem ngay UTC thuoc [pa,pb), dinh tu e0."""
    yrs_a = (C_MIN - SIM0_MIN) / 1440.0 / 365.25
    cagr = ((Eu[-1] / CAP0) ** (1.0 / yrs_a) - 1.0) * 100.0
    cagr_1096 = ((Eu[-1] / CAP0) ** (365.25 / 1096) - 1.0) * 100.0
    mdd = dd_series(Eu, CAP0)
    out = dict(cagr=cagr, cagr_1096=cagr_1096, maxdd=mdd, calmar=cagr / abs(mdd) if mdd < 0 else float("inf"), e_end=float(Eu[-1]))
    mins = np.array([x[0] for x in SAMP_UTC])
    ye = {y: float(Ei[DAYS.index(date(y, 12, 31))]) for y in (2021, 2022, 2023)}
    per = {}
    prev = {"2021H2": None, "2022": 2021, "2023": 2022, "2024H1": 2023}
    for p, (pa, pb) in P_MIN.items():
        e0 = CAP0 if prev[p] is None else ye[prev[p]]
        e1 = float(Eu[-1]) if p == "2024H1" else ye[int(p[:4])]
        k = (mins >= pa) & (mins < pb)
        dd = dd_series(Eu[k], e0)
        days = (pb - pa) / 1440.0
        cg = ((e1 / e0) ** (365.25 / days) - 1.0) * 100.0
        per[p] = dict(ret=(e1 / e0 - 1) * 100, cagr=cg, dd=dd, calmar=cg / abs(dd) if dd < 0 else float("inf"), e0=e0, e1=e1, days=days)
    out["per"] = per
    return out


def boot(x, nrep=20000, seed=20261206):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    bm = x[rng.integers(0, len(x), size=(nrep, len(x)))].mean(axis=1)
    return float(np.percentile(bm, 5)), float(np.percentile(bm, 95)), float(np.mean(bm <= 0))


def main():
    res = dict(checks={}, runs={})
    # ---- cell checks
    ck = res["checks"]
    base_ov = {}
    for s in SEEDS:
        rb = json.load(open(os.path.join(OUT, "tsx-x14-%s" % s, "result.json")))
        base_ov[s] = {k: v for k, v in rb["overrides"].items()}
        ck["base_%s" % s] = dict(ok=rb.get("ok"), eq0=rb.get("equity_start"), jar=rb.get("jar_sha256", "")[:8], date_first=rb.get("date_first"))
    cells_ok = 0
    for arm, pre in ARMS.items():
        for s in SEEDS:
            tag = "%s-%s" % (pre, s)
            rj = json.load(open(os.path.join(OUT, tag, "result.json")))
            pj = json.load(open(os.path.join(W, "state", "pushed", tag + ".json")))
            ov = dict(rj["overrides"]); fl = ov.pop("SIM_WAVE_TAPER", None)
            c = dict(ok=rj.get("ok"), eq0=rj.get("equity_start"), date_first=rj.get("date_first"),
                     jar_sha_ok=rj.get("jar_sha256") == JAR_SHA, pushed_md5_ok=pj.get("jar_md5") == JAR_MD5,
                     pushed_sha_ok=pj.get("jar_sha256") == JAR_SHA, pushed_jar_ok=pj.get("jar_ok"),
                     flag_ok=fl == ARM_FLAG[arm], ov_same_as_base=ov == base_ov[s], arm_ok=pj.get("arm") == arm,
                     seed_ok=pj.get("seed") == s, smoke=pj.get("smoke"))
            c["all_ok"] = bool(c["ok"] and c["eq0"] == 35000 and c["jar_sha_ok"] and c["pushed_md5_ok"] and c["pushed_sha_ok"]
                               and c["pushed_jar_ok"] and c["flag_ok"] and c["ov_same_as_base"] and c["arm_ok"] and c["seed_ok"]
                               and c["smoke"] is False and c["date_first"] == "20210701")
            cells_ok += c["all_ok"]
            ck[tag] = c
    ck["cells_ok"] = cells_ok
    ck["jar_file_md5"] = md5f(os.path.join(W, "ds_sim-jar-wave-taper", "sim.jar"))
    ck["off_parity_md5"] = [md5f(os.path.join(OUT, "wtp-off-a1", "storage", "printDone.csv")),
                            md5f(os.path.join(OUT, "tsx-x14-a1", "storage", "printDone.csv"))]
    L.info("cells all_ok %d/24 jar file md5 %s off parity %s", cells_ok, ck["jar_file_md5"], ck["off_parity_md5"])
    for k, v in ck.items():
        if isinstance(v, dict) and not v.get("all_ok", True):
            L.warning("CELL FAIL %s %s", k, v)
    # ---- legs
    tags = ["tsx-x14-%s" % s for s in SEEDS] + ["%s-%s" % (p, s) for p in ARMS.values() for s in SEEDS]
    legs = {}
    syms = set(); start_need = {}
    for t in tags:
        lg, n_all, n_cross, qd = load_legs(t)
        legs[t] = lg
        lv = {}
        for l in lg:
            lv[l["level"]] = lv.get(l["level"], 0) + 1
        res["runs"][t] = dict(n_all=n_all, n_dev=len(lg), n_cross=n_cross, max_qdiff=qd,
                              max_start_utc=max(l["s"] for l in lg), levels=lv)
        L.info("%s: %d chan, DEV %d, qua C %d, max|margin/entry/q-1| %.2e", t, n_all, len(lg), n_cross, qd)
        for l in lg:
            tk = tick(l["sym"]); syms.add(tk)
            ts = l["s"] * 60000
            ym = datetime.utcfromtimestamp(ts / 1000).strftime("%Y-%m")
            start_need.setdefault(ym, set()).add((tk, ts))
    daily, dfull, startpx, max_ts = load_prices(syms, start_need)
    res["checks"]["max_price_ts_used"] = datetime.utcfromtimestamp(max_ts / 1000).isoformat()
    # map check: close 1m tai phut start vs entry
    bad = tot = nos = 0
    for t in tags:
        for l in legs[t]:
            k = (tick(l["sym"]), l["s"] * 60000)
            if k not in startpx:
                nos += 1; continue
            tot += 1
            if abs(startpx[k] / l["entry"] - 1) > 0.05:
                bad += 1
    res["checks"]["start_px"] = dict(n=tot, gt5pct=bad, no_px=nos)
    L.info("map gia start vs entry: n=%d lech>5%%=%d khong co gia=%d", tot, bad, nos)
    # ---- equity + metrics
    M = {}; MU = {}
    tabs = {"ict": daily, "full": dfull}
    for t in tags:
        E, miss = equity_daily(legs[t], tabs, SAMP_ICT)
        M[t] = metrics(E); M[t]["miss"] = miss
        Eu, missu = equity_daily(legs[t], tabs, SAMP_UTC)
        MU[t] = metrics_utc(Eu, E); MU[t]["miss"] = missu
        L.info("%s [UTC] CAGR %.3f (1096d %.3f) maxDD %.3f Calmar %.4f miss %d", t, MU[t]["cagr"], MU[t]["cagr_1096"], MU[t]["maxdd"], MU[t]["calmar"], missu)
        L.info("%s CAGR %.3f maxDD %.3f Calmar %.4f miss %d", t, M[t]["cagr"], M[t]["maxdd"], M[t]["calmar"], miss)
    # ---- anchor quy vs quarterly_x14_by_seed.csv (nen)
    ref = {}
    for r in csv.DictReader(open(QREF)):
        if r["phase"] == "DEV" and r["kind"] == "Q":
            ref[(r["seed"].lower(), r["period"])] = r
    anc = []
    for s in SEEDS:
        for qn, v in M["tsx-x14-%s" % s]["q"].items():
            r = ref.get((s, qn))
            if r:
                anc.append(dict(seed=s, q=qn, d_ret=v["ret"] - float(r["ret_mtm"]), d_dd=v["dd"] - float(r["dd_q"])))
    res["anchor"] = dict(n=len(anc), max_abs_dret=max(abs(a["d_ret"]) for a in anc), max_abs_ddd=max(abs(a["d_dd"]) for a in anc),
                         worst=sorted(anc, key=lambda a: -abs(a["d_ret"]) - abs(a["d_dd"]))[:6])
    L.info("ANCHOR quy nen vs csv: n=%d max|dret| %.2e pp max|ddd| %.2e pp", len(anc), res["anchor"]["max_abs_dret"], res["anchor"]["max_abs_ddd"])
    res["var_ict"] = gates(M, "calmar_y")
    res["var_utc"] = gates(MU, None)
    res["metrics_ict"] = {t: {k: M[t][k] for k in ("cagr", "maxdd", "calmar", "miss")} | {"per": M[t]["per"]} for t in tags}
    res["metrics_utc"] = {t: {k: MU[t][k] for k in ("cagr", "cagr_1096", "maxdd", "calmar", "miss", "e_end")} | {"per": MU[t]["per"]} for t in tags}
    json.dump(res, open("/tmp/m1205/a1wt/a1wt_out.json", "w"), indent=1, default=float)
    L.info("XONG")


def gates(M, alt):
    V = {}
    for arm, pre in ARMS.items():
        dC = [M["%s-%s" % (pre, s)]["calmar"] - M["tsx-x14-%s" % s]["calmar"] for s in SEEDS]
        dDD = [M["%s-%s" % (pre, s)]["maxdd"] - M["tsx-x14-%s" % s]["maxdd"] for s in SEEDS]
        rat = [M["%s-%s" % (pre, s)]["cagr"] / M["tsx-x14-%s" % s]["cagr"] for s in SEEDS]
        lo, hi, p = boot(dC)
        per = {}
        for pn in PERIODS:
            d1 = [M["%s-%s" % (pre, s)]["per"][pn]["calmar"] - M["tsx-x14-%s" % s]["per"][pn]["calmar"] for s in SEEDS]
            d2 = [M["%s-%s" % (pre, s)]["per"][pn][alt] - M["tsx-x14-%s" % s]["per"][pn][alt] for s in SEEDS] if alt else d1
            per[pn] = dict(dcal=d1, med=float(np.median(d1)), npos=int(sum(x > 0 for x in d1)), med_y=float(np.median(d2)),
                           med_dret=float(np.median([M["%s-%s" % (pre, s)]["per"][pn]["ret"] - M["tsx-x14-%s" % s]["per"][pn]["ret"] for s in SEEDS])),
                           med_ddd=float(np.median([M["%s-%s" % (pre, s)]["per"][pn]["dd"] - M["tsx-x14-%s" % s]["per"][pn]["dd"] for s in SEEDS])))
        V[arm] = dict(dcal=dC, npos=int(sum(x > 0 for x in dC)), med=float(np.median(dC)), mean=float(np.mean(dC)),
                      ci90=[lo, hi], p=p, ddd=dDD, med_ddd=float(np.median(dDD)), cagr_ratio=rat,
                      gc_med_seed_ratio=float(np.median(rat)),
                      med_cagr_var=float(np.median([M["%s-%s" % (pre, s)]["cagr"] for s in SEEDS])),
                      med_cagr_base=float(np.median([M["tsx-x14-%s" % s]["cagr"] for s in SEEDS])), per=per)
        V[arm]["gc_ratio_of_medians"] = V[arm]["med_cagr_var"] / V[arm]["med_cagr_base"]
    order = sorted(V, key=lambda a: V[a]["p"])
    stop = False
    for i, a in enumerate(order):
        thr = 0.10 / (3 - i)
        V[a]["holm_thr"] = thr
        V[a]["holm"] = (not stop) and V[a]["p"] <= thr
        if not V[a]["holm"]:
            stop = True
    for a, v in V.items():
        v["gate_a"] = bool(v["npos"] >= 7 and v["ci90"][0] > 0 and v["holm"])
        v["gate_b"] = bool(v["med_ddd"] >= 0)
        v["gate_c"] = bool(v["gc_med_seed_ratio"] >= 0.75)
        v["n_per_pos"] = int(sum(v["per"][p]["med"] > 0 for p in PERIODS))
        v["gate_d"] = bool(v["n_per_pos"] >= 3)
        v["PASS"] = v["gate_a"] and v["gate_b"] and v["gate_c"] and v["gate_d"]
        L.info("[%s] VAR %s PASS=%s a=%s(n_pos=%d med=%.4f ci90=[%.4f,%.4f] p=%.4f holm=%s) b=%s(med dDD %.3f) c=%s(gc_med_seed_ratio %.4f; medians %.2f/%.2f) d=%s(%d/4: %s)",
               "ict" if alt else "UTC", a, v["PASS"], v["gate_a"], v["npos"], v["med"], v["ci90"][0], v["ci90"][1], v["p"], v["holm"], v["gate_b"], v["med_ddd"],
               v["gate_c"], v["gc_med_seed_ratio"], v["med_cagr_var"], v["med_cagr_base"], v["gate_d"], v["n_per_pos"],
               {p: round(v["per"][p]["med"], 4) for p in PERIODS})
        lo2, hi2, p2 = boot(v["dcal"], nrep=2000, seed=20261205)
        v["ci90_2000_s20261205"] = [lo2, hi2, p2]
        L.info("   %s boot 2000/20261205: [%.4f, %.4f] p=%.4f; dCalmar seeds %s; per-ky npos %s", a, lo2, hi2, p2,
               [round(x, 4) for x in v["dcal"]], {p: v["per"][p]["npos"] for p in PERIODS})
    return V


if __name__ == "__main__":
    main()
