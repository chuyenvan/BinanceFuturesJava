#!/usr/bin/env python3
"""sw0_ohlc.py -- read-only OHLC 1m from Aerospike Oracle 127.0.0.1:3222 ns=test set kline_1m_opt.

Key = YYYYMMDD-HHMM in GMT+7 (bar START); bin data = Snappy(protobuf) -> aprobe.parse_map
-> {SYMBOL: (open, high, low, close, volume)}. Everything clipped to ts < CUT.
This module never writes to Aerospike (only client.get).
"""
import datetime as dt
import json
import logging
import os
import sys

import numpy as np

sys.path.insert(0, "/home/ubuntu/claude_master/gst1030/wt/research/analysis")
import aerospike  # noqa: E402
import snappy  # noqa: E402
from aprobe import parse_map  # noqa: E402

WS = "/home/ubuntu/claude_master/w3/swave"
OHLC = WS + "/tmp/ohlc"
FUND = WS + "/tmp/funding"
CUT = 1719792000000
M = 60000
TZ = 7 * 3600000
UD = dt.timezone.utc

log = logging.getLogger("sw0.ohlc")
_client = None


def client():
    global _client
    if _client is None:
        _client = aerospike.client({"hosts": [("127.0.0.1", 3222)],
                                    "policies": {"timeout": 20000, "max_conns_per_node": 4}})
    return _client


def month_bounds(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    a = int(dt.datetime(y, m, 1, tzinfo=UD).timestamp() * 1000)
    if m == 12:
        b = int(dt.datetime(y + 1, 1, 1, tzinfo=UD).timestamp() * 1000)
    else:
        b = int(dt.datetime(y, m + 1, 1, tzinfo=UD).timestamp() * 1000)
    return a, min(b, CUT)


def ym_of(t):
    return dt.datetime.utcfromtimestamp(t / 1000).strftime("%Y-%m")


def key_of(t):
    return dt.datetime.utcfromtimestamp((t + TZ) / 1000).strftime("%Y%m%d-%H%M")


def month_path(ym):
    return OHLC + "/%s.npz" % ym


def fetch_month(ym, bases, force=False):
    """Fetch all needed base symbols for one UTC month; cache to tmp/ohlc/<ym>.npz."""
    p = month_path(ym)
    if os.path.exists(p) and not force:
        return p
    os.makedirs(OHLC, exist_ok=True)
    a, b = month_bounds(ym)
    if b <= a:
        return None
    mins = np.arange(a, b, M, dtype=np.int64)
    assert mins.max() < CUT
    bases = sorted(set(bases))
    ex = [s + "USDT" for s in bases]
    ex2i = {s: i for i, s in enumerate(ex)}
    ns, nm = len(ex), len(mins)
    O = np.full((ns, nm), np.nan, np.float32)
    H = np.full((ns, nm), np.nan, np.float32)
    L = np.full((ns, nm), np.nan, np.float32)
    C = np.full((ns, nm), np.nan, np.float32)
    c = client()
    got = 0
    miss_key = 0
    for j, t in enumerate(mins):
        try:
            r = c.get(("test", "kline_1m_opt", key_of(int(t))))
        except aerospike.exception.RecordNotFound:
            miss_key += 1
            continue
        if r is None:
            miss_key += 1
            continue
        m = parse_map(snappy.decompress(r[2]["data"]))
        for s, i in ex2i.items():
            v = m.get(s)
            if v is not None:
                O[i, j], H[i, j], L[i, j], C[i, j] = v[0], v[1], v[2], v[3]
                got += 1
    np.savez(p, ts=mins, bases=np.array(bases), O=O, H=H, L=L, C=C)
    log.info("fetch_month %s: syms %d minutes %d obs %d miss_key %d -> %.1f MB", ym, ns, nm, got,
             miss_key, os.path.getsize(p) / 2 ** 20)
    return p


import collections
_MC = collections.OrderedDict()
_FUNDC = {}


def load_month(ym):
    if ym in _MC:
        _MC.move_to_end(ym)
        return _MC[ym]
    p = month_path(ym)
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=False)
    d = dict(ts=z["ts"].astype(np.int64), bases=[str(x) for x in z["bases"]],
             O=z["O"], H=z["H"], L=z["L"], C=z["C"],
             i={str(x): i for i, x in enumerate(z["bases"])})
    _MC[ym] = d
    while len(_MC) > 4:
        _MC.popitem(last=False)
    return d


def bars(sym, t0, t1):
    """Contiguous observed bars for base symbol in [t0, t1) from monthly caches (NaN minutes dropped).
    Returns dict ts,o,h,l,c or None."""
    ts = []
    oo = []
    hh = []
    ll = []
    cc = []
    ym = ym_of(t0)
    y_end = ym_of(t1)
    seen = set()
    while True:
        d = load_month(ym)
        if d is not None and sym in d["i"]:
            i = d["i"][sym]
            m = d["ts"]
            sel = (m >= t0) & (m < t1) & np.isfinite(d["C"][i])
            if sel.any():
                ts.append(m[sel])
                oo.append(d["O"][i][sel])
                hh.append(d["H"][i][sel])
                ll.append(d["L"][i][sel])
                cc.append(d["C"][i][sel])
        seen.add(ym)
        if ym == y_end:
            break
        y, mo = int(ym[:4]), int(ym[5:7])
        mo += 1
        if mo == 13:
            y, mo = y + 1, 1
        ym = "%04d-%02d" % (y, mo)
        if ym in seen:
            break
    if not ts:
        return None
    t = np.concatenate(ts)
    o = np.concatenate(oo)
    h = np.concatenate(hh)
    l = np.concatenate(ll)
    c = np.concatenate(cc)
    o2 = np.argsort(t, kind="mergesort")
    return dict(ts=t[o2], o=o[o2], h=h[o2], l=l[o2], c=c[o2])


def fetch_funding(base):
    if base in _FUNDC:
        return _FUNDC[base]
    os.makedirs(FUND, exist_ok=True)
    p = FUND + "/%s.npz" % base
    if os.path.exists(p):
        z = np.load(p)
        v = (z["ts"].astype(np.int64), z["rate"].astype(np.float32))
        _FUNDC[base] = v
        return v
    try:
        r = client().get(("test", "funding_data", base + "USDT"))
        if r is None:
            return None
        b = r[2]["f_data"]
        try:
            b = snappy.decompress(b)
        except Exception:
            pass
        d = json.loads(b)
    except Exception:
        return None
    items = []
    for k, v in d.items():
        t = int(k)
        if t < CUT:
            items.append((t, float(v)))
    items.sort()
    if not items:
        return None
    ts = np.array([x[0] for x in items], np.int64)
    rate = np.array([x[1] for x in items], np.float32)
    np.savez(p, ts=ts, rate=rate)
    _FUNDC[base] = (ts, rate)
    return ts, rate


def ext_days_a1():
    """SIM_LOSER_TS_EXT_DAYS/HOURS of tsx-x14-a1 (same X14 config for every seed)."""
    import datetime as dt2
    days, hours = set(), 0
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
                    d0 = dt2.date(int(ab[0][:4]), int(ab[0][4:6]), int(ab[0][6:8])).toordinal()
                    d1 = dt2.date(int(ab[-1][:4]), int(ab[-1][4:6]), int(ab[-1][6:8])).toordinal()
                    e0 = dt2.date(1970, 1, 1).toordinal()
                    for d in range(d0, d1 + 1):
                        days.add(d - e0)
    return days, hours
