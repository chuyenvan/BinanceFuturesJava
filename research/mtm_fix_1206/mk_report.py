#!/usr/bin/env python3
"""MTM_FIX_1206 - gom ket qua cham lai (rs_*.json) -> docs/result/mtm_fix_1206/MTM_FIX_IMPACT.{json,md}. Chi doc JSON."""
import json
import logging
import math
import os
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
log = logging.getLogger("mk_report")
W = "/home/ubuntu/claude_master/w3/mtm_fix_1206/"
REPO = "/home/ubuntu/claude_master/vz_e1_wt"
OUT = REPO + "/docs/result/mtm_fix_1206"
J = lambda p: json.load(open(p))
P1 = {m: J(W + "rs_p1_%s.json" % m) for m in ("v1", "v2")}
WT = {m: J(W + "rs_wt_%s.json" % m) for m in ("v1", "v2")}
D0, P0 = J(W + "rs_d0.json"), J(W + "rs_p0.json")
P1A = J("/home/ubuntu/claude_master/w3/swave_p1/score/SCORE_P1.json")
WTA1 = J(REPO + "/docs/result/wave_taper/WT_SCORE.json")
SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")


def f(x, n=4):
    if x is None:
        return "-"
    if isinstance(x, bool):
        return "Đ" if x else "T"
    if isinstance(x, float) and not math.isfinite(x):
        return str(x)
    return ("%%.%df" % n) % x


# ------------------------------------------------------------------ P1
def p1_row(r):
    g4w = min((y["med_dpnl"] + 0.10 * abs(y["med_base"])) for y in r["g4"].values())
    return dict(n_pos=r["n_pos"], ci90=r["ci90"], p=r["p_boot"], holm_alpha=r["holm_alpha"], holm_reject=r["holm_reject"],
                g1=r["g1"], g2_med_ddd=r["g2_med_ddd"], g2=r["g2"], g3_med_dpnl2022=r["g3_med_dpnl2022"], g3=r["g3"],
                g4_n_ok=sum(1 for y in r["g4"].values() if y["ok"]), g4_worst_slack=g4w, g4=r["g4_ok"], PASS=r["PASS"],
                dcalmar_med=r["dcalmar_med"])


p1 = {m: {v: p1_row(P1[m]["result"][v]) for v in ("VA", "VB", "VAB")} for m in P1}
p1_chk = 0.0
for v in ("VA", "VB", "VAB"):
    a, b = P1A["result"][v], P1["v1"]["result"][v]
    p1_chk = max(p1_chk, abs(a["p_boot"] - b["p_boot"]), *[abs(x - y) for x, y in zip(a["ci90"], b["ci90"])],
                 *[abs(a["rows"][s]["d_calmar"] - b["rows"][s]["d_calmar"]) for s in SEEDS])

# ------------------------------------------------------------------ WT
def wt_row(r):
    return dict(n_pos=r["n_pos"], ci90=r["ci90"], p=r["p_boot"], holm_alpha=r["holm_alpha"], holm_reject=r["holm_reject"],
                ga=r["ga"], gb_med_ddd=r["gb_med_ddd"], gb=r["gb"], gc_med_seed_ratio=r["gc_med_seed_ratio"],
                gc_errata1=bool(r["gc_med_seed_ratio"] >= 0.75), gd_n_ok=r["gd_n_ok"], gd=r["gd"],
                PASS=bool(r["ga"] and r["gb"] and r["gc_med_seed_ratio"] >= 0.75 and r["gd"]), dcalmar_med=r["dcalmar_med"])


wt = {m: {v: wt_row(WT[m]["result"][v]) for v in ("TA", "TB", "TC")} for m in WT}
wt_vs_a1 = 0.0
for v in ("TA", "TB", "TC"):
    a, x = WTA1["variants"][v], WT["v2"]["result"][v]
    for s in SEEDS:
        ra, rx = a["seeds"][s], x["rows"][s]
        wt_vs_a1 = max(wt_vs_a1, *[abs(ra[k] - rx[k]) for k in ("calmar_base", "calmar_var", "maxdd_base", "maxdd_var")])
        for p in ("2021H2", "2022", "2023", "2024H1"):
            wt_vs_a1 = max(wt_vs_a1, abs(a["periods"][p]["dcalmar_by_seed"][s] - rx["periods"][p]["d_calmar"]))
    wt_vs_a1 = max(wt_vs_a1, abs(a["p_boot2000"] - x["p_boot"]), *[abs(i - j) for i, j in zip(a["ci90_boot2000_s20261205"], x["ci90"])])

# ------------------------------------------------------------------ D0
def d0_row(r):
    return dict(n_pos=r["n_pos"], dcalmar_med=r["dcalmar_med"], a=r["a"], d_dd_med=r["d_dd_med"], b=r["b"],
                branch_2022=r["branch_med"]["2022"], c=r["c"], d_n_pos=sum(1 for x in r["branch_med"].values() if x > 0), d=r["d"],
                GO=r["GO"])


d0 = {m: {k: d0_row(D0[m]["D4"][k]) for k in D0[m]["D4"]} for m in ("v1", "v2")}

# ------------------------------------------------------------------ P0
def p0_row(r):
    return dict(n_pos=r["n_pos"], ci90=r["ci90"], p=r["p_boot"], holm_alpha=r["holm_alpha"], holm_reject=r["holm_reject"],
                a=r["a"], d_dd_med=r["d_dd_med"], b=r["b"], branch_2022=r["branch_med"]["2022"], c=r["c"],
                d_n_pos=sum(1 for x in r["branch_med"].values() if x > 0), d=r["d"], PASS=r["PASS"], dcalmar_med=r["dcalmar_med"])


p0 = {m: {c: p0_row(P0[m]["result"][c]) for c in P0[m]["result"]} for m in ("v1", "v2")}
p0_order = {m: P0[m]["holm_order"] for m in ("v1", "v2")}

# ------------------------------------------------------------------ nen tsx-x14 (thuoc ngay UTC, WT/P1/D0/P0 dung chung)
base = {s: dict(calmar_v1=WT["v1"]["result"]["TA"]["rows"][s]["calmar_base"], calmar_v2=WT["v2"]["result"]["TA"]["rows"][s]["calmar_base"],
                maxdd_v1=WT["v1"]["result"]["TA"]["rows"][s]["maxdd_base"], maxdd_v2=WT["v2"]["result"]["TA"]["rows"][s]["maxdd_base"])
        for s in SEEDS}
nm = {}
for js in (P1["v2"], WT["v2"]):
    nm.update(js["n_midnight_legs"])

verd = lambda ok: "DONG (0 bien the PASS)" if not ok else "CO PASS"
studies = [
    dict(study="SMALL_WAVE P1", prereg="PREREG_SMALL_WAVE_1203 + ERRATA1/2/3", script="research/swave_p1/score_p1.py",
         rescored=True, verdict_old="DONG (VA/VB/VAB 0/3 PASS)", verdict_new="DONG (0/3 PASS)",
         changed=any(p1["v1"][v]["PASS"] != p1["v2"][v]["PASS"] for v in p1["v1"]),
         nearest_margin="VB: g1 dat (n_pos 8/8, p 0,0000 <= 0,0333) nhung g4 truot 3/4 nam (2023 med dPnL -6 254 vs nguong -3 182); "
                        "VA/VAB truot g1/g3/g2 xa (VA g2 -8,98 vs -2,0)"),
    dict(study="SW_SLEEVE_D0", prereg="PREREG_SW_SLEEVE_D0_1205", script="research/sw_sleeve_d0/d0.py (D4)", rescored=True,
         verdict_old=D0["v1"]["VERDICT"], verdict_new=D0["v2"]["VERDICT"], changed=D0["v1"]["VERDICT"] != D0["v2"]["VERDICT"],
         nearest_margin="s=0,25: (a) n_pos 0/8 (can 7), (b) dDD -7,70 vs -2,0, (c) nhanh 2022 -719 vs 0 - xa"),
    dict(study="SW_ENTRY_P0", prereg="PREREG_SW_ENTRY_P0_1205", script="research/sw_entry_p0/se_score.py", rescored=True,
         verdict_old=P0["v1"]["VERDICT"], verdict_new=P0["v2"]["VERDICT"], changed=P0["v1"]["VERDICT"] != P0["v2"]["VERDICT"],
         nearest_margin="E0X2: a truot Holm (p 0,049 vs alpha 0,0111), b dDD -1,57 vs -1,0, c nhanh 2022 -201 vs 0"),
    dict(study="WAVE_TAPER", prereg="PREREG_WAVE_TAPER_1205 + ERRATA1", script="research/wave_taper/score_wt.py", rescored=True,
         verdict_old="DONG (0/3 PASS)", verdict_new="DONG (0/3 PASS)",
         changed=any(wt["v1"][v]["PASS"] != wt["v2"][v]["PASS"] for v in wt["v1"]),
         nearest_margin="TA: (a) n_pos 6/8 (can 7) dù CI/Holm dat; (d) 1/4 ky (can 3) - ca 3 bien the truot (d)"),
]
OTHER = [
    dict(study="GOLIVE_QUARTERLY", script="research/golive_quarterly/mtm_dev.py, quarterly.py", path="run_mtm", window="DEV 2022-25 (quy)",
         verdict_old="mo ta", margin="-", status="DA TU SUA trong bang (10-25, phat hien loi dau tien, chua sua gvz_mtm); DD22/quy Delta=0; la tham chieu M7"),
    dict(study="TS_MKT_EXT X14", script="research/tsx/tsx_driver.py (+ docs/result/ts_mkt_ext/deep/*)", path="run_mtm", window="CAGR22/DD22 2022-24(25)",
         verdict_old="GO", margin="G1 CI99 lo +1,89 (>0); G2 dDD22 -0,0005 vs >= -3pp; G3 4/4 vs 3; G4 -0,6% vs -5% => xa",
         status="khong cham lai (cua so chua VALIDATION); xa nguong, GOLIVE_QUARTERLY do DD22 X14 Delta = 0"),
    dict(study="B15_V11", script="docs/result/b15_v11/b15_score.py", path="run_mtm", window="DEV 2022-24 + HO W9",
         verdict_old="KHONG DAT (GO DEV, HO khong CONFIRM)", margin="D3 8/8 vs 6/8; HO dCalmar>=0 3/8 vs 5/8 => xa",
         status="khong cham lai (VALIDATION/HO); xa nguong"),
    dict(study="ISO_RISK", script="research/analysis/iso_score_v.py, iso_tab2.py", path="run_mtm", window="CAGR22/DD22 2022-24",
         verdict_old="B15 GO / V1S4 GO (bi B15_V11 thay)", margin="E: DD xau nhat -31,0 (V1S4) vs 40% (22,5%); GO = CI99 dCAGR22 > 0: lo +4,51/+7,10 => xa",
         status="khong cham lai (VALIDATION); da bi thay the"),
    dict(study="SEED_BLEND", script="research/analysis/seed_blend.py", path="run_mtm", window="DD22 2022-24",
         verdict_old="NO-GO", margin="k4 dDD22 can >= +2,0 ca 2 nhom: -0,00/+1,35 (thieu 0,65 = 32%); k2 1/4 vs 3/4 => xa",
         status="khong cham lai (VALIDATION); xa nguong"),
    dict(study="BOOK_HEDGE (+BIGCOIN/DYN/ALT/ETH, capacity) + BOOK_HEDGE_AUDIT", script="research/analysis/book_hedge*.py, capacity_alt.py, hedge_audit.py",
         path="run_mtm", window="DD22 2022-24, 2023+", verdict_old="chi ZIL h0,5 qua 4 tieu chi; MASTER khuyen BO ZIL", margin="chua trich bien tung tieu chi",
         status="khong cham lai (VALIDATION); ho da dong vi ly do khac (rui ro idiosyncratic)"),
    dict(study="BTC_BASE", script="docs/result/btc_base/bb_core.py, bb_run.py", path="run_mtm (assert R._work is _work_vision)", window="toan ky DEV 2022-25 + HO",
         verdict_old="GO w*=0,3 theo luat (MASTER ghi: rui ro tang nhanh hon loi)", margin="dd_rule seed xau nhat -37,8% vs <= 40% => bien 2,2pp (5,5%) < 20%",
         status="CO BIEN < 20% - khong cham lai vi cua so chua VALIDATION (>= 2024-07-01) => MASTER quyet"),
    dict(study="GATE_VZ", script="research/gvz/gvz_score.py", path="gvz_mtm.run", window="DEV 2022-24",
         verdict_old="NO-GO VA/VB", margin="mean dCAGR_DEV can >= +1,5: VA +0,68, VB +0,39 => xa", status="khong cham lai (VALIDATION); xa nguong"),
    dict(study="NUP / NUP2", script="research/nup*/mtm_new.py, mtm_parquet.py", path="run_mtm", window="DEV",
         verdict_old="NO-GO", margin="truot G4 SigmaPnL (thuc hien, khong qua MTM)", status="khong anh huong verdict"),
    dict(study="R1_S1 ablation (C-LIVE, C1/C2)", script="research/r1_s1/r1_score.py, r1_score2.py", path="run_mtm", window="DEV 2022-25",
         verdict_old="TUONG DUONG (C-LIVE)", margin="|mean dCAGR22| 1,77 <= 2pp => bien 0,23pp (11,5%) < 20%; |dDD| 0,18 <= 3 xa",
         status="CO BIEN < 20% - khong cham lai vi cua so chua VALIDATION => MASTER quyet (CAGR chi doi neu ngay moc co chan 00:00)"),
    dict(study="TSX_V2_SIM / TSX_V3 / TSX_V3_JAVA", script="research/tsx_v2_sim/score.py, tsx_v3/score.py, tsx_v3_java/score.py", path="run_mtm",
         window="CAGR22/DD22 2022-25", verdict_old="T25 ung vien + canh bao HO (khong vao v1.2); L45/C420 khong",
         margin="T25 mong: R1 2 seed +0,002/+0,012pp; R3 dung 6/8 (S21 -0,0007)", status="CO BIEN < 20% - khong cham lai (VALIDATION); quyet dinh da dong (khong dua vao v1.2)"),
    dict(study="DCAGRID_A3", script="w3/dcagrid/dg_score.py", path="gvz_mtm (may cham R1)", window="DEV 2022-25",
         verdict_old="'co dong gop' theo chu, 1 su kien; maxDD sau hon 1,79pp => giu nguyen", margin="chua trich", status="khong cham lai (VALIDATION)"),
    dict(study="P15_STAB S2", script="w3/p15_stab/s2/score/s3_mtm.py", path="run_mtm", window="CAGR22/maxDD22",
         verdict_old="E8 KHONG DAT", margin="(e) 0,726 vs <= 0,6 (khong qua MTM); (f) dCAGR22 -2,03 vs >= -1,5 (35%) => xa", status="khong cham lai; xa nguong"),
    dict(study="R3_GATE / NUP4 (kernel Kaggle chep cong thuc)", script="docs/result/res1109_raw/r3_gate/orch*/mtm_kernel.py, nup4_fix/.../mtm_kernel.py",
         path="cong thuc chep run_mtm+_work_vision", window="?", verdict_old="?", margin="chua danh gia", status="co the dinh cung loi - chua danh gia"),
    dict(study="Ho reset_rule_score goc (ticker bin, 09-10/2026)", script="research/analysis/*_driver.py (~40 file), reset_rule_*.py",
         path="R._work goc (cung loi m1 > base)", window="nhieu", verdict_old="nhieu", margin="-",
         status="khong cham lai duoc: nguon ticker bin da xoa (doi nguon gia = doi thuoc)"),
    dict(study="ENTRY_CONFIRM, MD_STRAT, TS_AFTER, HO2026_NOTF, MKT_UP", script="ec_a.py, ms_a.py, ts_after.py, notf_score.py, mu_a.py",
         path="chi dung nguon gia / MTM rieng (khong goi run_mtm)", window="-", verdict_old="-", margin="-", status="khong anh huong (theo grep)"),
]
res = dict(task="MTM_FIX_1206", date="2026-12-06",
           bug="gvz_mtm._work_vision (va reset_rule_score._work goc): chan co te DUNG 00:00 UTC ngay D bi loai khoi equity CA NGAY D "
               "(sub loc m1 > base; prefix chi cong te_day < D)",
           fix=dict(file="research/gvz/gvz_mtm.py (+ dong bo ~/claude_master/gvz/gvz_mtm.py, ban cu luu .bak_mtmfix1206)",
                    funcs=["_work_vision_v2", "use_fix_midnight(on=True)"], default="v1 (khong doi hanh vi cu)",
                    test="research/gvz/test_gvz_mtm_midnight.py - pytest 4 passed"),
           validation=dict(wt_v2_vs_A1_independent_max_abs=wt_vs_a1, p1_v1_vs_archive_max_abs=p1_chk,
                           d0_v1_vs_archive_max_abs=D0["v1_vs_archive_max_abs"], p0_v1_vs_archive_max_abs=P0["v1_vs_archive_max_abs"],
                           m7_v2=dict(p1=P1["v2"]["m7"]["ok"], wt=WT["v2"]["m7"]["ok"])),
           n_midnight_legs_dev=dict(min=min(nm.values()), max=max(nm.values()), per_tag=nm),
           studies=studies, other_studies=OTHER,
           details=dict(p1=p1, wt=wt, d0=d0, p0=p0, p0_holm_order=p0_order, p0_sanity={m: P0[m]["sanity"] for m in ("v1", "v2")},
                        base_tsx_x14=base, d0_n_midnight=D0["n_midnight"]))
os.makedirs(OUT, exist_ok=True)
json.dump(res, open(OUT + "/MTM_FIX_IMPACT.json", "w"), indent=1, default=float)

# ------------------------------------------------------------------ markdown
L = []
A = L.append
A("# MTM_FIX_1206 — sửa lỗi thước MTM (chân kết thúc đúng 00:00 UTC) và chấm lại")
A("")
A("Ngày 06/12/2026. Nguồn phát hiện: A1 WAVE_TAPER (99dbb90a). Lỗi đã được GOLIVE_QUARTERLY (10-25) ghi nhận và tự sửa trong bảng của nó, nhưng `gvz_mtm.py` chưa từng được sửa.")
A("Không chạy sim mới, không push Kaggle. Chỉ đọc printDone/sim parquet SẴN CÓ qua chính hàm của script chấm gốc (lọc start < 2024-07-01 +07, cắt te = C).")
A("")
A("## 1. Lỗi và bản sửa")
A("- `_work_vision` lọc `sub = m0 < base+1440 & m1 > base`; `run_mtm.prefix` chỉ cộng chân có `te_day < D`. Chân có te đúng 00:00 UTC ngày D (`m1 == base`) "
  "vắng mặt khỏi equity **cả ngày D** (realized chỉ vào từ D+1). Đa số là cụm X14 bị cắt lúc cờ tắt (lỗ) ⇒ equity ngày đó bị thổi cao.")
A("- Sửa: `gvz_mtm._work_vision_v2` = `_work_vision` + cộng realized (pnl, notional) của chân `m1 == base` vào phút 0 ngày D "
  "(equity(m) = CAP0 + Σpnl(te ≤ m) + Σ q·(close(m) − entry), start ≤ m < te — đúng định nghĩa A1). Bật bằng `gvz_mtm.use_fix_midnight()`; "
  "mặc định VẪN là v1 ⇒ tái lập kết quả lịch sử nguyên vẹn. Ngày không có chân như vậy: kết quả bit-identical v1.")
A("- Test: `research/gvz/test_gvz_mtm_midnight.py` (dữ liệu tổng hợp, so với oracle trực tiếp): **4 passed** (v2 = oracle; v1 lệch đúng −pnl ở ngày D; v1≡v2 bit-identical ngày khác; mặc định v1).")
A("- Đã đồng bộ `~/claude_master/gvz/gvz_mtm.py` (bản cũ: `gvz_mtm.py.bak_mtmfix1206`).")
A("- Số chân DEV dính lỗi: %d–%d chân/run (tsx-x14, wtp-*, swp1*)." % (min(nm.values()), max(nm.values())))
A("")
A("## 2. Kiểm harness")
A("| kiểm | max \\|Δ\\| |")
A("|---|---|")
A("| WAVE_TAPER v2 vs A1 tự tính độc lập (WT_SCORE.json: Calmar/maxDD từng seed, dCalmar kỳ, CI, p) | %.1e |" % wt_vs_a1)
A("| SMALL_WAVE P1 v1 vs SCORE_P1.json gốc | %.1e |" % p1_chk)
A("| SW_SLEEVE_D0 v1 (MTM chạy lại) vs D0.json gốc | %.1e |" % D0["v1_vs_archive_max_abs"])
A("| SW_ENTRY_P0 v1 (MTM chạy lại) vs P0.json gốc | %.1e |" % P0["v1_vs_archive_max_abs"])
A("| M7 (nền 2024Q1/Q2 vs quarterly_x14_by_seed.csv) với v2 | P1 %s · WT %s |" % (P1["v2"]["m7"]["ok"], WT["v2"]["m7"]["ok"]))
A("")
A("## 3. Bảng nghiên cứu × verdict (chấm lại đầy đủ theo prereg)")
A("| nghiên cứu | verdict cũ | verdict mới | đổi? | biên gần nhất |")
A("|---|---|---|---|---|")
for s in studies:
    A("| %s | %s | %s | %s | %s |" % (s["study"], s["verdict_old"], s["verdict_new"], "CÓ" if s["changed"] else "không", s["nearest_margin"]))
A("")
A("### 3a. SMALL_WAVE P1 (cửa: g1 n_pos ≥ 7 ∧ CI90 lo > 0 ∧ Holm; g2 med dDD ≥ −2; g3 med dPnL2022 ≥ 0; g4 không năm nào < −10 % |nền|)")
A("| bt | thước | n_pos | CI90 | p | α Holm | g1 | g2 (med dDD) | g3 (dPnL22) | g4 (năm ok) | PASS | med dCalmar |")
A("|---|---|---|---|---|---|---|---|---|---|---|---|")
for v in ("VA", "VB", "VAB"):
    for m in ("v1", "v2"):
        r = p1[m][v]
        A("| %s | %s | %d | [%s; %s] | %s | %s | %s | %s %s | %s %s | %d/4 %s | %s | %s |" % (v, m, r["n_pos"], f(r["ci90"][0]), f(r["ci90"][1]), f(r["p"]),
          f(r["holm_alpha"]), f(r["g1"]), f(r["g2_med_ddd"], 3), f(r["g2"]), f(r["g3_med_dpnl2022"], 0), f(r["g3"]), r["g4_n_ok"], f(r["g4"]), f(r["PASS"]), f(r["dcalmar_med"])))
A("")
A("### 3b. WAVE_TAPER (cửa: (a) n_pos ≥ 7 ∧ CI90 lo > 0 ∧ Holm; (b) med dDD ≥ 0; (c) med tỉ số CAGR seed ≥ 0,75 [ERRATA1]; (d) ≥ 3/4 kỳ)")
A("| bt | thước | n_pos | CI90 | p | α | (a) | (b) | (c) | (d) | PASS |")
A("|---|---|---|---|---|---|---|---|---|---|---|")
for v in ("TA", "TB", "TC"):
    for m in ("v1", "v2"):
        r = wt[m][v]
        A("| %s | %s | %d | [%s; %s] | %s | %s | %s | %s %s | %s %s | %d/4 %s | %s |" % (v, m, r["n_pos"], f(r["ci90"][0]), f(r["ci90"][1]), f(r["p"]),
          f(r["holm_alpha"]), f(r["ga"]), f(r["gb_med_ddd"], 3), f(r["gb"]), f(r["gc_med_seed_ratio"]), f(r["gc_errata1"]), r["gd_n_ok"], f(r["gd"]), f(r["PASS"])))
A("v2 trùng số A1 (CI90 TA [0,105; 0,335], wtp-a-s99 maxDD %s vs v1 %s)." % (f(WT["v2"]["result"]["TA"]["rows"]["s99"]["maxdd_var"], 3), f(WT["v1"]["result"]["TA"]["rows"]["s99"]["maxdd_var"], 3)))
A("")
A("### 3c. SW_SLEEVE_D0 — D4 (cửa: (a) n_pos ≥ 7 ∧ med > 0; (b) med dDD ≥ −2; (c) med nhánh 2022 ≥ 0; (d) ≥ 3/4 kỳ nhánh > 0)")
A("| s | thước | n_pos | med dCalmar | (b) med dDD | (c) nhánh 2022 | (d) | GO |")
A("|---|---|---|---|---|---|---|---|")
for k in d0["v1"]:
    for m in ("v1", "v2"):
        r = d0[m][k]
        A("| %s | %s | %d | %s | %s %s | %s %s | %d/4 %s | %s |" % (k, m, r["n_pos"], f(r["dcalmar_med"]), f(r["d_dd_med"], 3), f(r["b"]), f(r["branch_2022"], 0), f(r["c"]),
          r["d_n_pos"], f(r["d"]), f(r["GO"])))
A("")
A("### 3d. SW_ENTRY_P0 (cửa: (a) n_pos ≥ 7 ∧ CI90 lo > 0 ∧ Holm 9; (b) med dDD ≥ −1; (c) med nhánh 2022 ≥ 0; (d) ≥ 3/4 kỳ). Sanity E0X0 v1 %s / v2 %s (ref −0,311 ± 0,03)" %
  (f(P0["v1"]["sanity"]["got"]), f(P0["v2"]["sanity"]["got"])))
A("| ô | thước | n_pos | CI90 | p | α Holm | (a) | (b) med dDD | (c) nhánh 2022 | (d) | PASS | med dCalmar |")
A("|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in sorted(p0["v1"]):
    for m in ("v1", "v2"):
        r = p0[m][c]
        A("| %s | %s | %d | [%s; %s] | %s | %s | %s | %s %s | %s %s | %d/4 %s | %s | %s |" % (c, m, r["n_pos"], f(r["ci90"][0]), f(r["ci90"][1]), f(r["p"]), f(r["holm_alpha"]),
          f(r["a"]), f(r["d_dd_med"], 3), f(r["b"]), f(r["branch_2022"], 0), f(r["c"]), r["d_n_pos"], f(r["d"]), f(r["PASS"]), f(r["dcalmar_med"])))
e1, e2 = p0["v1"]["E0X2"], p0["v2"]["E0X2"]
A("")
A("**E0X2:** ΔCalmar med %s → %s; p %s → %s; α Holm %s → %s (thứ tự Holm v2: %s); CI90 [%s; %s] → [%s; %s]; (b) %s → %s; (c) %s → %s ⇒ PASS %s → %s." %
  (f(e1["dcalmar_med"]), f(e2["dcalmar_med"]), f(e1["p"]), f(e2["p"]), f(e1["holm_alpha"]), f(e2["holm_alpha"]), ",".join(p0_order["v2"][:3]),
   f(e1["ci90"][0]), f(e1["ci90"][1]), f(e2["ci90"][0]), f(e2["ci90"][1]), f(e1["d_dd_med"], 3), f(e2["d_dd_med"], 3), f(e1["branch_2022"], 0), f(e2["branch_2022"], 0),
   f(e1["PASS"]), f(e2["PASS"])))
A("")
A("### 3e. Nền tsx-x14 (thước ngày UTC, DEV < 2024-07-01)")
A("| seed | Calmar v1 | Calmar v2 | maxDD v1 | maxDD v2 |")
A("|---|---|---|---|---|")
for s in SEEDS:
    b = base[s]
    A("| %s | %s | %s | %s | %s |" % (s, f(b["calmar_v1"]), f(b["calmar_v2"]), f(b["maxdd_v1"], 3), f(b["maxdd_v2"], 3)))
A("")
A("## 4. Các nghiên cứu khác dùng thước (grep `gvz_mtm` / `reset_rule_score._work|run_mtm` trong repo + w3)")
A("Các nghiên cứu 10–11/2026 chấm CAGR22/DD22 trên cửa sổ 2022–2024/2025 ⇒ chồng VALIDATION (≥ 2024-07-01, machine-only) ⇒ KHÔNG chấm lại ở đây; "
  "ghi verdict cũ + biên từ result doc. Ảnh hưởng của lỗi lên CAGR chỉ qua equity ở ngày mốc; lên DD phút: GOLIVE_QUARTERLY đo Δ = 0 trên X14.")
A("| nghiên cứu | script | cửa sổ | verdict cũ | biên | trạng thái |")
A("|---|---|---|---|---|---|")
for o in OTHER:
    A("| %s | %s | %s | %s | %s | %s |" % (o["study"], o["script"], o["window"], o["verdict_old"], o["margin"], o["status"]))
A("")
A("**Biên < 20 % cần MASTER quyết (đụng VALIDATION nếu chấm lại):** BTC_BASE (dd_rule −37,8 vs 40 %), R1_S1 C-LIVE (|ΔCAGR22| 1,77 vs 2), TSX_V3_JAVA T25 (R1/R3 sát ngưỡng). "
  "Cả ba đã có quyết định đóng/không áp dụng vì lý do khác.")
A("")
A("## 5. Tệp")
A("- Sửa: `research/gvz/gvz_mtm.py` (`_work_vision_v2`, `use_fix_midnight`), test `research/gvz/test_gvz_mtm_midnight.py`.")
A("- Chấm lại: `research/mtm_fix_1206/rs_score.py` (P1, WT), `rs_d0.py`, `rs_p0.py`, `cmp_wt.py`, `mk_report.py`; JSON thô `~/claude_master/w3/mtm_fix_1206/rs_*.json`.")
A("- Không tune, không biến thể mới, không chạy sim, không push Kaggle, không đụng 242. Không sửa kết quả gốc (D0.json, P0.json, SCORE_P1, WT_SCORE).")
open(OUT + "/MTM_FIX_IMPACT.md", "w").write("\n".join(L) + "\n")
log.info("ghi %s/MTM_FIX_IMPACT.{json,md}; changed=%s", OUT, [s["study"] for s in studies if s["changed"]])
log.info("E0X2 v2 %s", json.dumps(p0["v2"]["E0X2"]))
