#!/usr/bin/env python3
"""SW_ENTRY_P0 - OHLC 1m (doc-only) tu Aerospike Oracle 127.0.0.1:3222 ns=test set kline_1m_opt (nguon da dung o SW0, parity
engine V2 200/200). Key = YYYYMMDD-HHMM GMT+7 (dau nen); bin data = Snappy(protobuf) -> aprobe.parse_map {SYM: (o,h,l,c,v)}.
Moi thu cat ts < C (2024-06-30 17:00 UTC). Cache WORK/ohlc/<ym>.npz (savez_compressed, chi sym can). Funding: set funding_data.
Module nay KHONG ghi Aerospike (chi client.get).
Chay: se_ohlc.py fetch   (doc WORK/need.json)"""
import collections
import datetime as dt
import json
import logging
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402

log = logging.getLogger("se_ohlc")
UD = dt.timezone.utc
_client = None


def client():
    global _client
    if _client is None:
        sys.path.insert(0, "/home/ubuntu/claude_master/gst1030/wt/research/analysis")
        import aerospike  # noqa
        _client = aerospike.client({"hosts": [("127.0.0.1", 3222)],
                                    "policies": {"timeout": 20000, "max_conns_per_node": 4}})
    return _client


def month_bounds(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    a = int(dt.datetime(y, m, 1, tzinfo=UD).timestamp() * 1000)
    b = int(dt.datetime(y + (m == 12), 1 if m == 12 else m + 1, 1, tzinfo=UD).timestamp() * 1000)
    return a, min(b, C.CUT)


def ym_of(t):
    return dt.datetime.utcfromtimestamp(t / 1000).strftime("%Y-%m")


def key_of(t):
    return dt.datetime.utcfromtimestamp((t + C.TZ) / 1000).strftime("%Y%m%d-%H%M")


def month_path(ym):
    return os.path.join(C.OHLC, "%s.npz" % ym)


def fetch_month(ym, bases):
    import aerospike
    import snappy
    sys.path.insert(0, "/home/ubuntu/claude_master/gst1030/wt/research/analysis")
    from aprobe import parse_map
    p = month_path(ym)
    if os.path.exists(p):
        return p
    os.makedirs(C.OHLC, exist_ok=True)
    a, b = month_bounds(ym)
    mins = np.arange(a, b, C.M, dtype=np.int64)
    assert mins.max() < C.CUT
    bases = sorted(set(bases))
    ex2i = {s + "USDT": i for i, s in enumerate(bases)}
    ns, nm = len(bases), len(mins)
    A = np.full((4, ns, nm), np.nan, np.float32)
    c = client()
    got = miss = 0
    for j, t in enumerate(mins):
        try:
            r = c.get(("test", "kline_1m_opt", key_of(int(t))))
        except aerospike.exception.RecordNotFound:
            miss += 1
            continue
        if r is None:
            miss += 1
            continue
        m = parse_map(snappy.decompress(r[2]["data"]))
        for s, i in ex2i.items():
            v = m.get(s)
            if v is not None:
                A[0, i, j], A[1, i, j], A[2, i, j], A[3, i, j] = v[0], v[1], v[2], v[3]
                got += 1
    tmp = p + ".part.npz"
    np.savez_compressed(tmp, ts=mins, bases=np.array(bases), O=A[0], H=A[1], L=A[2], Cl=A[3])
    os.replace(tmp, p)
    log.info("fetch %s: sym %d phut %d obs %d miss_key %d -> %.1f MB", ym, ns, nm, got, miss, os.path.getsize(p) / 2 ** 20)
    return p


_MC = collections.OrderedDict()


def load_month(ym):
    if ym in _MC:
        _MC.move_to_end(ym)
        return _MC[ym]
    p = month_path(ym)
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=False)
    d = dict(ts=z["ts"].astype(np.int64), O=z["O"], H=z["H"], L=z["L"], C=z["Cl"],
             i={str(x): i for i, x in enumerate(z["bases"])})
    _MC[ym] = d
    while len(_MC) > 3:
        _MC.popitem(last=False)
    return d


def bars(sym, t0, t1):
    """Nen quan sat lien tiep cua sym trong [t0, t1) (bo phut NaN). dict ts,o,h,l,c hoac None. t1 <= C."""
    t1 = min(t1, C.CUT)
    out = {k: [] for k in ("ts", "o", "h", "l", "c")}
    ym, yend = ym_of(t0), ym_of(t1 - 1)
    while True:
        d = load_month(ym)
        if d is not None and sym in d["i"]:
            i = d["i"][sym]
            m = d["ts"]
            sel = (m >= t0) & (m < t1) & np.isfinite(d["C"][i])
            if sel.any():
                out["ts"].append(m[sel])
                out["o"].append(d["O"][i][sel])
                out["h"].append(d["H"][i][sel])
                out["l"].append(d["L"][i][sel])
                out["c"].append(d["C"][i][sel])
        if ym == yend:
            break
        y, mo = int(ym[:4]), int(ym[5:7]) + 1
        if mo == 13:
            y, mo = y + 1, 1
        ym = "%04d-%02d" % (y, mo)
    if not out["ts"]:
        return None
    r = {k: np.concatenate(v) for k, v in out.items()}
    o = np.argsort(r["ts"], kind="mergesort")
    return {k: v[o] for k, v in r.items()}


_FC = {}


def funding(base):
    if base in _FC:
        return _FC[base]
    p = os.path.join(C.FUND, "%s.npz" % base)
    if os.path.exists(p):
        z = np.load(p)
        v = (z["ts"].astype(np.int64), z["rate"].astype(np.float32)) if len(z["ts"]) else None
        _FC[base] = v
        return v
    os.makedirs(C.FUND, exist_ok=True)
    import snappy
    items = []
    try:
        r = client().get(("test", "funding_data", base + "USDT"))
        if r is not None:
            b = r[2]["f_data"]
            try:
                b = snappy.decompress(b)
            except Exception:
                pass
            items = sorted((int(k), float(v)) for k, v in json.loads(b).items() if int(k) < C.CUT)
    except Exception as e:  # noqa
        log.warning("funding %s loi %s", base, e)
    ts = np.array([x[0] for x in items], np.int64)
    rate = np.array([x[1] for x in items], np.float32)
    np.savez(p, ts=ts, rate=rate)
    v = (ts, rate) if len(ts) else None
    _FC[base] = v
    return v


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    need = json.load(open(os.path.join(C.WORK, "need.json")))
    C.guard(log)
    for ym in sorted(need):
        fetch_month(ym, need[ym])
        C.guard(log)
    allsym = sorted({s for v in need.values() for s in v})
    nf = sum(1 for s in allsym if funding(s) is not None)
    log.info("funding: %d/%d sym co du lieu", nf, len(allsym))
    log.info("FETCH XONG, ohlc %.2f GB", C.du_gb(C.OHLC))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        main()
