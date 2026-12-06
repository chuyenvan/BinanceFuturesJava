#!/usr/bin/env python3
"""A1 SLIP_SENS_1206 -- doi chieu so A1 (A1_SLIP_SENS.json) voi tac gia (SLIP_SENS.json @ 92477dd0).
Bao moi cap so lech tuong doi > 1e-3. Chi doc 2 file JSON (deu chi chua so DEV tong hop)."""
import json
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
log = logging.getLogger("a1cmp")
REPO = "/home/ubuntu/claude_master/vz_e1_wt"
A = json.load(open(REPO + "/docs/result/slip_sens_1206/A1_SLIP_SENS.json"))
B = json.load(open(REPO + "/docs/result/slip_sens_1206/SLIP_SENS.json"))
SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
PER = ("2021H2", "2022", "2023", "2024H1")
TOL = 1e-3


def rel(x, y):
    if x is None or y is None:
        return 0.0 if x == y else float("inf")
    return abs(x - y) / max(abs(y), 1e-12)


def main():
    pairs = []
    for s in SEEDS:
        for sc in ("S0", "S1", "S2", "S3"):
            a, b = A["scen"][sc][s], B["rows"][s][sc]
            for k in ("calmar", "cagr", "maxdd", "eq_end", "cost_total"):
                if sc == "S0" and k == "cost_total":
                    continue
                pairs.append(("%s/%s/%s" % (s, sc, k), a[k], b[k]))
            for p in PER:
                pairs.append(("%s/%s/calmar_%s" % (s, sc, p), a["periods"][p]["calmar"], b["periods"][p]["calmar"]))
            pairs.append(("%s/%s/crash_share" % (s, sc), a["crash_day_share"], b["crash"]["share"]))
        g = B["groups"][s]
        L = A["legs"][s]
        pairs += [("%s/n_big" % s, L["n_big"], g["BIG_DOWN"]["n"]), ("%s/n_crash" % s, L["n_crash"], g["IN_WAVE"]["n"]),
                  ("%s/n_other" % s, L["n_other"], g["OUT"]["n"]), ("%s/n_waves" % s, L["n_waves"], B["wave_check"][s]["n_waves_dev"]),
                  ("%s/n_leg0" % s, L["n_leg0"], B["wave_check"][s]["n_leg0_lines_dev"]),
                  ("%s/leg0_match" % s, L["leg0_match"]["[s,e)"], B["wave_check"][s]["match_rate"]["[start,end)"])]
        pairs.append(("%s/C2_S3_days_only_flag" % s, A["c2"]["seeds"][s]["S3"]["days_only_flag"], B["c2"]["S3"]["per_seed"][s]["days"]))
        pairs.append(("%s/C2_S3_days_literal" % s, A["c2"]["seeds"][s]["S3"]["days"], B["c2"]["S3"]["per_seed"][s]["days"]))
        pairs.append(("%s/C2_S2_days" % s, A["c2"]["seeds"][s]["S2"]["days"], B["c2"]["S2"]["per_seed"][s]["days"]))
    for sc in ("S0", "S1", "S2", "S3"):
        sa, sb = A["summary"][sc], B["summary"][sc]
        for k in ("calmar", "cagr", "maxdd"):
            pairs.append(("med/%s/%s" % (sc, k), sa[k + "_med"], sb[k]["med"]))
        pairs.append(("med/%s/n_cagr_pos" % sc, sa["n_cagr_pos"], sb["n_cagr_pos"]))
    pairs.append(("verdict/ratio_S2_S0", A["verdict"]["ratio_S2_S0"], B["rule"]["s2_calmar_med"] / B["summary"]["S0"]["calmar"]["med"]))
    bad = [(k, a, b, rel(a, b)) for k, a, b in pairs if rel(a, b) > TOL]
    log.info("so cap so so sanh: %d, lech > %.0e: %d", len(pairs), TOL, len(bad))
    for k, a, b, r in bad:
        log.info("LECH %s A1=%s tac_gia=%s rel=%.3e", k, a, b, r)
    mx = max((rel(a, b), k) for k, a, b in pairs if not k.endswith("C2_S3_days_literal"))
    log.info("max rel (tru C2 literal): %.3e o %s", mx[0], mx[1])
    log.info("bootstrap A1 (seed %s): literal med %.3f p90 %.3f | only_flag med %.3f p90 %.3f ; tac gia med %.3f p90 %.3f",
             A["boot_seed_a1"], A["c2"]["boot_pooled"]["median"], A["c2"]["boot_pooled"]["p90"],
             A["c2"]["boot_pooled"]["median_only_flag"], A["c2"]["boot_pooled"]["p90_only_flag"],
             B["c2_boot"]["days_per_year_med"], B["c2_boot"]["days_per_year_p90"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
