#!/usr/bin/env python3
"""SW_ENTRY_P0 - tim sym-ngay ma nguon gia MTM (score_p1: k2021 + res1109 kl + FILL v3) THIEU TRON cho chan nhanh 9 o.
Ra WORK/miss_symday.json (sym, ngay UTC, o, so nen Aerospike co trong ngay < C)."""
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_common as C  # noqa: E402
import se_ohlc as O  # noqa: E402
sys.path.insert(0, C.REPO + "/research/sw_sleeve_d0")
import d0  # noqa: E402

log = logging.getLogger("se_diag")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    need = {}
    for e, x in C.CELLS:
        s = pd.read_parquet(C.WORK + "/sim_%s%s.parquet" % (e, x), columns=["sym", "t_leg", "t_exit"]).drop_duplicates()
        for sym, a, b in zip(s["sym"], s["t_leg"], s["t_exit"]):
            for day in pd.date_range(pd.Timestamp(a, unit="ms").normalize(), pd.Timestamp(b - 1, unit="ms").normalize(), freq="D"):
                need.setdefault((sym, day.strftime("%Y-%m-%d")), set()).add(e + x)
    log.info("sym-ngay can: %d", len(need))
    bym = {}
    for (sym, day) in need:
        bym.setdefault(day[:7], []).append((sym, day))
    miss = []
    for ym in sorted(bym):
        mc = d0.SP.MT.month_close(ym)
        for sym, day in bym[ym]:
            t0 = int(pd.Timestamp(day).value // 10 ** 6)
            v = mc.get(sym + "USDT")
            has = v is not None and bool(((v[0] >= t0) & (v[0] < t0 + C.DAY)).any())
            if not has:
                b = O.bars(sym, t0, min(t0 + C.DAY, C.CUT))
                miss.append(dict(sym=sym, day=day, cells=sorted(need[(sym, day)]), aerospike_bars=0 if b is None else int(len(b["ts"]))))
    json.dump(miss, open(C.WORK + "/miss_symday.json", "w"), indent=1)
    log.info("THIEU %d sym-ngay: %s", len(miss), json.dumps(miss))


if __name__ == "__main__":
    main()
