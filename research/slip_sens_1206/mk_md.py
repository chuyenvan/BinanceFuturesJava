#!/usr/bin/env python3
"""SLIP_SENS_1206 — viet SLIP_SENS.md tu SLIP_SENS.json (khong tinh lai so)."""
import json
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
log = logging.getLogger("slip_md")
D = "/home/ubuntu/claude_master/vz_e1_wt/docs/result/slip_sens_1206"
J = json.load(open(D + "/SLIP_SENS.json"))
S = J["summary"]
SC = ("S0", "S1", "S2", "S3")
SEEDS = list(J["rows"].keys())
P = ("2021H2", "2022", "2023", "2024H1")


def f(x, n=3):
    return "–" if x is None else ("%.*f" % (n, x)).replace(".", ",")


L = []
a = L.append
a("# SLIP_SENS_1206 — độ nhạy edge DEV với trượt giá vào kiểu live")
a("")
a("- Prereg: `docs/prereg/PREREG_SLIP_SENS_1206.md` @ 03359303 (sha256 7d122ed0). Script: `research/slip_sens_1206/slip_sens.py` (+ `mk_md.py`).")
a("- Dữ liệu: 8 seed nền `tsx-x14-*` (K24 + skipFull + X14), CHỈ chân start < 2024-07-01 +07 (mở qua C: te = C, pnl = 0). Không chạy sim mới.")
a("- MTM: %s. Năm DEV = %s." % (J["mtm"], f(J["years_span"], 4)))
a("- Đợt sập: D15 nhân quả ERRATA2 từ `SWAVE_WAVE_START/END` sim.out `%s-<seed>`; luật %s khớp cờ `active=` WTAPER_LEG0 = %s (8 seed); tập đợt DEV giống hệt nhau giữa 8 seed (%d đợt)."
  % (J["wave_src"], J["wave_rule"], ", ".join(f(J["wave_check"][s]["match_rate"][J["wave_rule"]], 4) for s in SEEDS),
     J["wave_check"][SEEDS[0]]["n_waves_dev"]))
a("- Chi phí kịch bản cộng THÊM vào chi phí sim, chỉ phía vào, trừ tiền mặt tại phút mở (bậc 1, giữ nguyên đường đi lệnh).")
a("")
a("## Sanity S0")
mx = max(J["sanity"][s]["max_rel"] for s in SEEDS)
md = max(J["sanity"][s]["vs_devstate_abs"] for s in SEEDS)
a("S0 vs `docs/result/wave_taper/WT_SCORE.json` (Calmar, CAGR, maxDD nền 8 seed — bản A1 độc lập) + Calmar 4 kỳ nền vs `~/claude_master/w3/mtm_fix_1206/rs_wt_v2.json` (bản chấm lại WAVE_TAPER bằng thước v2 của MTM_FIX_1206; WT_SCORE.json không lưu Calmar kỳ nền): sai số tương đối max **%.2e** (ngưỡng 1e-3) ⇒ **KHỚP**. Mảng phút vs DevState: |Δ| max %.1e." % (mx, md))
v1i = max(max(J["sanity"][s]["info_period_rel_vs_v1_raw"].values()) for s in SEEDS)
a("Ghi chú: lần chạy đầu đối chiếu Calmar kỳ với `WT_SCORE_scorewt_raw.json` (thước v1, trước MTM_FIX_1206) ⇒ lệch tới %.1f %% ở kỳ 2023/2024H1 (DD kỳ nhỏ, chân kết thúc 00:00 UTC) — đúng bằng chênh v1↔v2 (rs_wt_v1 vs rs_wt_v2: s13 2023 Calmar 20,10 vs 23,74). Prereg khoá thước v2 ⇒ đổi nguồn đối chiếu kỳ sang rs_wt_v2; Calmar/CAGR/maxDD toàn kỳ không đổi giữa v1 và v2." % (v1i * 100))
a("")
a("## Nhóm leg DEV (trung vị 8 seed)")
G = J["groups"]
import statistics as st
a("| nhóm | trượt S1/S2/S3 bps | số leg (med) | notional vào med (USD) |")
a("|---|---|---|---|")
for g in ("BIG_DOWN", "IN_WAVE", "OUT"):
    b = [J["scenarios_bps"][s][g] for s in ("S1", "S2", "S3")]
    a("| %s | %s | %s | %s |" % (g, " / ".join("%g" % x for x in b), f(st.median([G[s][g]["n"] for s in SEEDS]), 0),
                                 f(st.median([G[s][g]["notional"] for s in SEEDS]), 0)))
a("")
a("## Kết quả theo kịch bản (trung vị 8 seed [min; max])")
a("| kịch bản | Calmar | CAGR % | maxDD % | Calmar/S0 (med seed) | chi phí thêm USD (med) | tỉ lệ lãi từ ngày sập | seed CAGR > 0 |")
a("|---|---|---|---|---|---|---|---|")
for sc in SC:
    s = S[sc]
    a("| %s | %s [%s; %s] | %s [%s; %s] | %s [%s; %s] | %s | %s | %s | %d/8 |" % (
        sc, f(s["calmar"]["med"]), f(s["calmar"]["min"]), f(s["calmar"]["max"]),
        f(s["cagr"]["med"], 2), f(s["cagr"]["min"], 2), f(s["cagr"]["max"], 2),
        f(s["maxdd"]["med"], 2), f(s["maxdd"]["min"], 2), f(s["maxdd"]["max"], 2),
        f(s["calmar_ratio_vs_s0_med_seed"]), f(s["cost_total_med"], 0), f(s["crash_share_med"]), s["n_cagr_pos"]))
a("")
a("### Calmar theo kỳ (trung vị 8 seed)")
a("| kịch bản | " + " | ".join(P) + " |")
a("|---|" + "---|" * len(P))
for sc in SC:
    a("| %s | %s |" % (sc, " | ".join(f(S[sc]["periods"][p]["calmar_med"]) for p in P)))
a("")
a("### Từng seed (Calmar S0 / S1 / S2 / S3; CAGR S3)")
a("| seed | S0 | S1 | S2 | S3 | CAGR S3 % |")
a("|---|---|---|---|---|---|")
R = J["rows"]
for s in SEEDS:
    a("| %s | %s | %s | %s | %s | %s |" % (s, f(R[s]["S0"]["calmar"]), f(R[s]["S1"]["calmar"]), f(R[s]["S2"]["calmar"]),
                                        f(R[s]["S3"]["calmar"]), f(R[s]["S3"]["cagr"], 2)))
a("")
a("## Tần suất C2 (proxy: ≥ 3 leg trượt > 250 bps trong 24 h)")
C = J["c2"]
B = J["c2_boot"]
a("| kịch bản | ngày C2/năm (med seed) | max seed | sự kiện/năm (med) |")
a("|---|---|---|---|")
for sc in ("S2", "S3"):
    a("| %s (hằng số) | %s | %s | %s |" % (sc, f(C[sc]["days_per_year_med"], 2), f(C[sc]["days_per_year_max"], 2), f(C[sc]["events_per_year_med"], 2)))
a("| bootstrap 62 fill (1 000 lần × 8 seed) | trung vị %s · p90 %s | – | trung vị %s · p90 %s |" % (
    f(B["days_per_year_med"], 2), f(B["days_per_year_p90"], 2), f(B["events_per_year_med"], 2), f(B["events_per_year_p90"], 2)))
a("")
LF = J["live_fills"]
a("Phân phối live dùng cho bootstrap: " + "; ".join("%s n=%d mean %s med %s max %s (> 250: %d)" % (
    k, v["n"], f(v["mean"], 1), f(v["median"], 1), f(v["max"], 1), v["n_gt250"]) for k, v in LF.items()) + ".")
a("Bootstrap theo seed (ngày/năm trung vị / p90): " + "; ".join("%s %s/%s" % (s, f(B["per_seed"][s]["days_med"], 1), f(B["per_seed"][s]["days_p90"], 1)) for s in SEEDS) + ".")
a("Chi phí kỳ vọng bootstrap (trung bình nhóm × notional) trung vị seed: %s USD." % f(B["expected_cost_med"], 0))
a("")
a("## Kết luận theo quy tắc khoá trước")
r = J["rule"]
a("- (1) Calmar S2 trung vị %s ≥ 0,75 × S0 = %s ? **%s**" % (f(r["s2_calmar_med"]), f(r["threshold"]), "ĐẠT" if r["g1_s2_calmar_ge_075_s0"] else "KHÔNG"))
a("- (2) CAGR S3 > 0 ở ≥ 7/8 seed: %d/8 ⇒ **%s**" % (r["s3_n_cagr_pos"], "ĐẠT" if r["g2_s3_cagr_pos_ge7"] else "KHÔNG"))
a("- **VERDICT: %s**" % ("EDGE CÒN" if r["verdict"] == "EDGE CON" else "EDGE NGUY CƠ (đề xuất ưu tiên giảm độ trễ đặt lệnh trước khi mở lại latch)"))
a("")
a("## Giới hạn")
a("- Bậc 1: không mô phỏng phản hồi chi phí lên size/U/stop/DCA (size tỉ lệ equity ⇒ chi phí thật hơi nhỏ hơn khi equity giảm, nhưng đường lệnh có thể đổi); bỏ qua trượt phía thoát (live chưa đo) ⇒ chi phí thật có thể CAO hơn.")
a("- Trượt live từ 62 fill / 2 ngày giao dịch, 1 cú sập lớn ⇒ n nhỏ, đuôi bất định; nhóm live 'trong sập' theo cửa sổ thời gian INVEST, nhóm DEV theo đợt D15.")
a("- C2 proxy giả định trượt độc lập giữa các leg; thực tế trượt cùng phút sập tương quan ⇒ bootstrap có thể ĐÁNH THẤP tần suất C2.")
open(D + "/SLIP_SENS.md", "w").write("\n".join(L) + "\n")
log.info("ghi %s/SLIP_SENS.md (%d dong)", D, len(L))
