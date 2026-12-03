#!/usr/bin/env python3
"""em0_fetch.py -- EM0.2 tai aggTrades daily + kline 1m monthly tu data.binance.vision (KHONG REST),
kiem sha256 voi .CHECKSUM, cat cua so roi XOA zip ngay. Chi data.binance.vision. 4 luong.
Output: out/agg/<sym>_<ngay>.npz (t,p,q,is_buyer_maker + close_t,close_p,close_eid),
        out/kl/<sym>_<thang>.npz (t,quote_volume,taker_buy_quote_volume,close),
        out/fetch_status.json (+ out/fetch_<kind>.jsonl), resume duoc.
Usage: em0_fetch.py agg|kl [workers]
"""
import hashlib
import json
import logging
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402

log = logging.getLogger("em0_fetch")
BASE = "https://data.binance.vision/data/futures/um"
TMP = C.W + "/tmp"
CHUNK = 2_000_000


def df_m_free():
    s = os.statvfs("/")
    return s.f_bavail * s.f_frsize / (1 << 20)


def get(url, dst=None, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                if dst is None:
                    return r.read()
                with open(dst, "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
                return dst
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            log.warning("HTTP %s %s (lan %d)", e.code, url, k + 1)
        except Exception as e:  # noqa: BLE001
            log.warning("loi %s %s (lan %d)", type(e).__name__, url, k + 1)
        time.sleep(5 * (k + 1))
    raise RuntimeError("tai that bai: " + url)


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch_zip(url, tag):
    dst = TMP + "/" + tag + ".zip"
    if get(url, dst) is None:
        return None, None, 0
    zb = os.path.getsize(dst)
    ck = get(url + ".CHECKSUM")
    ok = None
    if ck is not None:
        ok = ck.decode().split()[0].strip().lower() == sha256f(dst)
    return dst, ok, zb


def iter_csv(zp, usecols, names):
    with zipfile.ZipFile(zp) as z:
        nm = z.namelist()[0]
        with z.open(nm) as f:
            first = f.readline().decode().strip()
        hdr = 0 if (first and not first[0].isdigit()) else None
        with z.open(nm) as f:
            for ch in pd.read_csv(f, header=hdr, usecols=usecols, chunksize=CHUNK):
                ch.columns = names
                yield ch


def fix_ms(t):
    t = np.asarray(t, np.int64)
    return np.where(t > 10 ** 14, t // 1000, t)


def merge_iv(iv):
    iv = sorted(iv)
    out = [list(iv[0])]
    for a, b in iv[1:]:
        if a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def build_jobs(kind):
    ev = pd.read_parquet(C.OUT + "/events.parquet")
    jobs = {}
    for e in ev.itertuples():
        sym, s, eid = e.sym, int(e.s_ms), int(e.eid)
        if kind == "agg":
            tc = s + C.MN               # close_M = print cuoi < tc
            b = s + 150 * C.S
            dc = pd.Timestamp(tc - 1, unit="ms").strftime("%Y-%m-%d")
            de = pd.Timestamp(b, unit="ms").strftime("%Y-%m-%d")
            for day in {dc, de}:
                d0 = int(pd.Timestamp(day + " 00:00:00").tz_localize("UTC").timestamp() * 1000)
                d1 = d0 + C.D - 1
                a0 = max(s + C.MN, d0)
                b0 = min(b, d1)
                rec = jobs.setdefault((sym, day), dict(iv=[], close=[]))
                if a0 <= b0:
                    rec["iv"].append((a0, b0))
                if day == dc:
                    rec["close"].append((eid, s, tc))
        else:
            a, b = s - 7 * C.D - 15 * C.MN, s
            for m in pd.period_range(pd.Timestamp(a, unit="ms"), pd.Timestamp(b, unit="ms"), freq="M"):
                m0 = int(pd.Timestamp(m.start_time).tz_localize("UTC").timestamp() * 1000)
                m1 = int(pd.Timestamp((m + 1).start_time).tz_localize("UTC").timestamp() * 1000) - 1
                rec = jobs.setdefault((sym, str(m)), dict(iv=[]))
                rec["iv"].append((max(a, m0), min(b, m1)))
    out = []
    for (sym, tag), rec in sorted(jobs.items()):
        out.append(dict(sym=sym, tag=tag, iv=merge_iv(rec["iv"]), close=rec.get("close", [])))
    return out


def job_agg(j):
    sym, day, iv, close = j["sym"], j["tag"], j["iv"], j["close"]
    tag = "%s_%s" % (sym, day)
    out = C.OUT + "/agg/" + tag + ".npz"
    if os.path.exists(out):
        return dict(kind="agg", tag=tag, st="cached")
    url = "%s/daily/aggTrades/%sUSDT/%sUSDT-aggTrades-%s.zip" % (BASE, sym, sym, day)
    zp, ok, zb = fetch_zip(url, tag)
    if zp is None:
        return dict(kind="agg", tag=tag, st="missing")
    T, P, Q, M, n = [], [], [], [], 0
    ctv = {eid: (None, np.nan) for eid, s, tc in close}
    ncs = {eid: (s, tc) for eid, s, tc in close}
    try:
        for ch in iter_csv(zp, [1, 2, 5, 6], ["p", "q", "t", "m"]):
            n += len(ch)
            t = fix_ms(ch["t"].to_numpy())
            m = np.zeros(len(t), bool)
            for a, b in iv:
                m |= (t >= a) & (t <= b)
            if m.any():
                T.append(t[m])
                P.append(ch["p"].to_numpy(np.float64)[m])
                Q.append(ch["q"].to_numpy(np.float64)[m])
                M.append(ch["m"].astype(str).str.strip().str.lower().eq("true").to_numpy()[m])
            # close_M: print cuoi cung < s+60s (trong ngay nay)
            if close:
                for eid, s, tc in close:
                    sel = (t < tc)  # dung theo prereg: print cuoi truoc s+60s, khong chan duoi s
                    if sel.any():
                        k = int(np.flatnonzero(sel)[-1])
                        cur = ctv[eid]
                        if cur[0] is None or t[k] > cur[0]:
                            ctv[eid] = (int(t[k]), float(ch["p"].to_numpy(np.float64)[k]))
    finally:
        os.remove(zp)
    cat = (lambda x, dt: np.concatenate(x) if x else np.zeros(0, dt))
    t, p, q, m = cat(T, np.int64), cat(P, np.float64), cat(Q, np.float64), cat(M, bool)
    o = np.argsort(t, kind="stable")
    ce = np.array([eid for eid, s, tc in close], np.int64) if close else np.zeros(0, np.int64)
    ct = np.array([ctv[e][0] if ctv[e][0] is not None else -1 for e in ce], np.int64)
    cp = np.array([ctv[e][1] for e in ce], np.float64)
    assert C.assert_market_ts(t)
    np.savez_compressed(out, t=t[o], p=p[o], q=q[o], m=m[o], close_eid=ce, close_t=ct, close_p=cp)
    return dict(kind="agg", tag=tag, st="ok", sha_ok=ok, rows=n, kept=int(len(t)), zip_bytes=zb,
                n_close=int((ct >= 0).sum()), n_close_ev=len(ce))


def job_kl(j):
    sym, mon, iv = j["sym"], j["tag"], j["iv"]
    tag = "%s_%s" % (sym, mon)
    out = C.OUT + "/kl/" + tag + ".npz"
    if os.path.exists(out):
        return dict(kind="kl", tag=tag, st="cached")
    url = "%s/monthly/klines/%sUSDT/1m/%sUSDT-1m-%s.zip" % (BASE, sym, sym, mon)
    zp, ok, zb = fetch_zip(url, tag)
    if zp is None:
        return dict(kind="kl", tag=tag, st="missing")
    try:
        ch = pd.concat(list(iter_csv(zp, [0, 4, 7, 10], ["t", "c", "v", "tbq"])), ignore_index=True)
    finally:
        os.remove(zp)
    t = fix_ms(ch["t"].to_numpy())
    keep = np.zeros(len(t), bool)
    for a, b in iv:
        keep |= (t >= a) & (t <= b)
    t2 = t[keep]
    X = ch[["c", "v", "tbq"]].to_numpy(np.float64)[keep]
    o = np.argsort(t2, kind="stable")
    assert C.assert_market_ts(t2)
    np.savez_compressed(out, t=t2[o], c=X[o, 0], q=X[o, 1], tbq=X[o, 2])
    return dict(kind="kl", tag=tag, st="ok", sha_ok=ok, rows=int(len(ch)), kept=int(keep.sum()), zip_bytes=zb)


def main():
    kind = sys.argv[1]
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    os.makedirs(TMP, exist_ok=True)
    free = df_m_free()
    assert free >= 10 * 1024, "dia con %.0f MB < 10 GB" % free
    jobs = build_jobs(kind)
    fn = job_agg if kind == "agg" else job_kl
    log.info("%s: %d job, %d luong, dia %.0f MB", kind, len(jobs), nw, free)
    t0, res = time.time(), []
    jl = C.OUT + "/fetch_%s.jsonl" % kind
    with ThreadPoolExecutor(nw) as ex, open(jl, "w") as fo:
        for i, r in enumerate(ex.map(fn, jobs)):
            res.append(r)
            fo.write(json.dumps(r) + "\n")
            if i % 100 == 0:
                log.info("%s %d/%d %.0fs %s", kind, i, len(jobs), time.time() - t0, json.dumps(r))
    st = pd.Series([r["st"] for r in res]).value_counts().to_dict()
    bad_sha = [r["tag"] for r in res if r.get("sha_ok") is False]
    no_sha = [r["tag"] for r in res if r["st"] == "ok" and r.get("sha_ok") is None]
    missing = [r["tag"] for r in res if r["st"] == "missing"]
    tot_bytes = int(sum(r.get("zip_bytes", 0) for r in res))
    summ = dict(kind=kind, n=len(jobs), st=st, bad_sha=bad_sha, n_no_sha=len(no_sha),
                n_missing=len(missing), missing=missing, downloaded_bytes=tot_bytes,
                secs=time.time() - t0, n_close=int(sum(r.get("n_close", 0) for r in res)))
    with open(C.OUT + "/fetch_%s_summary.json" % kind, "w") as f:
        json.dump(summ, f, indent=1)
    # fetch_status.json gop
    sp = C.OUT + "/fetch_status.json"
    old = json.load(open(sp)) if os.path.exists(sp) else {}
    old[kind] = summ
    with open(sp, "w") as f:
        json.dump(old, f, indent=1)
    log.info("XONG %s: %s bad_sha %d no_sha %d missing %d bytes %.2f GB %.0fs", kind, st, len(bad_sha),
             len(no_sha), len(missing), tot_bytes / 1e9, summ["secs"])


if __name__ == "__main__":
    main()
