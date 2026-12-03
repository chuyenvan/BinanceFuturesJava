#!/usr/bin/env python3
"""em0_finalize.py -- gop timing.json + flow.json + valid.json + legs_stats.json -> out/em0_result.json.
Moi so trong REPORT_EM0.md deu lay tu file nay (hoac tu json goc duoc nhung vao day).
"""
import hashlib
import json
import logging
import os
import sys

import pandas as pd

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402
import test_em0  # noqa: E402

log = logging.getLogger("em0_finalize")
PREREG = C.HOME + "/claude_master/vz_e1_wt/docs/prereg/PREREG_ENTRY_MICRO_1203.md"


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    J = {}
    for nm in ("legs_stats", "timing", "flow", "valid"):
        with open(C.OUT + "/%s.json" % nm) as f:
            J[nm] = json.load(f)
    with open(C.OUT + "/fetch_agg_summary.json") as f:
        agg = json.load(f)
    with open(C.OUT + "/fetch_kl_summary.json") as f:
        kl = json.load(f)
    out = dict(meta=dict(date="2026-12-03", prereg=PREREG, prereg_sha256=sha256f(PREREG),
                         seeds=list(C.SEEDS), cutoff_ms=C.T_DEV, market_ts_max_allowed=C.T_MARKET_MAX,
                         utc_handcheck=test_em0.test_utc_handcheck()))
    out["legs"] = J["legs_stats"]
    out["fetch"] = dict(agg=dict(n=agg["n"], st=agg["st"], n_bad_sha=len(agg["bad_sha"]),
                                 n_no_sha=agg["n_no_sha"], n_missing=agg["n_missing"],
                                 missing=agg["missing"], downloaded_bytes=agg["downloaded_bytes"]),
                        kl=dict(n=kl["n"], st=kl["st"], n_bad_sha=len(kl["bad_sha"]),
                                n_no_sha=kl["n_no_sha"], n_missing=kl["n_missing"],
                                missing=kl["missing"], downloaded_bytes=kl["downloaded_bytes"]))
    out["valid"] = J["valid"]
    out["timing"] = J["timing"]
    out["flow"] = J["flow"]
    # bat thuong
    T = pd.read_parquet(C.OUT + "/timing_events.parquet")
    L = pd.read_parquet(C.OUT + "/legs.parquet")
    F = pd.read_parquet(C.OUT + "/flow_legs.parquet")
    out["anomalies"] = dict(
        maxmin15m_all_nan=bool(pd.read_csv(C.OUTK % "a1", on_bad_lines="skip")["maxmin15m"].isna().all()),
        first_leg_share=float(L["is_first"].mean()),
        n_days=int(T["day"].nunique()),
        flags=T["flag"].value_counts(dropna=False).to_dict(),
        no_close=int(T["close_M"].isna().sum()),
        f2_missing_events=int(J["flow"]["n_events"] - round(J["flow"]["v2_f2_events"] * J["flow"]["n_events"])),
        n_seed_events=J["legs_stats"]["_total"]["shared_events"],
        n_a1_events=J["legs_stats"]["_total"]["a1_events"],
        out_bytes=int(sum(os.path.getsize(os.path.join(dp, fn))
                          for dp, _, fns in os.walk(C.OUT) for fn in fns)))
    with open(C.OUT + "/em0_result.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    log.info("em0_result.json: valid all_pass %s, timing go %s, F1 pass %s F2 pass %s",
             out["valid"]["all_pass"], out["timing"]["cond"]["go"],
             out["flow"]["features"]["F1"]["PASS_P0"], out["flow"]["features"]["F2"]["PASS_P0"])


if __name__ == "__main__":
    main()
