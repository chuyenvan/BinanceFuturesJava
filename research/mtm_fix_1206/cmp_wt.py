import json, logging, sys
logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
L = logging.getLogger("cmp_wt")
W = "/home/ubuntu/claude_master/w3/mtm_fix_1206/"
A = json.load(open("/home/ubuntu/claude_master/vz_e1_wt/docs/result/wave_taper/WT_SCORE.json"))
V2 = json.load(open(W + "rs_wt_v2.json"))
V1 = json.load(open(W + "rs_wt_v1.json"))
RAW = json.load(open("/home/ubuntu/claude_master/vz_e1_wt/docs/result/wave_taper/WT_SCORE_scorewt_raw.json"))
P = ("2021H2", "2022", "2023", "2024H1")
def vs_a1(X):
    w = 0.0
    for v in ("TA", "TB", "TC"):
        a, x = A["variants"][v], X["result"][v]
        for s, ra in a["seeds"].items():
            rx = x["rows"][s]
            w = max(w, abs(ra["calmar_base"] - rx["calmar_base"]), abs(ra["calmar_var"] - rx["calmar_var"]),
                    abs(ra["maxdd_base"] - rx["maxdd_base"]), abs(ra["maxdd_var"] - rx["maxdd_var"]), abs(ra["cagr_var"] - rx["cagr_var"]))
            for p in P:
                w = max(w, abs(a["periods"][p]["dcalmar_by_seed"][s] - rx["periods"][p]["d_calmar"]))
        w = max(w, abs(a["p_boot2000"] - x["p_boot"]), max(abs(i - j) for i, j in zip(a["ci90_boot2000_s20261205"], x["ci90"])),
                abs(a["med_dmaxdd"] - x["gb_med_ddd"]), abs(a["gc_med_seed_ratio"] - x["gc_med_seed_ratio"]))
    return w
def vs_raw(X):
    w = 0.0
    for v in ("TA", "TB", "TC"):
        for s, ry in RAW["result"][v]["rows"].items():
            rx = X["result"][v]["rows"][s]
            w = max(w, *[abs(rx[k] - ry[k]) for k in ("calmar_base", "calmar_var", "maxdd_base", "maxdd_var")])
        w = max(w, abs(RAW["result"][v]["p_boot"] - X["result"][v]["p_boot"]))
    return w
L.info("v2 vs A1 WT_SCORE.json max|d| %.3e", vs_a1(V2))
L.info("v1 vs score_wt raw max|d| %.3e", vs_raw(V1))
L.info("v1 vs A1 max|d| %.3e (do lon loi)", vs_a1(V1))
L.info("wtp-a-s99 maxdd v2 %.4f v1 %.4f A1 %.4f", V2["result"]["TA"]["rows"]["s99"]["maxdd_var"], V1["result"]["TA"]["rows"]["s99"]["maxdd_var"], A["variants"]["TA"]["seeds"]["s99"]["maxdd_var"])
for v in ("TA", "TB", "TC"):
    x = V2["result"][v]
    L.info("v2 %s PASS=%s ga=%s gb=%s(%.3f) gc=%s(seed %.4f) gd=%s(%d) n_pos=%d | A1 PASS=%s", v, x["PASS"], x["ga"], x["gb"], x["gb_med_ddd"], x["gc"], x["gc_med_seed_ratio"], x["gd"], x["gd_n_ok"], x["n_pos"], A["variants"][v]["PASS"])
L.info("M7 v2 ok=%s worst=%.3e ; v1 ok=%s", V2["m7"]["ok"], V2["m7"]["worst_abs_pp"], V1["m7"]["ok"])
L.info("n_midnight %s", V2["n_midnight_legs"])
