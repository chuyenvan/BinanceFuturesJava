# SMALL_WAVE P1 — CHẤM DEV (04/12/2026)

Prereg: `PREREG_SMALL_WAVE_1203_ERRATA1.md` §4 (cửa) + `ERRATA2` §4 (cách chấm) + `ERRATA3` §3 (Calmar chính = MTM NGÀY; M7). Script: `research/swave_p1/score_p1.py` (d19d8852 + vá FILL giá — xem §2, CHƯA commit). Chỉ DEV: chân start < 2024-07-01 +07, chân mở qua C cắt te = C, pnl = 0; giá ≥ C bị lọc trước MTM. **DEV P1 là IN-SAMPLE** (thiết kế chọn sau khi nhìn P0, ERRATA1 §2).

## 0. Đầu vào — 24/24 run ĐỦ
- VA `swp1-va-*` jar A 480c9ea0 (loop2.log); VB `swp1b-vb-*`, VAB `swp1b-vab-*` jar B 2bd53649 (loop3.log XONG 16/16 10:12). Cả 24: FETCH ok=True, jar_ok=True, mapper=863. Nền `tsx-x14-*` 8 seed (OFF byte-identical: parity a1 jar A + jar B md5 dc62609b).
- Bootstrap 2 000 lần seed 20261203 trên 8 hiệu ghép cặp; p = tỉ lệ trung bình bootstrap ≤ 0; Holm 3 biến thể α 0,10 một phía.

## 1. M7 — tái lập nền TRƯỚC khi chấm: ĐẠT
- Nền 2024Q1/Q2 (dd_q, ret_mtm, Calmar quý) + ret 2024H1 khớp `quarterly_x14_by_seed.csv` 8/8 seed, lệch lớn nhất 0.00e+00 pp (dung sai 1e-4 pp / 1e-3 Calmar). Chạy 2 lần (trước và sau vá FILL) đều ĐẠT.
- ref_check dd_year 2021–2023 nền == `tsx/mtm_vision.json` 8/8 seed, lệch 0. Selftest nền vs nền Δ = 0 (cả 3 ô).

## 2. Bất thường đã xử lý — MTM thiếu giá ở VA/VAB (assert missing = 0 bắt buộc)
- Lần chấm 1 (14:05) DỪNG ở assert: VA 12–14, VAB 12 leg-day thiếu giá; nền + VB = 0. Nguyên nhân: nguồn kline thay thế `res1109/r1_s1/kl` (vì `~/vz_e1/raw` đã xoá) THIẾU TRỌN NGÀY 14 sym-day mà chỉ chân SMALLWAVE chạm: IMX/PEOPLE/UNFI 27–28/02/2022, MASK 26–28/02/2022, LUNA/SKL 01–02/04/2022, ZIL 01/04/2022 (Vision MONTHLY cũng thiếu các ngày này).
- Vá (không đổi tiêu chí/không tune): bù đúng 14 sym-day bằng Vision DAILY klines 1m (sha256 CHECKSUM OK, 14×1 440 phút, `state/fill_kl.parquet` + `fill_kl.json`); ngày đối chứng có ở cả hai nguồn (MASK 25/02, IMX 01/03, LUNA 03/04) close trùng 1 440/1 440 ×3; monthly Vision trùng 100 % trên mọi ngày chồng lấn. Chỉ bù sym-day vắng mặt hoàn toàn (assert không trùng ts) ⇒ cache v2 vs v3: nền 8/8 và VB 8/8 TRÙNG tuyệt đối; VA/VAB missing → 0. Cache key v3. MASTER xem lại vá này khi commit.

## 3. Kết quả cửa (ERRATA1 §4) — 8 seed ghép cặp, DEV 2021-07 → 2024-06

| cửa | VA (SMALLWAVE_ADMIT) | VB (WAVE_FIRST_ONLY) | VAB |
|---|---|---|---|
| ΔCalmar ngày trung vị / TB | -0.721 / -0.771 | +2.240 / +1.899 | -0.212 / -0.328 |
| 1a. số seed ΔCalmar > 0 (≥ 7/8) | 0/8 TRƯỢT | 8/8 ĐẠT | 3/8 TRƯỢT |
| 1b. CI90 bootstrap [lo; hi] (lo > 0) | [-1.055; -0.524] TRƯỢT | [+1.192; +2.623] ĐẠT | [-0.650; -0.046] TRƯỢT |
| 1c. Holm (p ≤ α_Holm) | p=1.0000 α=0.1000 TRƯỢT | p=0.0000 α=0.0333 ĐẠT | p=0.9785 α=0.0500 TRƯỢT |
| **cửa 1** | **TRƯỢT** | **ĐẠT** | **TRƯỢT** |
| **cửa 2** ΔmaxDD ngày trung vị ≥ −2,0 pp | -8.98 pp **TRƯỢT** | +7.99 pp **ĐẠT** | -5.82 pp **TRƯỢT** |
| **cửa 3** trung vị ΔPnL 2022 ≥ 0 | -6928 USD **TRƯỢT** | +7221 USD **ĐẠT** | -3933 USD **TRƯỢT** |
| 4. 2021H2: trung vị ΔPnL vs −10 %·|nền| | +2887 vs -659 ĐẠT | -1892 vs -659 TRƯỢT | +5106 vs -659 ĐẠT |
| 4. 2022: trung vị ΔPnL vs −10 %·|nền| | -6928 vs -464 TRƯỢT | +7221 vs -464 ĐẠT | -3933 vs -464 TRƯỢT |
| 4. 2023: trung vị ΔPnL vs −10 %·|nền| | +4603 vs -3182 ĐẠT | -6254 vs -3182 TRƯỢT | +6997 vs -3182 ĐẠT |
| 4. 2024H1: trung vị ΔPnL vs −10 %·|nền| | +6657 vs -1397 ĐẠT | -5672 vs -1397 TRƯỢT | +10459 vs -1397 ĐẠT |
| **cửa 4** (mọi năm) | **TRƯỢT** | **TRƯỢT** | **TRƯỢT** |
| **KẾT LUẬN** | **FAIL** | **FAIL** | **FAIL** |

Ghi chú: maxDD âm; ΔmaxDD > 0 = nông hơn nền. PnL năm theo mốc năm +07 trên equity MTM (2021H2 từ CAP0 35 000; 2024H1 tới C).

## 4. Theo seed

### VA

| seed | Calmar nền | Calmar VA | ΔCalmar | CAGR nền / VA (%) | maxDD ngày nền / VA (%) | ΔCalmar phút (phụ) | ΔPnL 2021H2 | 2022 | 2023 | 2024H1 |
|---|---|---|---|---|---|---|---|---|---|---|
| a1 | 2.342 | 1.581 | -0.761 | 39.12 / 40.15 | -16.70 / -25.39 | -0.410 | +2601 | -6655 | +2060 | +4110 |
| s7 | 2.085 | 1.405 | -0.681 | 36.04 / 38.96 | -17.28 / -27.73 | -0.380 | +2232 | -8751 | +4801 | +7512 |
| s13 | 2.278 | 1.498 | -0.779 | 39.11 / 39.61 | -17.17 / -26.44 | -0.436 | +3169 | -10189 | +2158 | +5865 |
| s21 | 1.896 | 1.634 | -0.262 | 36.32 / 41.95 | -19.16 / -25.67 | -0.095 | +1602 | -3705 | +6081 | +7449 |
| s99 | 2.761 | 1.722 | -1.039 | 40.36 / 43.44 | -14.62 / -25.23 | -0.413 | +3296 | -7201 | +5793 | +4616 |
| s123 | 2.100 | 1.741 | -0.359 | 36.16 / 42.70 | -17.21 / -24.52 | -0.093 | +3418 | -5831 | +7002 | +8761 |
| s777 | 3.804 | 1.963 | -1.841 | 44.70 / 44.01 | -11.75 / -22.42 | -0.863 | +2975 | -12286 | +4405 | +3407 |
| s2024 | 2.171 | 1.726 | -0.444 | 37.29 / 42.81 | -17.18 / -24.80 | -0.167 | +2799 | -3034 | +3183 | +8435 |

### VB

| seed | Calmar nền | Calmar VB | ΔCalmar | CAGR nền / VB (%) | maxDD ngày nền / VB (%) | ΔCalmar phút (phụ) | ΔPnL 2021H2 | 2022 | 2023 | 2024H1 |
|---|---|---|---|---|---|---|---|---|---|---|
| a1 | 2.342 | 6.023 | +3.682 | 39.12 / 36.18 | -16.70 / -6.01 | +0.879 | -3355 | +7751 | -7258 | -2989 |
| s7 | 2.085 | 2.137 | +0.052 | 36.04 / 28.36 | -17.28 / -13.27 | -0.086 | -2577 | +526 | -7374 | -4663 |
| s13 | 2.278 | 5.288 | +3.010 | 39.11 / 34.73 | -17.17 / -6.57 | +1.125 | -1352 | +6739 | -6526 | -7490 |
| s21 | 1.896 | 4.407 | +2.511 | 36.32 / 33.61 | -19.16 / -7.63 | +1.352 | -3242 | +8224 | -5585 | -4580 |
| s99 | 2.761 | 5.359 | +2.598 | 40.36 / 38.88 | -14.62 / -7.26 | +1.384 | -2097 | +9454 | -5982 | -4399 |
| s123 | 2.100 | 2.248 | +0.147 | 36.16 / 30.05 | -17.21 / -13.37 | +0.020 | -1053 | +1851 | -5480 | -6681 |
| s777 | 3.804 | 5.028 | +1.224 | 44.70 / 33.28 | -11.75 / -6.62 | +0.261 | -1688 | -1404 | -7500 | -12584 |
| s2024 | 2.171 | 4.140 | +1.969 | 37.29 / 35.45 | -17.18 / -8.56 | +1.282 | -588 | +7704 | -3577 | -7117 |

### VAB

| seed | Calmar nền | Calmar VAB | ΔCalmar | CAGR nền / VAB (%) | maxDD ngày nền / VAB (%) | ΔCalmar phút (phụ) | ΔPnL 2021H2 | 2022 | 2023 | 2024H1 |
|---|---|---|---|---|---|---|---|---|---|---|
| a1 | 2.342 | 1.829 | -0.512 | 39.12 / 45.72 | -16.70 / -24.99 | -0.203 | +4203 | -4762 | +4246 | +10370 |
| s7 | 2.085 | 2.149 | +0.064 | 36.04 / 48.88 | -17.28 / -22.74 | +0.215 | +5063 | -3031 | +11300 | +14047 |
| s13 | 2.278 | 1.915 | -0.362 | 39.11 / 44.49 | -17.17 / -23.23 | -0.101 | +4761 | -6143 | +4190 | +8554 |
| s21 | 1.896 | 2.081 | +0.184 | 36.32 / 48.69 | -19.16 / -23.40 | +0.275 | +5149 | -1883 | +9177 | +13932 |
| s99 | 2.761 | 2.113 | -0.648 | 40.36 / 47.69 | -14.62 / -22.57 | -0.155 | +5502 | -3665 | +7427 | +6704 |
| s123 | 2.100 | 2.038 | -0.062 | 36.16 / 46.45 | -17.21 / -22.79 | +0.118 | +6378 | -4200 | +6567 | +12838 |
| s777 | 3.804 | 2.314 | -1.490 | 44.70 / 48.57 | -11.75 / -20.99 | -0.567 | +6159 | -11384 | +7980 | +5997 |
| s2024 | 2.171 | 2.370 | +0.199 | 37.29 / 47.25 | -17.18 / -19.94 | +0.280 | +4416 | +297 | +5925 | +10547 |

## 5. Chen lệnh / phụ (không phải cửa; DEV)

| seed | VA: chân SMALLWAVE | VA: nền mất / thêm | VB: phút PASS bị khoá | VB: nền mất / thêm | VAB: SMALLWAVE | VAB: khoá | VAB: nền mất / thêm | vốn dùng TB/đỉnh nền | VA | VB | VAB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a1 | 3275 | 1848 / 1560 | 263 | 1505 / 414 | 3221 | 203 | 2084 / 1032 | 0.069/0.581 | 0.167/0.638 | 0.035/0.475 | 0.149/0.624 |
| s7 | 3099 | 1678 / 1355 | 257 | 1490 / 431 | 3085 | 216 | 1988 / 966 | 0.070/0.581 | 0.161/0.640 | 0.042/0.532 | 0.144/0.611 |
| s13 | 3152 | 1735 / 1439 | 273 | 1612 / 419 | 3136 | 221 | 1980 / 992 | 0.069/0.573 | 0.163/0.639 | 0.032/0.442 | 0.149/0.606 |
| s21 | 3139 | 1707 / 1372 | 276 | 1536 / 382 | 3078 | 205 | 2005 / 985 | 0.069/0.586 | 0.160/0.640 | 0.033/0.443 | 0.144/0.623 |
| s99 | 3042 | 1706 / 1280 | 287 | 1512 / 389 | 3020 | 227 | 2041 / 898 | 0.070/0.557 | 0.158/0.638 | 0.033/0.432 | 0.141/0.625 |
| s123 | 3168 | 1706 / 1324 | 247 | 1241 / 338 | 3176 | 214 | 2012 / 915 | 0.068/0.575 | 0.161/0.637 | 0.046/0.535 | 0.147/0.626 |
| s777 | 3150 | 1685 / 1419 | 262 | 1433 / 369 | 3085 | 207 | 1934 / 986 | 0.063/0.533 | 0.161/0.631 | 0.032/0.443 | 0.145/0.603 |
| s2024 | 3187 | 1746 / 1371 | 262 | 1367 / 347 | 3178 | 233 | 2025 / 936 | 0.070/0.571 | 0.161/0.633 | 0.040/0.466 | 0.146/0.596 |

Số chân DEV trung vị: nền 2416 · VA 5208 · VB 1327 · VAB 4478. Sổ đầy khi admit (VA/VAB): 0 ở mọi seed. Chân nền mất/thêm = khoá (sym, start), không tính SMALLWAVE.

## 6. Verdict (theo chữ prereg)

- **VA FAIL** cả 4 cửa: ΔCalmar < 0 ở 8/8 seed, CI90 toàn âm; DD sâu hơn ~9 pp; 2022 trung vị −6,9k USD. ~3 100 chân SMALLWAVE DEV/seed chen ~1 700 chân nền, vốn dùng TB gấp ~2 lần. Lãi thêm 2021H2/2023/2024H1 không bù cú sập 2022.
- **VB FAIL** do cửa 4: cửa 1–3 ĐẠT (ΔCalmar > 0 8/8, CI90 [+1,19; +2,62], Holm ĐẠT, DD nông hơn ~8 pp, 2022 +7,2k) nhưng ΔPnL trung vị ÂM quá 10 % nền ở 2021H2, 2023, 2024H1. CAGR thấp hơn nền ở 8/8 seed (trung vị ~ −3,7 pp). Calmar tăng gần như hoàn toàn từ maxDD ngày giảm (nền −17 % → VB −6…−13 %), tức VB ≈ GIẢM PHƠI NHIỄM (chân DEV trung vị 1327 vs 2416 nền; vốn dùng TB ~0,035), không phải bắt sóng tốt hơn. ΔCalmar phân tán mạnh (s7 +0,05, s123 +0,15 vs a1 +3,68) — 2/8 seed DD VB vẫn ~−13 %. **M-B3**: số phút PASS/lần khoá trong VB bao gồm PASS lặp của coin bị chặn qua các lần khoá liên tiếp ⇒ đếm khoá phóng đại, không ảnh hưởng PnL/Calmar (chân không mở). Calmar theo phút (phụ) chênh nhỏ hơn nhiều (trung vị ~+1,0).
- **VAB FAIL** cả 4 cửa (ΔCalmar > 0 chỉ 3/8, CI90 âm, DD sâu hơn ~5,8 pp, 2022 −3,9k): phần VA lấn át.
- Không biến thể nào đạt ⇒ không chọn biến thể (pick = None) ⇒ theo ERRATA1 §4: **ĐÓNG SMALL_WAVE**. Không mở VALIDATION.
- Kết luận không nhạy với vá FILL: VA/VAB trượt với CI90 xa 0; nền và VB không đổi byte khi vá.

## 7. Governance
- Không đọc/in dòng nào ≥ 2024-07-01: printDone chỉ đi qua `legs_dev` (cắt C) và `extras` (lọc ngày < 20240701 trước khi dùng). Log `legs_dev` in TỔNG số chân cả run (gồm phần VALIDATION) — chỉ là số đếm, không PnL/thời điểm (minor, có sẵn từ script).
- Không đổi tiêu chí, không chạy thêm run. Thay đổi duy nhất: vá FILL giá (§2) + cache key v3; nháp vá ở `_claude_tmp/m1203/p1patch.py`.
- Log: `~/claude_master/w3/swave_p1/state/p1score.log` (lần 2), `p1score_run1_missing.log` (lần 1 dừng assert); JSON thô `~/claude_master/w3/swave_p1/score/SCORE_P1.json`.
