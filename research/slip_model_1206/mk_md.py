#!/usr/bin/env python3
"""Sinh docs/result/slip_model_1206/SLIP_MODEL.md tu SLIP_MODEL.json (chi so tong hop, khong dong du lieu co ngay)."""
import json
import logging
import sys

OUT = "/home/ubuntu/claude_master/vz_e1_wt/docs/result/slip_model_1206"
log = logging.getLogger("mk_md")


def f(x, n=2):
    if x is None:
        return "—"
    return ("{:,.%df}" % n).format(x).replace(",", " ").replace(".", ",")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    j = json.load(open(OUT + "/SLIP_MODEL.json"))
    fit, S, R, mdl = j["fit"], j["summary"], j["rule"], j["model"]
    cal = fit["calibration"]
    L = []
    A = L.append
    A("# SLIP_MODEL_1206 — công thức trượt vào theo biến động tương đối tại phút vào, áp từng leg DEV — 06/12/2026")
    A("")
    A("- Prereg: `docs/prereg/PREREG_SLIP_MODEL_1206.md` @ 4423ee8e (sha256 4f740573…). Script: `research/slip_model_1206/fetch_bars.py`, `slip_model.py`, `mk_md.py`. Số máy: `SLIP_MODEL.json`.")
    A("- Phép đo này THAY cách gán trượt theo nhóm thô của SLIP_SENS_1206 (92477dd0, A1 cfce7db8) theo yêu cầu owner; báo CẢ HAI, không chọn cái đẹp hơn.")
    A("- VALIDATION: chỉ leg start < 2024-07-01 +07; nến Vision chỉ giữ ts < C (assert). Dữ liệu 2026 chỉ dùng cho đúng 62 nến của fill pilot (hiệu chuẩn chi phí khớp).")
    A("")
    VN = {"EDGE CON": "EDGE CÒN", "EDGE NGUY CO": "EDGE NGUY CƠ"}
    A("## Kết luận theo quy tắc khoá trước: **%s**" % VN.get(R["verdict"], R["verdict"]))
    A("- (1) Calmar trung vị C = %s %s 0,75 × S0 = %s ⇒ %s." % (f(R["c_calmar_med"], 4), "≥" if R["g1_c_calmar_ge_075_s0"] else "<", f(R["threshold"], 4), "ĐẠT" if R["g1_c_calmar_ge_075_s0"] else "KHÔNG ĐẠT"))
    A("- (2) CAGR U > 0 ở %d/8 seed ⇒ %s." % (R["u_n_cagr_pos"], "ĐẠT" if R["g2_u_cagr_pos_ge7"] else "KHÔNG ĐẠT"))
    A("- SLIP_SENS (nhóm thô) kết luận: %s." % VN.get(R["slip_sens_verdict"], R["slip_sens_verdict"]))
    A("")
    A("## Dữ liệu")
    fm = j["fill_missing"]
    A("- 62 fill pilot: có nến %d/62 (thiếu %d), nguồn %s. Căn nến |ref/close−1| ≤ 1 bps: %s (median %s bps, max %s bps)." % (
        62 - fm["n"], fm["n"], fm["src"], f(j["fill_align"]["rate_le_1bps"], 3), f(j["fill_align"]["median_bps"], 3), f(j["fill_align"]["max_bps"], 2)))
    dv = j["fetch"]["dev"]
    A("- DEV: nến Binance Vision monthly futures/um tải vào bộ nhớ (sim đọc `wfo-ticker-*` trên Kaggle — Oracle không còn ticker cục bộ; MTM DEV dùng Vision kline1m `vz-kline1m` = cùng nguồn data.binance.vision). Cần %d nến (2 ứng viên) / %d cặp sym-tháng; lấy được %d; nguồn %s; bảng `~/claude_master/w3/slip_model_1206/dev_bars.parquet`." % (
        dv["n_need"], dv["n_pairs"], dv["n_got"], dv["src"]))
    A("- Kiểm cùng nguồn (khớp tuyệt đối rel ≤ 1e-9): " + "; ".join("%s %d/%d (%s)" % (k, v["n_match"], v["n"], f(v["rate"], 4)) for k, v in dv["same_source_check"].items()))
    al = j["dev_align"]
    A("- Căn nến DEV (|entry/close−1| ≤ 2 bps): " + "; ".join("%s %s (có nến %d/%d)" % (k, f(v["rate_le_2bps"], 4), v["n_bar"], v["n"]) for k, v in al["cands"].items()) + " ⇒ chọn **%s**." % al["chosen"])
    A("- Leg thiếu nến (thay trung vị nhóm): " + ", ".join("%s %d" % (s, v["n_missing"]) for s, v in j["dev_bars"].items()) + "; part kẹp 1,0: " + ", ".join("%s %d" % (s, v["part_clipped"]) for s, v in j["dev_bars"].items()) + ".")
    A("- Sanity S0 vs SLIP_SENS S0 (Calmar/CAGR/maxDD từng seed): max rel %s ⇒ %s." % ("%.1e" % j["sanity_vs_slip_sens_S0"]["max_rel"], "ĐẠT" if j["sanity_vs_slip_sens_S0"]["ok"] else "KHÔNG ĐẠT"))
    A("")
    A("## Fit trên 62 fill")
    ff = j["fill_feat"]
    A("- vol_rel (bps) fill: min %s · median %s · p90 %s · max %s; part: median %s · p90 %s · max %s (kẹp %d)." % (
        f(ff["vol_rel"]["min"], 1), f(ff["vol_rel"]["med"], 1), f(ff["vol_rel"]["p90"], 1), f(ff["vol_rel"]["max"], 1),
        "%.2e" % ff["part"]["med"], "%.2e" % ff["part"]["p90"], "%.2e" % ff["part"]["max"], ff["part_clipped"]))
    A("- Spearman(vol_rel, slip) = %s (p %s); Spearman(part, slip) = %s (p %s)." % (
        f(fit["spearman_vol_rel"]["rho"], 3), "%.1e" % fit["spearman_vol_rel"]["p"], f(fit["spearman_part"]["rho"], 3), "%.1e" % fit["spearman_part"]["p"]))
    A("")
    A("| mô hình | QR q0,5 (a, b, c) | QR q0,8 (a, b, c) | pseudo-R² q0,5 | OLS (a, b, c) | OLS R² | MAE LOO q0,5 |")
    A("|---|---|---|---|---|---|---|")
    for m in ("M1", "M2"):
        x = fit[m]
        fmt = lambda d: " / ".join(("%.4g" % v) for v in d.values())
        A("| %s | %s | %s | %s | %s | %s | %s |" % (m, fmt(x["q50"]), fmt(x["q80"]), f(x["q50_prsq"], 3), fmt(x["ols"]), f(x["ols_r2"], 3), f(x["mae_loo_q50"], 2)))
    A("")
    A("- MAE LOO M2/M1 = %s (ngưỡng ≤ 0,90) ⇒ chọn **%s**." % (f(fit["mae_loo_ratio_M2_over_M1"], 3), fit["chosen"]))
    c, u = mdl["central"], mdl["upper"]
    term = lambda d: "%.3f + %.4f·vol_rel" % (d["a"], d["b_vol_rel"]) + (" + %.1f·part" % d["c_part"] if "c_part" in d else "")
    A("- **Central (C): slip = max(0, %s) bps**; **Upper (U, q0,8): slip = max(0, %s) bps**." % (term(c), term(u)))
    A("")
    A("Hiệu chuẩn theo nhóm (bps):")
    A("")
    A("| nhóm | n | thực TB | thực median | dự báo C in-sample TB | median | dự báo LOO TB | C kẹp 0 TB | U kẹp 0 TB | tỉ lệ ≤ U |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for g in ("BIG_DOWN", "IN_WAVE", "OUT", "ALL"):
        x = cal[g]
        A("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (g, x["n"], f(x["act_mean"], 1), f(x["act_med"], 1), f(x["pred_in_mean"], 1),
                                                         f(x.get("pred_in_med"), 1), f(x["pred_loo_mean"], 1), f(x["pred_c_floor0_mean"], 1),
                                                         f(x["pred_u_floor0_mean"], 1), f(x["share_below_upper"], 2)))
    A("")
    A("## Kết quả DEV (8 seed, trung vị [min; max])")
    A("")
    A("| kịch bản | Calmar | CAGR % | maxDD % | Calmar/S0 | 2021H2 | 2022 | 2023 | 2024H1 | chi phí thêm USD | lãi ngày sập | seed CAGR>0 |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for sc, nm in (("S0", "S0 (như sim)"), ("SLIP_SENS_S2", "SLIP_SENS S2 (nhóm thô)"), ("C", "C (central)"), ("U", "U (upper q0,8)")):
        x = S[sc]
        mm = lambda k, n=4: "%s [%s; %s]" % (f(x[k]["med"], n), f(x[k]["min"], n), f(x[k]["max"], n))
        A("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %d/8 |" % (
            nm, mm("calmar"), mm("cagr", 2), mm("maxdd", 2), f(x.get("calmar_ratio_vs_s0_med_seed"), 3),
            *[f(x["periods"][p]["calmar_med"], 3) for p in ("2021H2", "2022", "2023", "2024H1")],
            f(x.get("cost_total_med"), 0), f(x.get("crash_share_med"), 3), x["n_cagr_pos"]))
    A("")
    A("- Trượt TB có trọng số notional DEV: C %s bps, U %s bps (SLIP_SENS S2 gán 127/64/12)." % (f(S["C"]["slip_ntl_wavg_bps_med"], 1), f(S["U"]["slip_ntl_wavg_bps_med"], 1)))
    A("")
    A("## Phân phối dự báo trên DEV (gộp 8 seed)")
    A("")
    A("| đại lượng | nhóm | n | median | p90 | p99 | TB |")
    A("|---|---|---|---|---|---|---|")
    for sc in ("C", "U", "vol_rel", "part"):
        for g in ("BIG_DOWN", "IN_WAVE", "OUT", "ALL"):
            x = j["dev_dist"][sc][g]
            nd = 4 if sc == "part" else 1
            A("| %s | %s | %d | %s | %s | %s | %s |" % (sc, g, x["n"], f(x["med"], nd), f(x["p90"], nd), f(x["p99"], nd), f(x["mean"], nd)))
    ex = j["dev_dist"]["extrapolation"]
    A("")
    A("- Ngoại suy: %s leg DEV có vol_rel > max fill; %s leg có part > max fill." % (f(ex["share_vol_rel_gt_live_max"] * 100, 1) + " %", f(ex["share_part_gt_live_max"] * 100, 1) + " %"))
    A("")
    A("## C2 proxy (ngày/năm)")
    b = j["c2"]["boot"]
    A("- Luật đúng chữ (rút kinh nghiệm m1 A1 SLIP_SENS): ngày +07 của thời điểm MỞ BẤT KỲ leg t mà ≥ 3 leg có slip_sim > 250 bps trong (t − 24 h, t].")
    A("- Bootstrap (central + residual 62 fill, 1 000 × 8 seed): trung vị **%s** · p90 **%s** ngày/năm; sự kiện trung vị %s · p90 %s /năm." % (
        f(b["days_per_year_med"]), f(b["days_per_year_p90"]), f(b["events_per_year_med"]), f(b["events_per_year_p90"])))
    A("- Trung vị từng seed: " + ", ".join("%s %s" % (s, f(v["days_med"])) for s, v in b["per_seed"].items()) + ".")
    A("- Tham khảo: luật cũ SLIP_SENS (chỉ xét lúc mở leg > 250) med %s · p90 %s; tất định C %s, U %s ngày/năm (trung vị seed)." % (
        f(b["info_old_rule_days_med"]), f(b["info_old_rule_days_p90"]), f(j["c2"]["deterministic"]["C"]["days_per_year_med"]), f(j["c2"]["deterministic"]["U"]["days_per_year_med"])))
    A("")
    A("## Nhận xét (mô tả, không phải cửa)")
    A("- Theo công thức, trượt central DEV TB trọng số notional %s bps (SLIP_SENS S2 ≈ 64 bps TB nhóm) ⇒ C nhẹ hơn S2; U (q0,8) nặng hơn S2: Calmar/S0 = %s (< 0,75 nếu dùng U thay C — quy tắc khoá dùng C cho cửa 1, U chỉ cho cửa 2)." % (f(S["C"]["slip_ntl_wavg_bps_med"], 1), f(S["U"]["calmar_ratio_vs_s0_med_seed"], 3)))
    A("- Hiệu chuẩn: central khớp TB nhóm BIG_DOWN/ngoài sập; nhóm trong sập dự báo thấp hơn thực (TB %s vs %s bps) và chỉ %s fill ≤ U (kỳ vọng 0,8) ⇒ công thức chỉ theo vol_rel chưa bắt hết drift trong sập." % (f(cal["IN_WAVE"]["pred_in_mean"], 1), f(cal["IN_WAVE"]["act_mean"], 1), f(cal["IN_WAVE"]["share_below_upper"], 2)))
    A("- Pseudo-R² q0,5 = %s, MAE LOO %s bps: vol_rel giải thích một phần; part không thêm gì (Spearman âm, MAE LOO M2/M1 %s)." % (f(fit["M1"]["q50_prsq"], 3), f(fit["M1"]["mae_loo_q50"], 1), f(fit["mae_loo_ratio_M2_over_M1"], 3)))
    A("- C2 proxy thấp hơn SLIP_SENS (bootstrap nhóm: med 5,3 luật cũ / 6,0 đúng chữ ngày/năm) vì residual gộp đồng phương sai: đuôi > 250 bps không còn gắn riêng vào BIG_DOWN như bootstrap theo nhóm ⇒ có thể đánh giá thấp tần suất C2; U tất định 6,2 ngày/năm là cận trên thô.")
    A("")
    A("## Giới hạn")
    A("- n = 62 fill / 2 ngày / 1 cú sập. Bậc 1: bỏ phản hồi chi phí lên size/U/stop/DCA, bỏ trượt thoát. Drift ~8 s gắn với độ trễ live hiện tại (giảm trễ ⇒ hệ số đổi).")
    open(OUT + "/SLIP_MODEL.md", "w").write("\n".join(L) + "\n")
    log.info("ghi %s (%d dong)", OUT + "/SLIP_MODEL.md", len(L))


if __name__ == "__main__":
    main()
