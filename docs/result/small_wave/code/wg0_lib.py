#!/usr/bin/env python3
"""wg0_lib.py -- WAVE_GATE P0 core offline gate (adapted copy).

Source: ~/claude_master/vz_e1_wt/research/analysis/gate_offline.py (commit 1750cfa0 lineage)
        and gate_skipfull_offline.py (U/full mask). Functions copied verbatim where possible:
        prep/load_pred/to_ms/load_pd/lock_mask/build/TopTree/mk_tree/hourly_q/run_g2/simlog/classify.
Adaptations (documented):
  - data hard-capped at CUT = 1719792000000 (2024-07-01 00:00 UTC) on read ("cat ngay khi doc").
  - bins: 16 folds from ~/predwf_map_s1a2_x1 + 2 folds (20210701,20211001) from ~/kaggle_sim/s3moc21
    (md5 match ~/wfo_ds_x1_2021/manifest.txt; ~/predwf_map_s1a2_x1_2021 no longer exists).
  - SEEDS tags = tsx-x14-{a1,s7,...} (K24+skipFull+X14 runs).
  - GATE-RATIO log: only quarters <= 2024Q2 are kept; later quarters are dropped at parse time.
"""
import gc
import hashlib
import json
import logging
import math
import os
import re
import resource
import sys

import numpy as np
import pandas as pd

log = logging.getLogger("wg0")

HOME = "/home/ubuntu"
WS = HOME + "/claude_master/w3/wave"
CACHE = WS + "/tmp/wg0_cand.npz"
DS = HOME + "/wfo_ds_x1_2021"
BINS16 = HOME + "/predwf_map_s1a2_x1"
BINS2 = HOME + "/kaggle_sim/s3moc21"
MAPF = HOME + "/selector_pred_out/symbol_map.csv"
OUTK = HOME + "/kaggle_sim/out/"

CUT = 1719792000000      # 2024-07-01 00:00 UTC -- dev data bound for P0
T0 = 1625072400000       # 2021-07-01 00:00 GMT+7
QMAX = 20242             # last DEV quarter key (y*10+q)

SEEDS = {
    "A1": dict(seed=42, pred=DS + "/pred.bin", tag="tsx-x14-a1"),
    "S7": dict(seed=7, pred=HOME + "/claude_master/1004/gabl/ds_SEED7/pred.bin", tag="tsx-x14-s7"),
    "S13": dict(seed=13, pred=HOME + "/claude_master/1004/gsb/pred_S13/pred.bin", tag="tsx-x14-s13"),
    "S21": dict(seed=21, pred=HOME + "/claude_master/1004/gsb/pred_S21/pred.bin", tag="tsx-x14-s21"),
    "S99": dict(seed=99, pred=HOME + "/claude_master/1004/gsb/pred_S99/pred.bin", tag="tsx-x14-s99"),
    "S123": dict(seed=123, pred=HOME + "/claude_master/1004/gsb/pred_S123/pred.bin", tag="tsx-x14-s123"),
    "S777": dict(seed=777, pred=HOME + "/claude_master/1004/gsb/pred_S777/pred.bin", tag="tsx-x14-s777"),
    "S2024": dict(seed=2024, pred=HOME + "/claude_master/1004/gsb/pred_S2024/pred.bin", tag="tsx-x14-s2024"),
}
VAL_ARMS = ("A1", "S21", "S777")

K = 24
K_CACHE = 48
DYN_MIN, SCORE_BASE, DYN_MULT = np.float32(0.26787), np.float32(0.15), np.float32(1.28760)
GS = np.float32(1.55)
PCT = np.float32(0.999950829)
BASE = np.float32(0.008)
H, D, M15 = 3600000, 86400000, 900000
TZ = 7 * H
YEARS = (2022, 2023, 2024)
REC = np.dtype([("ts", ">i8"), ("sym", ">i2"), ("p0", ">f4"), ("p1", ">f4"), ("p2", ">f4"), ("p3", ">f4")])
QUARTERS = [(2021, 3), (2021, 4), (2022, 1), (2022, 2), (2022, 3), (2022, 4),
            (2023, 1), (2023, 2), (2023, 3), (2023, 4), (2024, 1), (2024, 2)]


def rss():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20, 2)


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def tojs(o):
    if isinstance(o, dict):
        return {str(k): tojs(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [tojs(v) for v in o]
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else round(float(o), 6)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def disk_ok(tag):
    st = os.statvfs(HOME)
    free = st.f_bavail * st.f_frsize / 2 ** 20
    log.info("df %s: free %.0f MB", tag, free)
    if free < 10240:
        log.error("df < 10 GB -> DUNG")
        sys.exit(3)


def bin_paths():
    folds = ("20220101", "20220401", "20220701", "20221001", "20230101", "20230401",
             "20230701", "20231001", "20240101", "20240401")
    fs = [BINS2 + "/predict_wf_20210701.bin", BINS2 + "/predict_wf_20211001.bin"]
    fs += [BINS16 + "/predict_wf_%s.bin" % d for d in folds]
    return fs


def prep():
    """bins 15m (18 folds) -> top-48 sp asc per tick + market minute grid forward-filled, ts < CUT only."""
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    disk_ok("prep")
    fs = bin_paths()
    assert len(fs) == 12, len(fs)
    T, SP, SY, NC = [], [], [], []
    for f in fs:
        a = np.fromfile(f, dtype=REC)
        keep = a["ts"] < CUT
        a = a[keep]
        p0 = a["p0"].astype(np.float32)
        ok = ~np.isnan(p0)
        ts = a["ts"][ok].astype(np.int64)
        sc = (np.float32(1.0) - p0[ok]).astype(np.float32)
        sy = a["sym"][ok].astype(np.int16)
        o = np.lexsort((sc, ts))
        ts, sc, sy = ts[o], sc[o], sy[o]
        u, st = np.unique(ts, return_index=True)
        cnt = np.diff(np.append(st, len(ts)))
        grp = np.repeat(np.arange(len(u)), cnt)
        rk = np.arange(len(ts)) - st[grp]
        k = rk < K_CACHE
        M = np.full((len(u), K_CACHE), np.nan, np.float32)
        S = np.full((len(u), K_CACHE), -1, np.int16)
        M[grp[k], rk[k]] = sc[k]
        S[grp[k], rk[k]] = sy[k]
        T.append(u); SP.append(M); SY.append(S); NC.append(cnt)
        log.info("bins %s: rec %d (kept %d) moc %d ts_max %d", os.path.basename(f), len(a) / 1.0 if False else len(keep),
                 int(keep.sum()), len(u), int(u[-1]))
    T15 = np.concatenate(T)
    assert np.all(np.diff(T15) > 0)
    n = int(np.fromfile(DS + "/market.bin", dtype=">i4", count=1)[0])
    mk = np.fromfile(DS + "/market.bin", offset=4,
                     dtype=np.dtype([("ts", ">i8"), ("a", ">f4"), ("b", ">f4"), ("c", ">f4")]))
    assert len(mk) == n, (len(mk), n)
    mts = mk["ts"].astype(np.int64)
    fi = np.searchsorted(T15, mts, "right") - 1
    okf = (fi >= 0) & (mts - T15[np.maximum(fi, 0)] <= M15)
    sel = okf & (mts >= T0) & (mts < CUT)
    log.info("grid %d filled %d, kept(<CUT) %d", len(mts), int(okf.sum()), int(sel.sum()))
    disk_ok("truoc ghi cache")
    np.savez(CACHE, T15=T15, SP15=np.vstack(SP), SY15=np.vstack(SY), NC15=np.concatenate(NC),
             mts=mts[sel], fi=fi[sel].astype(np.int32),
             meta=np.array([int(sel.sum()), int(mts[sel].min()), int(mts[sel].max())], np.int64))
    log.info("cache %s ok, rss %.2f GB", CACHE, rss())


def load_pred(path):
    n = int(np.fromfile(path, dtype=">i4", count=1)[0])
    a = np.fromfile(path, offset=4, dtype=np.dtype([("ts", ">i8"), ("p15", ">f4"), ("r4", ">f4")]))
    assert len(a) == n
    ts = a["ts"].astype(np.int64)
    assert np.all(np.diff(ts) > 0)
    keep = ts < CUT
    assert keep.any()
    return ts[keep], a["p15"].astype(np.float32)[keep]


def to_ms(col):
    t = pd.to_datetime(col.astype(str).str.strip(), format="%Y%m%d %H:%M", errors="coerce")
    v = t.values.astype("datetime64[ms]").astype(np.int64) - TZ
    return np.where(t.isna().to_numpy(), np.int64(CUT), v)


def load_pd(tag, s2id):
    """printDone: chunk-read, keep start < CUT only (later rows never stored)."""
    f = OUTK + tag + "/storage/printDone.csv"
    parts = []
    for ch in pd.read_csv(f, on_bad_lines="skip", chunksize=200000):
        ch.columns = [c.strip() for c in ch.columns]
        ch = ch[ch["sym"].notna()].copy()
        ch["sym"] = ch["sym"].astype(str).str.strip()
        ch["level"] = ch["level"].astype(str).str.strip()
        ch["s_ms"] = to_ms(ch["start"])
        ch = ch[ch["s_ms"] < CUT]
        if len(ch):
            parts.append(ch)
    d = pd.concat(parts, ignore_index=True)
    d["e_ms"] = np.minimum(to_ms(d["end"]), CUT)
    d["sid"] = d["sym"].map(s2id)
    for c in ("symbolPred", "pred15m", "profit", "pnl", "margin"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.reset_index(drop=True), md5f(f)


def lock_mask(ts, SY, d):
    L = np.zeros(SY.shape, bool)
    for sid, s, e, lv in zip(d["sid"].tolist(), d["s_ms"].tolist(), d["e_ms"].tolist(), d["level"].tolist()):
        if sid is None or (isinstance(sid, float) and math.isnan(sid)):
            continue
        a = int(np.searchsorted(ts, s, "right" if lv == "PREDICT_SYMBOL_TRADE" else "left"))
        b = int(np.searchsorted(ts, e, "left"))
        if b > a:
            L[a:b] |= SY[a:b] == int(sid)
    return L


def build(arm, B, s2id):
    pts, p15 = load_pred(SEEDS[arm]["pred"])
    mts, fi = B["mts"], B["fi"]
    j = np.minimum(np.searchsorted(pts, mts), len(pts) - 1)
    has = pts[j] == mts
    ts = mts[has]
    p = p15[j[has]]
    f = fi[has]
    SP = B["SP15"][f][:, :K]
    SY = B["SY15"][f][:, :K]
    d, pmd5 = load_pd(SEEDS[arm]["tag"], s2id)
    lock = lock_mask(ts, SY, d)
    valid = ~np.isnan(SP) & ~lock & np.isfinite(p)[:, None]
    loc = pd.to_datetime(ts + TZ, unit="ms")
    yr = loc.year.to_numpy()
    yq = (loc.year * 10 + loc.quarter).to_numpy()
    log.info("%s: phut ung vien %d (khong p15 %d), o hop le %d, khoa %d, rss %.2f GB", arm, len(ts),
             int((~has).sum()), int(valid.sum()), int(lock.sum()), rss())
    return dict(ts=ts, p15=p, SP=SP, SY=SY, valid=valid, lock=lock, d=d, pd_md5=pmd5,
                pred_md5=md5f(SEEDS[arm]["pred"]), yr=yr, yq=yq)


class TopTree:
    def __init__(self, hidx, vals, nH, J):
        size = 1
        while size < nH:
            size *= 2
        self.size, self.J = size, J
        T = np.full((2 * size, J), -np.inf, np.float32)
        cnt = np.bincount(hidx, minlength=nH)
        st = np.concatenate([[0], np.cumsum(cnt)])
        for h in np.nonzero(cnt)[0].tolist():
            x = vals[st[h]:st[h + 1]]
            if len(x) > J:
                x = np.partition(x, len(x) - J)[len(x) - J:]
            T[size + h, :len(x)] = x
        lv = size
        while lv > 1:
            ch = T[lv:2 * lv].reshape(lv // 2, 2 * J)
            T[lv // 2:lv] = np.partition(ch, J, axis=1)[:, J:]
            lv //= 2
        self.T = T
        self.cum = st

    def kth(self, lo, hi, j):
        assert j < self.J, (j, self.J)
        parts = []
        l, r = lo + self.size, hi + self.size
        while l < r:
            if l & 1:
                parts.append(self.T[l])
                l += 1
            if r & 1:
                r -= 1
                parts.append(self.T[r])
            l >>= 1
            r >>= 1
        x = np.concatenate(parts)
        return x[np.argpartition(-x, j)[j]]


def mk_tree(vals, hours, J):
    qh = np.unique(hours)
    h0 = int(qh[0])
    return TopTree((hours - h0).astype(np.int64), vals, int(qh[-1]) - h0 + 1, J), qh, h0


def hourly_q(vals, hours, first_ts, days, pct, J, ctx=None):
    tree, qh, h0 = ctx if ctx is not None else mk_tree(vals, hours, J)
    W = days * 24
    q = np.full(len(qh), np.nan, np.float32)
    jmax = 0
    for i, hh in enumerate(qh.tolist()):
        if hh * H - first_ts < 7 * D:
            continue
        hi = hh - h0
        lo = max(0, hi - W)
        m = int(tree.cum[hi] - tree.cum[lo])
        if m == 0:
            continue
        k = min(m - 1, max(0, int(math.floor(pct * (m - 1)))))
        jj = m - 1 - k
        jmax = max(jmax, jj)
        q[i] = tree.kth(lo, hi, jj)
    return q, qh, jmax


def run_g2(C, days=90, pct=PCT, J=256, full=None):
    ts, p, SP, valid = C["ts"], C["p15"], C["SP"], C["valid"]
    fac = np.maximum(DYN_MIN, (SP / SCORE_BASE) * DYN_MULT)
    r = p[:, None] / (fac * GS)
    sel = valid if full is None else (valid & ~full[:, None])
    rows, cols = np.nonzero(sel)
    vals = r[rows, cols]
    hv = (ts // H)[rows]
    first = int(ts[rows[0]])
    q, qh, jmax = hourly_q(vals, hv, first, days, float(pct), J)
    del vals, hv, rows, cols
    warm_h = np.isnan(q)
    qq = np.where(warm_h, BASE, q).astype(np.float32)
    idx = np.clip(np.searchsorted(qh, ts // H), 0, len(qh) - 1)
    qm = qq[idx]
    thr = (qm[:, None] * fac) * GS
    would = ~np.isnan(SP) & ~(p[:, None] < thr)
    P = valid & would
    if full is not None:
        P &= ~full[:, None]
    Hw = C["lock"] & would
    log.info("G2 days=%d full=%s: pass %d, jmax %d/%d, gio warm %d, rss %.2f GB", days, full is not None,
             int(P.sum()), jmax, J, int(warm_h.sum()), rss())
    return dict(P=P, Hw=Hw, r=r, warm=warm_h[idx], qm=qm, jmax=jmax, fac=fac)


RXU = re.compile(r"Update (\d{8} \d\d:\d\d) => b:\s*(-?\d+).*?unP:\s*(-?\d+)")


def loc_ms(s):
    return int(pd.Timestamp(s).value // 10 ** 6) - TZ


def equity_snap(tag):
    rows = []
    f = OUTK + tag + "/logs/sim.out"
    with open(f, errors="ignore") as fh:
        for ln in fh:
            m = RXU.search(ln)
            if m:
                rows.append((m.group(1), int(m.group(2)) + int(m.group(3))))
    e = pd.DataFrame(rows, columns=["d", "eq"]).drop_duplicates("d", keep="last")
    t = pd.to_datetime(e["d"], format="%Y%m%d %H:%M").values.astype("datetime64[ms]").astype(np.int64) - TZ
    o = np.argsort(t, kind="mergesort")
    t, v = t[o], e["eq"].to_numpy(float)[o]
    keep = t < CUT
    return t[keep], v[keep]


def full_mask(C, tag, umax=0.60, cap0=35000.0):
    """skipFull: full <=> equity<=0 or margin_open/equity >= U_MAX (0.60), copied from gate_skipfull_offline.py."""
    d = C["d"]
    mg = np.nan_to_num(d["margin"].to_numpy(float), nan=0.0)
    s = d["s_ms"].to_numpy(np.int64)
    e = d["e_ms"].to_numpy(np.int64)
    ts = C["ts"]
    os_, oe = np.argsort(s, kind="mergesort"), np.argsort(e, kind="mergesort")
    cs = np.concatenate([[0.0], np.cumsum(mg[os_])])
    ce = np.concatenate([[0.0], np.cumsum(mg[oe])])
    mopen = cs[np.searchsorted(s[os_], ts, "right")] - ce[np.searchsorted(e[oe], ts, "right")]
    et, ev = equity_snap(tag)
    j = np.searchsorted(et, ts, "right") - 1
    eq = np.where(j >= 0, ev[np.maximum(j, 0)], cap0)
    U = np.where(eq > 0, mopen / np.where(eq > 0, eq, 1.0), np.inf)
    return (eq <= 0) | (U >= umax), U


def simlog(tag):
    with open(OUTK + tag + "/logs/full.log", errors="ignore") as f:
        txt = f.read()
    line = re.search(r"GATE-RATIO on [^\n]*", txt).group(0)
    qs = {}
    for y, qq, p_, s_ in re.findall(r"(\d{4})Q(\d):(\d+)/(\d+)", line):
        key = int(y) * 10 + int(qq)
        if key <= QMAX:            # drop >= 2024Q3 immediately
            qs[key] = (int(p_), int(s_))
    tot = re.search(r"seen=(\d+) pass=(\d+)", line)
    return dict(seen=int(tot.group(1)), pass_=int(tot.group(2)), q=qs)


def qkey_year(q):
    return q // 10


def quarter_keys(ts_loc):
    return (ts_loc.year * 10 + ts_loc.quarter)


def s2id_map():
    mp = pd.read_csv(MAPF)
    return dict(zip(mp.symbol.astype(str).str.replace("USDT$", "", regex=True), mp.symId.astype(int)))


def load_cache():
    return dict(np.load(CACHE))
