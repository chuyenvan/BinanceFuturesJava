#!/usr/bin/env python3
"""sw0_fetch.py -- fetch needed OHLC months + funding into tmp/ (read-only Aerospike)."""
import json
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sw0_ohlc as O  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sw0.fetch")

WS = "/home/ubuntu/claude_master/w3/swave"


def main():
    need = json.load(open(WS + "/tmp/need_ohlc.json"))
    allsym = sorted({s for v in need.values() for s in v})
    log.info("months %d, symbols %d", len(need), len(allsym))
    st = os.statvfs(WS)
    free = st.f_bavail * st.f_frsize / 2 ** 20
    log.info("disk free %.0f MB", free)
    if free < 10240:
        log.error("df < 10 GB -> DUNG")
        sys.exit(3)
    for ym in sorted(need):
        O.fetch_month(ym, need[ym], force=True)
    for i, s in enumerate(allsym):
        O.fetch_funding(s)
        if (i + 1) % 50 == 0:
            log.info("funding %d/%d", i + 1, len(allsym))
    log.info("fetch done")


if __name__ == "__main__":
    main()
