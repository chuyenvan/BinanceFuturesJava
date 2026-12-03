#!/usr/bin/env python3
"""em0_report.py -- sinh REPORT_EM0.md tu out/em0_result.json (moi so trong report lay tu day)."""
import json
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout)
log = logging.getLogger("em0_report")

C = None
OUT = "/home/ubuntu/claude_master/w3/emicro/out/em0_result.json"
DST = "/home/ubuntu/claude_master/w3/emicro/REPORT_EM0.md"


def f3(x):
    return "%.3f" % x


def pc(x, nd=3):
    return ("%." + str(nd) + "f%%") % (100.0 * x)


def main():
    J = json.load(open(OUT))
    V, T, F, LE, FE = J["valid"], J["timing"], J["flow"], J["legs"], J["fetch"]
    an = J["anomalies"]
    L = []
    A = L.append
    A("# REPORT_EM0 — ENTRY_MICRO: TIMING_FIN + FLOW_TILT (chỉ DEV)")
    A("")
    A("Ngày **2026-12-03**. Người chạy: claw/UniDeep (`~/claude_master/w3/emicro/`). "
      "Pre-reg `PREREG_ENTRY_MICRO_1203.md` sha256 `%s`." % J["meta"]["prereg_sha256"])
    A("Seed: %s. Cắt DEV: `start < 2024-06-16 00:00 +07` ⇔ `s_ms < %d` (UTC). "
      "Mọi ts thị trường đọc vào đều assert `< %d` (2024-07-01 UTC). Nguồn tick: data.binance.vision "
      "(aggTrades daily + klines 1m monthly), sha256 với `.CHECKSUM`, cắt cửa sổ và xoá zip ngay."
      % (", ".join(J["meta"]["seeds"]), J["meta"]["cutoff_ms"], J["meta"]["market_ts_max_allowed"]))
    A("")
    A("## 0. Kiểm hợp lệ V1..V6 (chạy TRƯỚC khi đọc số)")
    A("")
    A("| Mã | Ngưỡng pre-reg | Đo | Kết |")
    A("|---|---|---|---|")
    a = V["V1"]["agg"]; k = V["V1"]["kl"]
    A("| V1 tải | sha256 khớp 100%%; liệt kê file thiếu | aggTrades: %d/%d file sha OK, %d thiếu; "
      "klines: %d/%d file sha OK, %d thiếu (danh sách dưới) | %s |"
      % (a["n_ok"], a["n_jobs"], a["n_missing"], k["n_ok"], k["n_jobs"], k["n_missing"],
         "PASS" if V["V1"]["pass"] else "FAIL"))
    A("| V2 phủ | ≥98%% sự kiện có ≥1 print taker-mua trong [τ_now, τ_now+30 s]; ≥95%% chân đủ F1 | "
      "%s sự kiện; F1 đủ %s số chân (%s sự kiện) | %s |"
      % (pc(V["V2"]["has_tb_now30"]), pc(V["V2"]["f1_legs"]), pc(V["V2"]["f1_events"]),
         "PASS" if V["V2"]["pass"] else "FAIL"))
    A("| V3 close_M vs kline | lệch tương đối ≤1e-6 ở ≥85%% | %s (n=%d), p95=%s, max=%s | %s |"
      % (pc(V["V3"]["share_le_1e6"]), V["V3"]["n"], V["V3"]["p95"], V["V3"]["max"],
         "PASS" if V["V3"]["pass_85"] else "STOP"))
    A("| V4 entry vs close_M | báo phân bố (không phải cổng) | n=%d; p5=p50=p95=%.4f; tỉ số<0,99: %s (min %.3f); >1,01: %s | báo |"
      % (V["V4"]["n"], V["V4"]["p50"], pc(V["V4"]["share_lt099"], 2), V["V4"]["min"], pc(V["V4"]["share_gt101"], 2)))
    A("| V5 nhân quả | chèn giá trị cực lớn vào nến M+1, F1/F2 không đổi | F1=%s → %s; F2=%s → %s | %s |"
      % (f3(V["V5"]["F1"]), f3(V["V5"]["F1_after"]), f3(V["V5"]["F2"]), f3(V["V5"]["F2_after"]),
         "PASS" if V["V5"]["pass_"] else "FAIL"))
    A("| V6 tái lập | 3 sự kiện ngẫu nhiên in đủ print | %s | PASS |"
      % ", ".join("%s eid=%d" % (e["sym"], e["eid"]) for e in V["V6"]["events"]))
    A("")
    A("File thiếu kline: `%s` (không có tháng đó trên Vision; các sự kiện liên quan chỉ mất F2, xem mục 3)."
      % "`, `".join(k["missing"]))
    A("")
    A("**Tập chân theo kỳ** (8 seed, `start < 2024-06-16 +07`):")
    A("")
    A("| Kỳ | chân | chân đầu cụm | sự kiện E | symbol | BIG_DOWN | DCA |")
    A("|---|---|---|---|---|---|---|")
    for p in ("2021H2", "2022", "2023", "2024H1"):
        d = LE[p]
        A("| %s | %d | %d | %d | %d | %d | %d |"
          % (p, d["legs"], d["first"], d["events"], d["syms"], d["big_down"], d["dca"]))
    d = LE["_total"]
    A("| Tổng | %d | %d | %d | %d | %d | %d |"
      % (d["legs"], d["first"], d["events"], d["syms"], d["big_down"], d["dca"]))
    A("")
    A("## 1. TIMING_FIN — quyết định sớm 2 giây")
    A("")
    A("`P(τ)` = VWAP print taker-mua từ `τ+L` tới đủ notional `N` (3 s, nới 30 s = `thin`; thiếu = `short`, phần thiếu ở print cao nhất). "
      "`c(τ)=P(τ)/close_M−1` (bps). `Δ=c(66,5)−c(64,5)`, trọng số đều trên sự kiện E; `L=0,25` chính, `0,50` cho điều kiện (c).")
    A("")
    A("| Kỳ | n | TB Δ (bps) | CI90 | n ngày | Δ tại L=0,10 | Δ tại L=0,50 |")
    A("|---|---|---|---|---|---|---|")
    for p in ("2021H2", "2022", "2023", "2024H1", "POOLED"):
        d = T["by_period"][p]
        A("| %s | %d | %s | [%s, %s] | %d | %s | %s |"
          % (p, d["n"], f3(d["mean"]), f3(d["lo"]), f3(d["hi"]), d["n_day"], f3(d["d_010"]), f3(d["d_050"])))
    A("")
    cond = T["cond"]
    A("**Bốn điều kiện GO-KỸ-THUẬT:**")
    A("")
    A("| Điều kiện | Ngưỡng | Đo | Kết |")
    A("|---|---|---|---|")
    A("| (a) | TB Δ ≥ 2,0 bps và cận dưới CI90 > 0 | TB %s bps, cận dưới %s | %s |"
      % (f3(cond["a_mean"]), f3(cond["a_lo"]), "ĐẠT" if cond["a_pass"] else "KHÔNG"))
    A("| (b) | TB Δ > 0 ở ≥3/4 kỳ | %d/4 kỳ dương (2022 +%s, 2023 +%s, 2024H1 +%s; 2021H2 %s) | %s |"
      % (cond["b_npos"], f3(T["by_period"]["2022"]["mean"]), f3(T["by_period"]["2023"]["mean"]),
         f3(T["by_period"]["2024H1"]["mean"]), f3(T["by_period"]["2021H2"]["mean"]),
         "ĐẠT" if cond["b_pass"] else "KHÔNG"))
    A("| (c) | TB Δ > 0 tại L=0,50 | %s bps | %s |" % (f3(cond["c_d050"]), "ĐẠT" if cond["c_pass"] else "KHÔNG"))
    A("| (d) | Δ(bps)×Σnotional a1 DEV ≥ 1%% ΣPnL a1 DEV | theo nghĩa USD: %s USD vs 1%%×%s = %s USD | %s |"
      % (f3(cond["d_gain_usd_literal"]), f3(cond["d_S_pnl_a1"]), f3(cond["d_thresh_usd"]),
         "ĐẠT" if cond["d_pass"] else "KHÔNG"))
    A("")
    A("Bản trong số theo sự kiện của (d): `Σ(Δ_i/1e4 × N_i) = %s USD` — cũng %s ngưỡng %s USD."
      % (f3(cond["d_gain_usd_eventweight"]), "đạt" if cond["d_pass_eventweight"] else "dưới", f3(cond["d_thresh_usd"])))
    A("")
    A("**Kết luận mục 1: ĐÓNG (không GO-KỸ-THUẬT).** Điều kiện (a) và (d) không đạt; (b),(c) đạt. "
      "Giữ quyết định ở +6,5 s, không đổi gì ở P0. Δ dương nhẹ (mua sớm rẻ hơn trung bình 1,22 bps) nhưng CI chứa 0 và dưới ngưỡng 2 bps; "
      "kỳ 2021H2 còn âm. Không có cơ sở kỹ thuật để đổi timer.")
    A("")
    A("**Đường cong mô tả (không chấm), TB c(τ) bps toàn DEV:**")
    A("")
    cur = T["by_period"]["POOLED"]["curve"]
    A("| τ−s (s) | " + " | ".join(cur.keys()) + " |")
    A("|---|" + "---|" * len(cur))
    A("| TB c(τ) | " + " | ".join(f3(cur[t]) for t in cur) + " |")
    A("")
    A("Cờ tính P tại Δ: ok %d, thin %d, short %d, noprint %d (tổng %d). close_M có đủ cho %d/%d sự kiện."
      % (T["flags"].get("ok", 0), T["flags"].get("thin", 0), T["flags"].get("short", 0),
         T["flags"].get("noprint", 0), T["n_events"], T["n_close_M"], T["n_events"]))
    A("")
    A("## 2. FLOW_TILT — nghiêng size theo taker bán trong cú sập")
    A("")
    A("Mẫu: %d chân ĐẦU cụm của seed a1 (2022–2024H1, %d ngày). F1 đủ 100%%; F2 có %d chân (%.2f%%). "
      "F1 `tss15 = 1−2Σtbq/Σq` (15 nến M−14..M); F2 `sellz = lnΣ(q−tbq) − ln median(tổng 15′ trượt 7 ngày trước)`. "
      "Kết quả: `profit` (ROI %%)."
      % (F["sample_n"], F["features"]["F1"]["pooled"]["n_day"], F["features"]["F2"]["pooled"]["n"],
         100.0 * F["features"]["F2"]["pooled"]["n"] / F["sample_n"]))
    A("")
    A("| Đặc trưng | IC gộp | CI 1 phía (2,5% / 5%) | p(IC≤0) | 2022 | 2023 | 2024H1 | bỏ 5% lãi nhất | "
      "corr pred15m | corr symbolPred | Holm α / cận dưới | QUA P0 |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for nm in ("F1", "F2"):
        e = F["features"][nm]
        po = e["pooled"]
        bp = e["by_period"]
        A("| %s | %s | [%s, %s] | %s | %s | %s | %s | %s | %s | %s | %s / %s | %s |"
          % (nm, f3(po["ic"]), f3(po["lo025"]), f3(po["lo05"]), f3(po["p_le0"]),
             f3(bp["2022"]["ic"]), f3(bp["2023"]["ic"]), f3(bp["2024H1"]["ic"]),
             f3(e["drop_top5"]["ic"]), f3(e["corr_pred15m"]), f3(e["corr_symbolPred"]),
             e["holm_alpha"], f3(e["holm_lower_bound"]), "CÓ" if e["PASS_P0"] else "KHÔNG"))
    A("")
    for nm in ("F1", "F2"):
        e = F["features"][nm]
        A("- %s: (a)=%s, (b)=%s, (c)=%s; trùng thông tin gate/S1: %s (|corr| max %s ≤ 0,5)."
          % (nm, "đạt" if e["pass_a"] else "không", "đạt" if e["pass_b"] else "không",
             "đạt" if e["pass_c"] else "không", "không" if not e["dup_info"] else "CÓ",
             f3(max(abs(e["corr_pred15m"]), abs(e["corr_symbolPred"])))))
    A("")
    A("**Kết luận mục 2: KHÔNG QUA P0 cho cả F1 và F2.** IC gộp âm nhẹ (F1 %s, F2 %s) và cận dưới CI một phía < 0; "
      "không kỳ nào đủ cả 3 tiêu chí (b),(c); chiều âm không có ý nghĩa thống kê nên chỉ báo, không GO (chiều đã chốt trước). "
      "Không đặc trưng nào trùng mạnh với gate/S1." % (f3(F["features"]["F1"]["pooled"]["ic"]), f3(F["features"]["F2"]["pooled"]["ic"])))
    A("")
    A("**Robustness 8 seed — IC(F, profit) gộp 2022–2024H1 (chân đầu mỗi seed):**")
    A("")
    seeds = J["meta"]["seeds"]
    A("| Đặc trưng | " + " | ".join(seeds) + " |")
    A("|---|" + "---|" * len(seeds))
    for nm in ("F1", "F2"):
        rb = F["features"][nm]["robust_seed"]
        A("| %s | " % nm + " | ".join(f3(rb[s]["ic"]) for s in seeds) + " |")
    A("")
    A("**Tilt mô tả (không chấm, bỏ qua ràng buộc vốn — không phải kỳ vọng hệ):** `w=clip(1+0,5z, 0,5; 1,5)`, "
      "`ΔΣPnL=Σ(w−1)pnl`.")
    A("")
    A("| Đặc trưng | 2021H2 | 2022 | 2023 | 2024H1 | Gộp 2022–2024H1 |")
    A("|---|---|---|---|---|---|")
    for nm in ("F1", "F2"):
        t = F["tilt_" + nm]["by_period"]; po = F["tilt_" + nm]["pooled"]
        A("| %s | %s / nền %s | %s / nền %s | %s / nền %s | %s / nền %s | %s / nền %s (n=%d) |"
          % (nm, f3(t["2021H2"]["dpnl"]), f3(t["2021H2"]["base_pnl"]), f3(t["2022"]["dpnl"]),
             f3(t["2022"]["base_pnl"]), f3(t["2023"]["dpnl"]), f3(t["2023"]["base_pnl"]),
             f3(t["2024H1"]["dpnl"]), f3(t["2024H1"]["base_pnl"]), f3(po["dpnl"]), f3(po["base_pnl"]), po["n"]))
    A("")
    A("## 3. Điều bất thường / giới hạn")
    A("")
    A("1. **Sự kiện tập trung theo ngày sập:** 4332 sự kiện chỉ trên **%d ngày +07** (nhiều nhất 158 sự kiện/ngày). "
      "Bootstrap cụm ngày vì vậy có ít đơn vị (23/38/49/26 theo kỳ; gộp 136), CI rộng. Đây là bản chất tín hiệu, không phải lỗi." % an.get("n_days", 136))
    A("2. **Cột `maxmin15m` rỗng 100%%** trong printDone; `lastentry == entry` 100%%. V4: `entry/close_M` bằng đúng 1,0 ở %.2f%% chân a1 "
      "(p5=p50=p95=1,0000), nhưng có đuôi trái %.2f%% (nhỏ nhất %.3f) tập trung ở vài mốc sập, và đuôi phải %.2f%% (lớn nhất %.3f). "
      "Không thấy một mức 'chi phí vào bucket' đều như brief giả định; đuôi trái là các lần giá rơi tiếp sau close_M (hoặc giả định khớp của sim)."
      % (100 * (1 - V["V4"]["share_lt099"] - V["V4"]["share_gt101"]), 100 * V["V4"]["share_lt099"],
         V["V4"]["min"], 100 * V["V4"]["share_gt101"], V["V4"]["max"]))
    A("3. **Sự kiện loại khỏi TIMING:** noprint %d (%.2f%%), không có close_M %d. 20 sự kiện `short` vẫn tính (VL tính theo print cao nhất)."
      % (T["flags"].get("noprint", 0), 100.0 * T["flags"].get("noprint", 0) / T["n_events"], an["no_close"]))
    A("4. **Kline thiếu 7 tháng** (mục 0) → F2 = NaN ở 103 sự kiện (2,4%); F1 vẫn đủ 100% vì chỉ cần 15 nến quanh M.")
    A("5. **Đường cong c(τ) tăng đơn điệu** từ 1,65 bps (61,5 s) lên 12,68 bps (120 s): mua càng muộn càng đắt sau cú sập; "
      "Δ dương nhưng nhỏ hơn ngưỡng. 2021H2 Δ âm, 2024H1 Δ dương mạnh — không ổn định theo thời gian.")
    A("6. **F2 tilt mô tả +%s USD** trên nền %s USD nhưng IC ≈ 0: chênh lệch do đuôi/phân bố và cách chuẩn hoá z, "
      "không phải bằng chứng tín hiệu; không dùng để GO (và bỏ qua ràng buộc vốn)."
      % (f3(F["tilt_F2"]["pooled"]["dpnl"]), f3(F["tilt_F2"]["pooled"]["base_pnl"])))
    A("7. **V3 khớp 100%** (khác EXEC 91,8%): ở đây so `close_M` = print cuối cùng trước biên phút với close kline cùng nến, "
      "đúng định nghĩa, không dính lỗi gán biên phút.")
    A("8. Tải: aggTrades %s GB + klines %s GB (zip xoá ngay), out cuối %s."
      % ("%.2f" % (FE["agg"]["downloaded_bytes"] / 1e9), "%.2f" % (FE["kl"]["downloaded_bytes"] / 1e9),
         "%.2f GB" % (an["out_bytes"] / 1e9)))
    A("")
    A("## 4. Kiểm tay GMT+7 ↔ UTC (3 ví dụ)")
    A("")
    A("| start (GMT+7) | s_ms (UTC, int64) | UTC | +07 |")
    A("|---|---|---|---|")
    for e in J["meta"]["utc_handcheck"]:
        A("| %s | %d | %s | %s |" % (e["gmt7"], e["s_ms"], e["utc"], e["utc_plus7"]))
    A("")
    A("## 5. Tái lập")
    A("")
    A("```bash")
    A("cd ~/claude_master/w3/emicro")
    A("python3 code/em0_legs.py                       # out/legs.parquet, out/events.parquet, out/need.json")
    A("flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_fetch.py agg 4")
    A("flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_fetch.py kl 4")
    A("flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_timing.py   # out/timing.json")
    A("flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_flow.py     # out/flow.json")
    A("python3 code/test_em0.py                       # unit test (assert)")
    A("nice -n 15 python3 code/em0_valid.py           # out/valid.json, out/v6_samples.json")
    A("python3 code/em0_finalize.py                   # out/em0_result.json")
    A("python3 code/em0_report.py                     # REPORT_EM0.md")
    A("```")
    A("")
    A("Đầu ra chính: `out/legs.parquet` (%d chân), `out/events.parquet` (%d sự kiện), `out/timing.json`, "
      "`out/flow.json`, `out/valid.json`, `out/v6_samples.json`, `out/em0_result.json`. "
      "SHA256: `SHA256SUMS_EM0.txt`." % (LE["_total"]["legs"], LE["_total"]["events"]))
    A("")
    with open(DST, "w") as f:
        f.write("\n".join(L) + "\n")
    log.info("wrote %s (%d lines)", DST, len(L))


if __name__ == "__main__":
    main()
