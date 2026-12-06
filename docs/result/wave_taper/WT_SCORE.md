# WAVE_TAPER — KẾT QUẢ CHẤM DEV (số đã A1 kiểm độc lập, 06/12/2026)

Prereg: `docs/prereg/PREREG_WAVE_TAPER_1205.md` (d3267296) + ERRATA1 (be9ef6fd). Chỉ DEV: chân start < 2024-07-01 +07; chân mở qua C cắt te = C, pnl = 0; giá ≥ C (2024-06-30 17:00 UTC) loại trước MTM. **DEV là IN-SAMPLE.**

Nguồn số: tính lại độc lập bởi A1 (`research/wave_taper/a1/a1_recompute.py`) từ printDone 32 run (8 nền `tsx-x14-*` + 24 ô `wtp-{a,b,c}-*`) + kline 1m (k2021 / res1109 kl / fill_kl v3). Bản `score_wt.py` gốc (16:09) giữ ở `WT_SCORE_scorewt_raw.json` — có lỗi MTM (xem §3), **không đổi verdict**.

Quy ước (= score_p1 ERRATA3 §3): MTM ngày = equity tại phút cuối mỗi ngày UTC (ngày cuối = 2024-06-30 16:59 UTC); đỉnh từ CAP0 35 000; số năm = (C − 2021-07-01 00:00 UTC)/365,25; Calmar = CAGR/|maxDD ngày|. Kỳ: 2021H2 / 2022 / 2023 / 2024H1 theo mốc năm +07; Calmar_kỳ = CAGR_kỳ (năm hoá 365,25/số ngày kỳ) / |maxDD ngày trong kỳ, đỉnh từ equity đầu kỳ|. Bootstrap 2 000 lần seed 20261205 trên trung bình 8 hiệu ghép cặp; p = tỉ lệ ≤ 0; Holm 3 biến thể α 0,10.

## 1. Verdict theo prereg

| Cửa | TA (m=1; 0,5 từ k≥2) | TB (max(0,25; 0,7^(k−1))) | TC (m=1 k≤2; 0,5 k≥3) |
|---|---|---|---|
| (a) ΔCalmar > 0 ≥ 7/8 seed | 6/8 TRƯỢT | 6/8 TRƯỢT | 2/8 TRƯỢT |
| (a) CI90 [lo; hi] (lo > 0) | [+0,1053; +0,3354] đạt | [−0,0396; +0,0904] trượt | [−0,1058; +0,0529] trượt |
| (a) Holm (p ≤ α) | p=0,0005 ≤ 0,0333 đạt | p=0,2260 trượt | p=0,7375 trượt |
| ΔCalmar trung vị / trung bình | +0,2588 / +0,2205 | +0,0528 / +0,0277 | −0,0989 / −0,0297 |
| **(b)** ΔmaxDD ngày trung vị ≥ 0 | +2,824 pp ĐẠT | +1,861 pp ĐẠT | +0,404 pp ĐẠT |
| **(c)** gc_med_seed_ratio ≥ 0,75 (ERRATA1) | 0,9031 ĐẠT | 0,8971 ĐẠT | 0,9388 ĐẠT |
| (c) báo kèm: tỉ số trung vị CAGR | 34,68/38,20 = 0,908 | 35,23/38,20 = 0,922 | 37,18/38,20 = 0,973 |
| **(d)** trung vị ΔCalmar kỳ > 0 ≥ 3/4 | 1/4 TRƯỢT | 1/4 TRƯỢT | 1/4 TRƯỢT |
| **PASS** | **KHÔNG** | **KHÔNG** | **KHÔNG** |

⇒ Không biến thể nào đạt ⇒ theo prereg: **ĐÓNG WAVE_TAPER**, không đề xuất VALIDATION.


## 2. Chi tiết

### TA — tung seed (MTM ngay UTC, A1)

| seed | Calmar nen | Calmar TA | ΔCalmar | maxDD nen % | maxDD TA % | ΔmaxDD pp | CAGR nen % | CAGR TA % | ti so CAGR |
|---|---|---|---|---|---|---|---|---|---|
| a1 | 2.3419 | 2.6582 | +0.3164 | -16.704 | -13.596 | +3.108 | 39.12 | 36.14 | 0.9239 |
| s7 | 2.0853 | 2.6036 | +0.5182 | -17.281 | -12.667 | +4.614 | 36.04 | 32.98 | 0.9152 |
| s13 | 2.2776 | 2.2730 | -0.0046 | -17.174 | -15.406 | +1.768 | 39.11 | 35.02 | 0.8953 |
| s21 | 1.8963 | 1.8995 | +0.0033 | -19.155 | -16.615 | +2.541 | 36.32 | 31.56 | 0.8689 |
| s99 | 2.7610 | 2.7269 | -0.0341 | -14.619 | -13.317 | +1.301 | 40.36 | 36.31 | 0.8997 |
| s123 | 2.1005 | 2.5480 | +0.4475 | -17.215 | -12.863 | +4.351 | 36.16 | 32.78 | 0.9064 |
| s777 | 3.8035 | 4.0458 | +0.2422 | -11.751 | -9.386 | +2.365 | 44.70 | 37.97 | 0.8496 |
| s2024 | 2.1709 | 2.4462 | +0.2753 | -17.176 | -14.036 | +3.139 | 37.29 | 34.34 | 0.9209 |

| ky | trung vi ΔCalmar | so seed > 0 | trung vi Δret pp | trung vi ΔmaxDD ky pp |
|---|---|---|---|---|
| 2021H2 | -0.6618 | 0/8 | -3.38 | +0.65 |
| 2022 | +0.5563 | 8/8 | +4.51 | +2.82 |
| 2023 | -3.6437 | 0/8 | -11.07 | +0.00 |
| 2024H1 | -1.0986 | 3/8 | -2.63 | -0.17 |

### TB — tung seed (MTM ngay UTC, A1)

| seed | Calmar nen | Calmar TB | ΔCalmar | maxDD nen % | maxDD TB % | ΔmaxDD pp | CAGR nen % | CAGR TB % | ti so CAGR |
|---|---|---|---|---|---|---|---|---|---|
| a1 | 2.3419 | 2.3969 | +0.0550 | -16.704 | -14.760 | +1.944 | 39.12 | 35.38 | 0.9044 |
| s7 | 2.0853 | 2.1596 | +0.0743 | -17.281 | -14.945 | +2.336 | 36.04 | 32.28 | 0.8957 |
| s13 | 2.2776 | 2.1484 | -0.1292 | -17.174 | -16.329 | +0.844 | 39.11 | 35.08 | 0.8969 |
| s21 | 1.8963 | 1.7589 | -0.1374 | -19.155 | -17.728 | +1.428 | 36.32 | 31.18 | 0.8584 |
| s99 | 2.7610 | 2.7896 | +0.0286 | -14.619 | -13.169 | +1.450 | 40.36 | 36.74 | 0.9102 |
| s123 | 2.1005 | 2.1510 | +0.0506 | -17.215 | -15.083 | +2.132 | 36.16 | 32.44 | 0.8973 |
| s777 | 3.8035 | 3.8673 | +0.0638 | -11.751 | -9.973 | +1.778 | 44.70 | 38.57 | 0.8629 |
| s2024 | 2.1709 | 2.3864 | +0.2155 | -17.176 | -14.900 | +2.276 | 37.29 | 35.56 | 0.9536 |

| ky | trung vi ΔCalmar | so seed > 0 | trung vi Δret pp | trung vi ΔmaxDD ky pp |
|---|---|---|---|---|
| 2021H2 | -0.8981 | 0/8 | -2.86 | +0.16 |
| 2022 | +0.3314 | 8/8 | +2.82 | +1.86 |
| 2023 | -3.0867 | 0/8 | -9.76 | +0.00 |
| 2024H1 | -1.2254 | 2/8 | -3.11 | -0.23 |

### TC — tung seed (MTM ngay UTC, A1)

| seed | Calmar nen | Calmar TC | ΔCalmar | maxDD nen % | maxDD TC % | ΔmaxDD pp | CAGR nen % | CAGR TC % | ti so CAGR |
|---|---|---|---|---|---|---|---|---|---|
| a1 | 2.3419 | 2.2884 | -0.0535 | -16.704 | -16.053 | +0.651 | 39.12 | 36.74 | 0.9391 |
| s7 | 2.0853 | 1.9575 | -0.1279 | -17.281 | -17.149 | +0.132 | 36.04 | 33.57 | 0.9315 |
| s13 | 2.2776 | 2.1807 | -0.0969 | -17.174 | -17.251 | -0.077 | 39.11 | 37.62 | 0.9618 |
| s21 | 1.8963 | 1.7547 | -0.1416 | -19.155 | -18.898 | +0.257 | 36.32 | 33.16 | 0.9129 |
| s99 | 2.7610 | 2.9958 | +0.2348 | -14.619 | -13.106 | +1.513 | 40.36 | 39.26 | 0.9727 |
| s123 | 2.1005 | 1.9889 | -0.1116 | -17.215 | -17.061 | +0.153 | 36.16 | 33.93 | 0.9384 |
| s777 | 3.8035 | 3.7027 | -0.1009 | -11.751 | -11.201 | +0.551 | 44.70 | 41.47 | 0.9279 |
| s2024 | 2.1709 | 2.3312 | +0.1603 | -17.176 | -16.395 | +0.780 | 37.29 | 38.22 | 1.0251 |

| ky | trung vi ΔCalmar | so seed > 0 | trung vi Δret pp | trung vi ΔmaxDD ky pp |
|---|---|---|---|---|
| 2021H2 | -0.7219 | 0/8 | -1.64 | -0.15 |
| 2022 | +0.0407 | 6/8 | +0.41 | +0.40 |
| 2023 | -1.2662 | 0/8 | -4.03 | -0.00 |
| 2024H1 | -0.7151 | 0/8 | -1.57 | -0.13 |

### TA — ΔCalmar ky theo seed

| seed | 2021H2 | 2022 | 2023 | 2024H1 |
|---|---|---|---|---|
| a1 | -0.582 | +0.673 | -4.243 | +1.738 |
| s7 | -0.604 | +0.664 | -3.731 | +0.916 |
| s13 | -0.427 | +0.311 | -3.573 | -1.627 |
| s21 | -0.938 | +0.173 | -3.506 | -1.125 |
| s99 | -0.453 | +0.196 | -3.571 | +2.247 |
| s123 | -1.279 | +0.698 | -3.241 | -1.457 |
| s777 | -0.720 | +0.560 | -3.714 | -1.843 |
| s2024 | -0.957 | +0.552 | -3.929 | -1.072 |

## 3. Đối chiếu với `score_wt.py` (log 06/12 16:09) — lệch và nguyên nhân

| | TA log | TA A1 | TB log | TB A1 | TC log | TC A1 |
|---|---|---|---|---|---|---|
| n_pos | 6 | 6 | 6 | 6 | 2 | 2 |
| CI90 | [0,0884; 0,3334] | [0,1053; 0,3354] | [−0,0402; 0,0894] | [−0,0396; 0,0904] | [−0,1058; 0,0529] | [−0,1058; 0,0529] |
| p | 0,0015 | 0,0005 | 0,2395 | 0,2260 | 0,7375 | 0,7375 |
| ΔmaxDD trung vị | 2,824 | 2,824 | 1,861 | 1,861 | 0,404 | 0,404 |
| CAGR trung vị var/nền | 34,68/38,20 | 34,68/38,20 | 35,23/38,20 | 35,23/38,20 | 37,18/38,20 | 37,18/38,20 |
| gc_med_seed_ratio | 0,9031 | 0,9031 | 0,8971 | 0,8971 | 0,9388 | 0,9388 |
| ΔCalmar kỳ 2021H2 | −0,6618 | −0,6618 | −0,8981 | −0,8981 | −0,7219 | −0,7219 |
| 2022 | +0,5563 | +0,5563 | +0,3314 | +0,3314 | +0,0407 | +0,0407 |
| 2023 | −3,5397 | −3,6437 | −3,2109 | −3,0867 | −1,4348 | −1,2662 |
| 2024H1 | −1,0749 | −1,0986 | −1,2017 | −1,2254 | −0,6914 | −0,7151 |
| verdict | FAIL (d) | FAIL (d) | FAIL (a,d) | FAIL (a,d) | FAIL (a,d) | FAIL (a,d) |

- Khớp (< 1e-3 tương đối): 22/24 ô ở Calmar/maxDD/CAGR toàn kỳ; mọi CAGR; số chân DEV + số chân qua C 32/32 run; trung vị ΔmaxDD; cửa (c); 2021H2/2022; toàn bộ TC toàn kỳ (CI90/p trùng tuyệt đối).
- Lệch: Calmar/maxDD toàn kỳ `wtp-a-s99` (log maxDD −13,699 % vs đúng −13,317 %; ΔCalmar −0,110 vs −0,034) và nhẹ `wtp-b-s99`; maxDD kỳ 2023/2024H1 nhiều ô ⇒ CI90/p của TA/TB và trung vị ΔCalmar 2023/2024H1.
- **Nguyên nhân (đã chứng minh):** `gvz_mtm._work_vision` (chép từ `reset_rule_score._work`) lọc chân của ngày D bằng `m1 > base` và prefix realized bằng `te_day < D` ⇒ chân có te **đúng 00:00 UTC (07:00 +07)** biến mất khỏi equity cả ngày D (pnl chỉ xuất hiện từ D+1). 72–82 chân DEV/run rơi vào trường hợp này. Mô phỏng đúng lỗi này trong code A1 tái lập WT_SCORE gốc tới |lệch| ≤ 7,6e-5 ở mọi ô/kỳ. ⇒ **Số A1 (bảng trên) đúng; số log lệch do lỗi MTM.** Lỗi không làm đổi cửa nào, không đổi verdict.
- Lỗi này nằm trong thước MTM dùng chung (score_p1, các chấm dùng gvz_mtm/reset_rule_score); mốc quý của `quarterly_x14_by_seed.csv` (ret_mtm) vẫn khớp A1 tới 1,25e-5 pp (96/96 quý nền). Nên MASTER xem lại phạm vi ảnh hưởng ở các kết quả cũ dựa trên maxDD MTM ngày — ngoài phạm vi A1 này.

## 4. Độ nhạy (chỉ mô tả, không phải cửa)
- Nếu lấy mẫu ngày lúc 23:59 +07 thay vì cuối ngày UTC: TA ΔCalmar > 0 ở 8/8 seed, CI90 [+0,152; +0,505] ⇒ cửa (a) TA sẽ đạt; TB 6/8, TC 2/8; cửa (d) vẫn 1/4 cả ba ⇒ verdict FAIL không đổi. Cửa (a) của TA nằm sát ngưỡng và nhạy với giờ chốt ngày; prereg ghi "MTM ngày như score_p1" ⇒ giờ chốt UTC là binding.
- TA: lãi Calmar dồn hoàn toàn vào 2022 (8/8 seed ΔCalmar > 0, Δret trung vị +4,51 pp, ΔmaxDD kỳ +2,82 pp); 2021H2 (0/8), 2023 (0/8, Δret −11,07 pp, DD kỳ không đổi) và 2024H1 (3/8) đều thua nền — cắt size phút sau trong đợt giảm DD ở cú sập 2022 nhưng mất lợi nhuận ở các kỳ còn lại.
