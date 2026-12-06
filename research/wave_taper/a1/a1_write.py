"""Sinh WT_SCORE.json (so A1 da kiem) + bang markdown tu a1wt_out_main.json + bug_emu.json."""
import json, logging, os, shutil
import numpy as np
logging.basicConfig(level=logging.INFO, format="%(message)s")
L = logging.getLogger()
REPO = "/home/ubuntu/claude_master/vz_e1_wt"
OD = os.path.join(REPO, "docs/result/wave_taper")
A = json.load(open("/tmp/m1205/a1wt/a1wt_out_main.json"))
B = json.load(open("/tmp/m1205/a1wt/bug_emu.json"))
RAW = os.path.join(OD, "WT_SCORE.json")
RAWKEEP = os.path.join(OD, "WT_SCORE_scorewt_raw.json")
if not os.path.exists(RAWKEEP):
    shutil.copy2(RAW, RAWKEEP)
J = json.load(open(RAWKEEP))
SEEDS = ["a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024"]
PRE = {"TA": "wtp-a", "TB": "wtp-b", "TC": "wtp-c"}
P = ["2021H2", "2022", "2023", "2024H1"]
VU, MU = A["var_utc"], A["metrics_utc"]
VI = A["var_ict"]
out = dict(
    prereg="PREREG_WAVE_TAPER_1205 d3267296 + ERRATA1 be9ef6fd",
    by="A1 doc lap 06/12/2026 (tinh lai tu printDone + kline, khong dung code cham)",
    convention="MTM ngay = equity tai phut cuoi moi ngay UTC (ngay cuoi = 2024-06-30 16:59 UTC, phut cuoi < C); "
               "so nam = (C - 2021-07-01 00:00 UTC)/365.25; ky = moc +07; Calmar_ky = CAGR_ky (365.25/so ngay ky) / |maxDD ngay trong ky, dinh tu equity dau ky|; "
               "bootstrap 2000 lan seed 20261205 tren trung binh 8 hieu; Holm 3 alpha 0.10; cua (c) = gc_med_seed_ratio (ERRATA1)",
    checks=dict(cells_all_ok=A["checks"]["cells_ok"], jar_file_md5=A["checks"]["jar_file_md5"],
                off_parity_printdone_md5=A["checks"]["off_parity_md5"], max_price_ts_used_utc=A["checks"]["max_price_ts_used"],
                anchor_base_quarter_ret_vs_quarterly_x14_by_seed=dict(n=A["anchor"]["n"], max_abs_dret_pp=A["anchor"]["max_abs_dret"]),
                legs={t: {k: A["runs"][t][k] for k in ("n_all", "n_dev", "n_cross")} for t in A["runs"]}),
    discrepancy=dict(
        cause="gvz_mtm._work_vision / reset_rule_score._work: chan co te dung 00:00 UTC bi loai khoi sub (m1 > base) cua ngay D va "
              "khong nam trong prefix (te_day < D) => pnl cua chan vang mat ca ngay D (xuat hien lai tu D+1). 72-82 chan DEV/run bi anh huong.",
        emulation_max_abs_diff_vs_scorewt=7.621e-05,
        n_end_0000utc={t: B[t]["n_end_0000utc"] for t in B},
        verdict_changed=False),
    variants={}, picked=None)
for v in ("TA", "TB", "TC"):
    x = VU[v]
    out["variants"][v] = dict(
        PASS=x["PASS"], gate_a=x["gate_a"], gate_b=x["gate_b"], gate_c=x["gate_c"], gate_d=x["gate_d"],
        n_pos=x["npos"], dcalmar_med=x["med"], dcalmar_mean=x["mean"],
        ci90_boot2000_s20261205=x["ci90_2000_s20261205"][:2], p_boot2000=x["ci90_2000_s20261205"][2],
        ci90_boot20000=x["ci90"], p_boot20000=x["p"], holm_thr=x["holm_thr"], holm_reject=x["holm"],
        med_dmaxdd=x["med_ddd"], gc_med_seed_ratio=x["gc_med_seed_ratio"], gc_ratio_of_medians=x["gc_ratio_of_medians"],
        med_cagr_var=x["med_cagr_var"], med_cagr_base=x["med_cagr_base"],
        periods={p: dict(med_dcalmar=x["per"][p]["med"], n_pos=x["per"][p]["npos"], med_dret_pp=x["per"][p]["med_dret"],
                         med_ddd_pp=x["per"][p]["med_ddd"], dcalmar_by_seed=dict(zip(SEEDS, x["per"][p]["dcal"]))) for p in P},
        n_periods_pos=x["n_per_pos"],
        seeds={s: dict(calmar_base=MU["tsx-x14-%s" % s]["calmar"], calmar_var=MU["%s-%s" % (PRE[v], s)]["calmar"],
                       d_calmar=x["dcal"][i], maxdd_base=MU["tsx-x14-%s" % s]["maxdd"], maxdd_var=MU["%s-%s" % (PRE[v], s)]["maxdd"],
                       d_maxdd=x["ddd"][i], cagr_base=MU["tsx-x14-%s" % s]["cagr"], cagr_var=MU["%s-%s" % (PRE[v], s)]["cagr"],
                       cagr_ratio=x["cagr_ratio"][i]) for i, s in enumerate(SEEDS)},
        scorewt_log=dict(n_pos=J["result"][v]["n_pos"], ci90=J["result"][v]["ci90"], p=J["result"][v]["p_boot"],
                         med_ddd=J["result"][v]["gb_med_ddd"], gc_med_seed_ratio=J["result"][v]["gc_med_seed_ratio"],
                         gc_ratio_of_medians=J["result"][v]["gc_ratio_of_medians"],
                         periods={p: J["result"][v]["gd_periods"][p]["med_dcalmar"] for p in P}, PASS=J["result"][v]["PASS"]),
        sensitivity_ict_2359=dict(n_pos=VI[v]["npos"], ci90=VI[v]["ci90_2000_s20261205"][:2], gate_a=VI[v]["gate_a"],
                                  n_periods_pos=VI[v]["n_per_pos"], PASS=VI[v]["PASS"]))
json.dump(out, open(os.path.join(OD, "WT_SCORE.json"), "w"), indent=1, default=float)
# markdown tables
md = []
f = lambda z, n=3: ("%+.*f" % (n, z))
for v in ("TA", "TB", "TC"):
    o = out["variants"][v]
    md.append("\n### %s — tung seed (MTM ngay UTC, A1)\n" % v)
    md.append("| seed | Calmar nen | Calmar %s | ΔCalmar | maxDD nen %% | maxDD %s %% | ΔmaxDD pp | CAGR nen %% | CAGR %s %% | ti so CAGR |" % (v, v, v))
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for s in SEEDS:
        r = o["seeds"][s]
        md.append("| %s | %.4f | %.4f | %s | %.3f | %.3f | %s | %.2f | %.2f | %.4f |" % (s, r["calmar_base"], r["calmar_var"], f(r["d_calmar"], 4),
                  r["maxdd_base"], r["maxdd_var"], f(r["d_maxdd"]), r["cagr_base"], r["cagr_var"], r["cagr_ratio"]))
    md.append("\n| ky | trung vi ΔCalmar | so seed > 0 | trung vi Δret pp | trung vi ΔmaxDD ky pp |")
    md.append("|---|---|---|---|---|")
    for p in P:
        z = o["periods"][p]
        md.append("| %s | %s | %d/8 | %s | %s |" % (p, f(z["med_dcalmar"], 4), z["n_pos"], f(z["med_dret_pp"], 2), f(z["med_ddd_pp"], 2)))
md.append("\n### TA — ΔCalmar ky theo seed\n")
md.append("| seed | " + " | ".join(P) + " |")
md.append("|---|---|---|---|---|")
for s in SEEDS:
    md.append("| %s | " % s + " | ".join(f(out["variants"]["TA"]["periods"][p]["dcalmar_by_seed"][s], 3) for p in P) + " |")
open("/tmp/m1205/a1wt/tables.md", "w").write("\n".join(md) + "\n")
L.info("WROTE %s", os.listdir(OD))
for v in ("TA", "TB", "TC"):
    o = out["variants"][v]
    L.info("%s PASS %s a %s b %s c %s d %s | per %s", v, o["PASS"], o["gate_a"], o["gate_b"], o["gate_c"], o["gate_d"],
           {p: (round(o["periods"][p]["med_dcalmar"], 4), o["periods"][p]["n_pos"], round(o["periods"][p]["med_dret_pp"], 2), round(o["periods"][p]["med_ddd_pp"], 2)) for p in P})
L.info("max price ts %s anchor %s", out["checks"]["max_price_ts_used_utc"], out["checks"]["anchor_base_quarter_ret_vs_quarterly_x14_by_seed"])
