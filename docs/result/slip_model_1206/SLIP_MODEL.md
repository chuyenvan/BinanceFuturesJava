# SLIP_MODEL_1206 — công thức trượt vào theo biến động tương đối tại phút vào, áp từng leg DEV — 06/12/2026

- Prereg: `docs/prereg/PREREG_SLIP_MODEL_1206.md` @ 4423ee8e (sha256 4f740573…). Script: `research/slip_model_1206/fetch_bars.py`, `slip_model.py`, `mk_md.py`. Số máy: `SLIP_MODEL.json`.
- Phép đo này THAY cách gán trượt theo nhóm thô của SLIP_SENS_1206 (92477dd0, A1 cfce7db8) theo yêu cầu owner; báo CẢ HAI, không chọn cái đẹp hơn.
- VALIDATION: chỉ leg start < 2024-07-01 +07; nến Vision chỉ giữ ts < C (assert). Dữ liệu 2026 chỉ dùng cho đúng 62 nến của fill pilot (hiệu chuẩn chi phí khớp).

## Kết luận theo quy tắc khoá trước: **EDGE CÒN**
- (1) Calmar trung vị C = 2,0355 ≥ 0,75 × S0 = 1,6682 ⇒ ĐẠT.
- (2) CAGR U > 0 ở 8/8 seed ⇒ ĐẠT.
- SLIP_SENS (nhóm thô) kết luận: EDGE CÒN.

## Dữ liệu
- 62 fill pilot: có nến 62/62 (thiếu 0), nguồn {'vision_daily_local': 62}. Căn nến |ref/close−1| ≤ 1 bps: 1,000 (median 0,000 bps, max 0,00 bps).
- DEV: nến Binance Vision monthly futures/um tải vào bộ nhớ (sim đọc `wfo-ticker-*` trên Kaggle — Oracle không còn ticker cục bộ; MTM DEV dùng Vision kline1m `vz-kline1m` = cùng nguồn data.binance.vision). Cần 8131 nến (2 ứng viên) / 1665 cặp sym-tháng; lấy được 8131; nguồn {'vision_monthly': 8131}; bảng `~/claude_master/w3/slip_model_1206/dev_bars.parquet`.
- Kiểm cùng nguồn (khớp tuyệt đối rel ≤ 1e-9): k2021:open 1842/1842 (1,0000); k2021:high 1842/1842 (1,0000); k2021:low 1842/1842 (1,0000); k2021:close 1842/1842 (1,0000); k2021:quote_volume 1842/1842 (1,0000); res1109_kl:close 6289/6289 (1,0000)
- Căn nến DEV (|entry/close−1| ≤ 2 bps): start-1m 0,0163 (có nến 19241/19241); start 0,9900 (có nến 19241/19241) ⇒ chọn **start**.
- Leg thiếu nến (thay trung vị nhóm): a1 0, s7 0, s13 0, s21 0, s99 0, s123 0, s777 0, s2024 0; part kẹp 1,0: a1 1, s7 2, s13 1, s21 2, s99 1, s123 1, s777 1, s2024 1.
- Sanity S0 vs SLIP_SENS S0 (Calmar/CAGR/maxDD từng seed): max rel 0.0e+00 ⇒ ĐẠT.

## Fit trên 62 fill
- vol_rel (bps) fill: min 20,1 · median 101,8 · p90 795,6 · max 2 507,2; part: median 9.12e-04 · p90 4.46e-03 · max 3.82e-02 (kẹp 0).
- Spearman(vol_rel, slip) = 0,353 (p 4.9e-03); Spearman(part, slip) = -0,278 (p 2.9e-02).

| mô hình | QR q0,5 (a, b, c) | QR q0,8 (a, b, c) | pseudo-R² q0,5 | OLS (a, b, c) | OLS R² | MAE LOO q0,5 |
|---|---|---|---|---|---|---|
| M1 | -14.38 / 0.1502 | -2.708 / 0.3267 | 0,228 | -16.09 / 0.1853 | 0,526 | 48,49 |
| M2 | -14.38 / 0.1502 / -0.06649 | -1.867 / 0.32 / -137.4 | 0,228 | -17.94 / 0.187 / 565 | 0,527 | 48,33 |

- MAE LOO M2/M1 = 0,997 (ngưỡng ≤ 0,90) ⇒ chọn **M1**.
- **Central (C): slip = max(0, -14.376 + 0.1502·vol_rel) bps**; **Upper (U, q0,8): slip = max(0, -2.708 + 0.3267·vol_rel) bps**.

Hiệu chuẩn theo nhóm (bps):

| nhóm | n | thực TB | thực median | dự báo C in-sample TB | median | dự báo LOO TB | C kẹp 0 TB | U kẹp 0 TB | tỉ lệ ≤ U |
|---|---|---|---|---|---|---|---|---|---|
| BIG_DOWN | 8 | 127,0 | 42,8 | 114,8 | 94,5 | 101,9 | 115,3 | 278,3 | 0,88 |
| IN_WAVE | 24 | 42,5 | 20,6 | 29,9 | 4,8 | 30,2 | 32,6 | 93,7 | 0,71 |
| OUT | 30 | 7,1 | -8,5 | 3,5 | -1,2 | 4,9 | 6,0 | 36,1 | 0,83 |
| ALL | 62 | 36,3 | 0,0 | 28,1 | — | 27,2 | 30,4 | 89,6 | 0,79 |

## Kết quả DEV (8 seed, trung vị [min; max])

| kịch bản | Calmar | CAGR % | maxDD % | Calmar/S0 | 2021H2 | 2022 | 2023 | 2024H1 | chi phí thêm USD | lãi ngày sập | seed CAGR>0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S0 (như sim) | 2,2242 [1,8963; 3,8035] | 38,20 [36,04; 44,70] | -17,17 [-19,16; -11,75] | 1,000 | 6,105 | 0,654 | 22,325 | 6,033 | 0 | 0,677 | 8/8 |
| SLIP_SENS S2 (nhóm thô) | 1,7824 [1,5128; 3,0739] | 32,78 [30,56; 39,42] | -18,37 [-20,43; -12,82] | 0,801 | 4,268 | 0,436 | 17,858 | 4,121 | 10 453 | 0,603 | 8/8 |
| C (central) | 2,0355 [1,7249; 3,4670] | 35,68 [33,54; 42,18] | -17,53 [-19,57; -12,17] | 0,912 | 5,439 | 0,579 | 19,921 | 4,930 | 4 901 | 0,645 | 8/8 |
| U (upper q0,8) | 1,6271 [1,3633; 2,7863] | 30,15 [28,04; 36,76] | -18,53 [-20,66; -13,19] | 0,730 | 3,992 | 0,395 | 16,095 | 3,113 | 14 988 | 0,555 | 8/8 |

- Trượt TB có trọng số notional DEV: C 30,1 bps, U 91,8 bps (SLIP_SENS S2 gán 127/64/12).

## Phân phối dự báo trên DEV (gộp 8 seed)

| đại lượng | nhóm | n | median | p90 | p99 | TB |
|---|---|---|---|---|---|---|
| C | BIG_DOWN | 1216 | 65,6 | 152,1 | 276,0 | 77,8 |
| C | IN_WAVE | 14611 | 12,9 | 71,6 | 170,5 | 26,8 |
| C | OUT | 3414 | 0,0 | 23,2 | 113,5 | 10,0 |
| C | ALL | 19241 | 11,2 | 75,3 | 191,3 | 27,1 |
| U | BIG_DOWN | 1216 | 171,2 | 359,3 | 628,7 | 197,6 |
| U | IN_WAVE | 14611 | 56,7 | 184,3 | 399,3 | 84,9 |
| U | OUT | 3414 | 27,9 | 79,1 | 275,3 | 43,6 |
| U | ALL | 19241 | 53,0 | 192,4 | 444,5 | 84,7 |
| vol_rel | BIG_DOWN | 1216 | 532,4 | 1 108,1 | 1 933,0 | 613,2 |
| vol_rel | IN_WAVE | 14611 | 181,9 | 572,4 | 1 230,5 | 268,2 |
| vol_rel | OUT | 3414 | 93,6 | 250,3 | 851,0 | 141,7 |
| vol_rel | ALL | 19241 | 170,5 | 597,2 | 1 368,9 | 267,5 |
| part | BIG_DOWN | 1216 | 0,0005 | 0,0023 | 0,0061 | 0,0010 |
| part | IN_WAVE | 14611 | 0,0008 | 0,0048 | 0,0325 | 0,0037 |
| part | OUT | 3414 | 0,0017 | 0,0128 | 0,0674 | 0,0073 |
| part | ALL | 19241 | 0,0009 | 0,0058 | 0,0418 | 0,0042 |

- Ngoại suy: 0,1 % leg DEV có vol_rel > max fill; 1,1 % leg có part > max fill.

## C2 proxy (ngày/năm)
- Luật đúng chữ (rút kinh nghiệm m1 A1 SLIP_SENS): ngày +07 của thời điểm MỞ BẤT KỲ leg t mà ≥ 3 leg có slip_sim > 250 bps trong (t − 24 h, t].
- Bootstrap (central + residual 62 fill, 1 000 × 8 seed): trung vị **2,67** · p90 **3,67** ngày/năm; sự kiện trung vị 2,00 · p90 2,67 /năm.
- Trung vị từng seed: a1 2,67, s7 2,33, s13 2,33, s21 2,33, s99 2,67, s123 2,67, s777 3,00, s2024 2,67.
- Tham khảo: luật cũ SLIP_SENS (chỉ xét lúc mở leg > 250) med 2,00 · p90 2,67; tất định C 0,00, U 6,17 ngày/năm (trung vị seed).

## Nhận xét (mô tả, không phải cửa)
- Theo công thức, trượt central DEV TB trọng số notional 30,1 bps (SLIP_SENS S2 ≈ 64 bps TB nhóm) ⇒ C nhẹ hơn S2; U (q0,8) nặng hơn S2: Calmar/S0 = 0,730 (< 0,75 nếu dùng U thay C — quy tắc khoá dùng C cho cửa 1, U chỉ cho cửa 2).
- Hiệu chuẩn: central khớp TB nhóm BIG_DOWN/ngoài sập; nhóm trong sập dự báo thấp hơn thực (TB 29,9 vs 42,5 bps) và chỉ 0,71 fill ≤ U (kỳ vọng 0,8) ⇒ công thức chỉ theo vol_rel chưa bắt hết drift trong sập.
- Pseudo-R² q0,5 = 0,228, MAE LOO 48,5 bps: vol_rel giải thích một phần; part không thêm gì (Spearman âm, MAE LOO M2/M1 0,997).
- C2 proxy thấp hơn SLIP_SENS (bootstrap nhóm: med 5,3 luật cũ / 6,0 đúng chữ ngày/năm) vì residual gộp đồng phương sai: đuôi > 250 bps không còn gắn riêng vào BIG_DOWN như bootstrap theo nhóm ⇒ có thể đánh giá thấp tần suất C2; U tất định 6,2 ngày/năm là cận trên thô.

## Giới hạn
- n = 62 fill / 2 ngày / 1 cú sập. Bậc 1: bỏ phản hồi chi phí lên size/U/stop/DCA, bỏ trượt thoát. Drift ~8 s gắn với độ trễ live hiện tại (giảm trễ ⇒ hệ số đổi).
