#!/usr/bin/env python3
"""SLIP_MODEL_1206 buoc du lieu (PREREG_SLIP_MODEL_1206 @ 4423ee8e): lay nen 1m O/H/L/C/quote_volume tu Binance Vision.
- DEV: moi leg start < 2024-07-01 +07 cua 8 seed tsx-x14-*, 2 ung vien open_time {start-1', start} (UTC). Vision MONTHLY
  futures/um tai vao BO NHO, chi giu nen can (assert ts < C), thieu monthly -> daily dung ngay.
- Kiem cung nguon: so voi k2021 (O/H/L/C/qv) va res1109 kl (close).
- 62 fill pilot: nen open_time = barmin (UTC), Vision DAILY (ban cuc bo parity_v11w neu co, neu khong tai bo nho),
  fallback collect/liq kline1m (khong co qv -> volume*close, danh dau).
Khong in/ghi log dong du lieu nao co ngay; chi so tong hop. Usage: fetch_bars.py [--workers 8]
"""
import argparse
import io
import logging
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
sys.path.insert(0, REPO + "/research/wave_taper")
import score_wt as SW  # noqa: E402

log = logging.getLogger("slipm_fetch")
OUTD = "/home/ubuntu/claude_master/w3/slip_model_1206"
FILLS = REPO + "/docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv"
SEEDS = SW.SEEDS
BASE = "tsx-x14"
VM = "https://data.binance.vision/data/futures/um/monthly/klines/{s}/1m/{s}-1m-{ym}.zip"
VD = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{d}.zip"
LOCAL_D = "/home/ubuntu/claude_master/parity_v11w/vision/klines_1m/{d}/{s}.zip"
COLLECT = "/home/ubuntu/collect/liq/kline1m/{d}.csv.gz"
K2021 = "/home/ubuntu/claude_master/gvz/k2021/kline1m-{ym}.parquet"
KL = "/home/ubuntu/claude_master/res1109/r1_s1/kl/kline1m-{ym}.parquet"
C_UTC_MS = int(pd.Timestamp("2024-06-30 17:00").value // 10 ** 6)
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "count", "tbv", "tbq", "ignore"]


def fullsym(s):
    s = str(s).strip()
    return s if s.endswith("USDT") else s + "USDT"


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    raise RuntimeError("tai that bai sau %d lan: %s" % (tries, url.split("/")[-1]))


def parse_zip(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        nm = z.namelist()[0]
        raw = z.read(nm)
    df = pd.read_csv(io.BytesIO(raw), header=None, names=COLS, dtype=str)
    df = df[pd.to_numeric(df["open_time"], errors="coerce").notna()]
    out = pd.DataFrame({"open_time": df["open_time"].astype(np.int64)})
    for c in ("open", "high", "low", "close", "volume", "quote_volume"):
        out[c] = df[c].astype(float).to_numpy()
    if len(out) and out["open_time"].max() > 10 ** 14:   # micro giay
        out["open_time"] //= 1000
    return out


def to_ms(ts):
    ts = np.asarray(ts, np.int64)
    mx = ts.max() if len(ts) else 0
    if mx > 10 ** 14:
        return ts // 1000
    if mx > 10 ** 11:
        return ts
    if mx > 10 ** 8:
        return ts * 1000
    return ts * 60000


def fetch_month(job):
    sym, ym, need = job
    b = get(VM.format(s=sym, ym=ym))
    src = "vision_monthly"
    if b is not None:
        df = parse_zip(b)
        df = df[df["open_time"].isin(need)]
    else:
        parts = []
        days = sorted({pd.Timestamp(int(t), unit="ms").strftime("%Y-%m-%d") for t in need})
        for d in days:
            bd = get(VD.format(s=sym, d=d))
            if bd is not None:
                x = parse_zip(bd)
                parts.append(x[x["open_time"].isin(need)])
        df = pd.concat(parts) if parts else pd.DataFrame(columns=["open_time", "open", "high", "low", "close", "volume", "quote_volume"])
        src = "vision_daily"
    df = df.copy()
    df["sym"] = sym
    df["src"] = src
    if len(df):
        assert int(df["open_time"].max()) < C_UTC_MS, "nen >= C lot vao"
    return df


def dev_part(workers):
    keys = []
    for s in SEEDS:
        d = SW.legs_dev("%s-%s" % (BASE, s))
        su = (d["ts"] - pd.Timedelta(hours=7))
        ms = (su.astype("datetime64[ns]").astype(np.int64) // 10 ** 6).to_numpy(np.int64)
        sy = d["sym"].map(fullsym).to_numpy()
        for off in (-60000, 0):
            keys.append(pd.DataFrame({"sym": sy, "open_time": ms + off}))
    k = pd.concat(keys).drop_duplicates()
    assert (k["open_time"] < C_UTC_MS).all()
    k["ym"] = pd.to_datetime(k["open_time"], unit="ms").dt.strftime("%Y-%m")
    jobs = [(sy, ym, set(g["open_time"].tolist())) for (sy, ym), g in k.groupby(["sym", "ym"])]
    log.info("DEV: %d nen can (2 ung vien), %d cap sym-thang, %d sym", len(k), len(jobs), k["sym"].nunique())
    res, t0 = [], time.time()
    with ThreadPoolExecutor(workers) as ex:
        for i, df in enumerate(ex.map(fetch_month, jobs)):
            res.append(df)
            if (i + 1) % 200 == 0:
                log.info("  %d/%d cap xong (%.0fs)", i + 1, len(jobs), time.time() - t0)
    bars = pd.concat(res, ignore_index=True)
    bars = bars.drop_duplicates(["sym", "open_time"])
    log.info("DEV: lay duoc %d/%d nen (%.4f); src %s", len(bars), len(k), len(bars) / len(k), bars["src"].value_counts().to_dict())
    assert (bars["open_time"] < C_UTC_MS).all()
    # kiem cung nguon
    chk = {}
    bars["ym"] = pd.to_datetime(bars["open_time"], unit="ms").dt.strftime("%Y-%m")
    for ym, g in bars.groupby("ym"):
        p = K2021.format(ym=ym) if ym <= "2021-12" else KL.format(ym=ym)
        if not os.path.exists(p):
            continue
        cols = ["ts", "sym", "open", "high", "low", "close", "quote_volume"] if ym <= "2021-12" else ["ts", "sym", "close"]
        r = pq.read_table(p, columns=cols).to_pandas()
        r["sym"] = r["sym"].astype(str).map(fullsym)
        r["open_time"] = to_ms(r["ts"].to_numpy())
        m = g.merge(r.drop(columns=["ts"]), on=["sym", "open_time"], suffixes=("", "_ref"))
        for c in [c for c in ("open", "high", "low", "close", "quote_volume") if c + "_ref" in m]:
            ok = np.abs(m[c] - m[c + "_ref"]) <= 1e-9 * np.maximum(np.abs(m[c + "_ref"]), 1e-12)
            src = "k2021" if ym <= "2021-12" else "res1109_kl"
            e = chk.setdefault("%s:%s" % (src, c), [0, 0])
            e[0] += int(ok.sum())
            e[1] += int(len(m))
    chk = {k: dict(n_match=v[0], n=v[1], rate=(v[0] / v[1] if v[1] else None)) for k, v in chk.items()}
    log.info("kiem cung nguon: %s", chk)
    bars.drop(columns=["ym"]).to_parquet(os.path.join(OUTD, "dev_bars.parquet"), index=False)
    return dict(n_need=int(len(k)), n_got=int(len(bars)), n_pairs=int(len(jobs)), src=bars["src"].value_counts().to_dict(),
                same_source_check=chk)


def fill_part():
    f = pd.read_csv(FILLS)
    f["symf"] = f["sym"].map(fullsym)
    f["open_time"] = f["barmin"].astype(np.int64) * 60000
    f["day"] = pd.to_datetime(f["open_time"], unit="ms").dt.strftime("%Y-%m-%d")
    rows = []
    cache = {}
    for (sy, d), g in f.groupby(["symf", "day"]):
        lp = LOCAL_D.format(d=d, s=sy)
        b, src = None, None
        if os.path.exists(lp):
            b, src = open(lp, "rb").read(), "vision_daily_local"
        else:
            b, src = get(VD.format(s=sy, d=d)), "vision_daily_dl"
        x = parse_zip(b) if b is not None else None
        for _, r in g.iterrows():
            y = x[x["open_time"] == r["open_time"]] if x is not None else None
            if y is not None and len(y):
                y = y.iloc[0]
                rows.append(dict(cid=r["cid"], open=y.open, high=y.high, low=y.low, close=y.close, quote_volume=y.quote_volume, src=src))
                continue
            if d not in cache:
                cp = COLLECT.format(d=d)
                cache[d] = pd.read_csv(cp) if os.path.exists(cp) else None
            c = cache[d]
            z = c[(c["symbol"] == sy) & (c["open_time"] == r["open_time"])] if c is not None else None
            if z is not None and len(z):
                z = z.iloc[0]
                rows.append(dict(cid=r["cid"], open=z.open, high=z.high, low=z.low, close=z.close,
                                 quote_volume=float(z.volume) * float(z.close), src="collect_ws_qv_proxy"))
            else:
                rows.append(dict(cid=r["cid"], open=np.nan, high=np.nan, low=np.nan, close=np.nan, quote_volume=np.nan,
                                 src="MISSING:" + ("vision_none" if x is None else "vision_no_bar") + "+collect_none"))
    out = pd.DataFrame(rows)
    out.to_parquet(os.path.join(OUTD, "fill_bars.parquet"), index=False)
    log.info("fill: %d fill, src %s", len(out), out["src"].value_counts().to_dict())
    return dict(n=int(len(out)), src=out["src"].value_counts().to_dict())


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    os.makedirs(OUTD, exist_ok=True)
    info = {}
    if a.only in ("", "fill"):
        info["fill"] = fill_part()
    if a.only in ("", "dev"):
        info["dev"] = dev_part(a.workers)
    import json
    old = {}
    p = os.path.join(OUTD, "fetch_info.json")
    if os.path.exists(p):
        old = json.load(open(p))
    old.update(info)
    json.dump(old, open(p, "w"), indent=1, default=str)
    log.info("xong")


if __name__ == "__main__":
    main()
