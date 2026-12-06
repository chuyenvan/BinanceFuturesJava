# MTM_FIX_1206 — sửa lỗi thước MTM (chân kết thúc đúng 00:00 UTC) và chấm lại

Ngày 06/12/2026. Nguồn phát hiện: A1 WAVE_TAPER (99dbb90a). Lỗi đã được GOLIVE_QUARTERLY (10-25) ghi nhận và tự sửa trong bảng của nó, nhưng `gvz_mtm.py` chưa từng được sửa.
Không chạy sim mới, không push Kaggle. Chỉ đọc printDone/sim parquet SẴN CÓ qua chính hàm của script chấm gốc (lọc start < 2024-07-01 +07, cắt te = C).

## 1. Lỗi và bản sửa
- `_work_vision` lọc `sub = m0 < base+1440 & m1 > base`; `run_mtm.prefix` chỉ cộng chân có `te_day < D`. Chân có te đúng 00:00 UTC ngày D (`m1 == base`) vắng mặt khỏi equity **cả ngày D** (realized chỉ vào từ D+1). Đa số là cụm X14 bị cắt lúc cờ tắt (lỗ) ⇒ equity ngày đó bị thổi cao.
- Sửa: `gvz_mtm._work_vision_v2` = `_work_vision` + cộng realized (pnl, notional) của chân `m1 == base` vào phút 0 ngày D (equity(m) = CAP0 + Σpnl(te ≤ m) + Σ q·(close(m) − entry), start ≤ m < te — đúng định nghĩa A1). Bật bằng `gvz_mtm.use_fix_midnight()`; mặc định VẪN là v1 ⇒ tái lập kết quả lịch sử nguyên vẹn. Ngày không có chân như vậy: kết quả bit-identical v1.
- Test: `research/gvz/test_gvz_mtm_midnight.py` (dữ liệu tổng hợp, so với oracle trực tiếp): **4 passed** (v2 = oracle; v1 lệch đúng −pnl ở ngày D; v1≡v2 bit-identical ngày khác; mặc định v1).
- Đã đồng bộ `~/claude_master/gvz/gvz_mtm.py` (bản cũ: `gvz_mtm.py.bak_mtmfix1206`).
- Số chân DEV dính lỗi: 23–181 chân/run (tsx-x14, wtp-*, swp1*).

## 2. Kiểm harness
| kiểm | max \|Δ\| |
|---|---|
| WAVE_TAPER v2 vs A1 tự tính độc lập (WT_SCORE.json: Calmar/maxDD từng seed, dCalmar kỳ, CI, p) | 5.0e-04 |
| SMALL_WAVE P1 v1 vs SCORE_P1.json gốc | 0.0e+00 |
| SW_SLEEVE_D0 v1 (MTM chạy lại) vs D0.json gốc | 0.0e+00 |
| SW_ENTRY_P0 v1 (MTM chạy lại) vs P0.json gốc | 0.0e+00 |
| M7 (nền 2024Q1/Q2 vs quarterly_x14_by_seed.csv) với v2 | P1 True · WT True |

## 3. Bảng nghiên cứu × verdict (chấm lại đầy đủ theo prereg)
| nghiên cứu | verdict cũ | verdict mới | đổi? | biên gần nhất |
|---|---|---|---|---|
| SMALL_WAVE P1 | DONG (VA/VB/VAB 0/3 PASS) | DONG (0/3 PASS) | không | VB: g1 dat (n_pos 8/8, p 0,0000 <= 0,0333) nhung g4 truot 3/4 nam (2023 med dPnL -6 254 vs nguong -3 182); VA/VAB truot g1/g3/g2 xa (VA g2 -8,98 vs -2,0) |
| SW_SLEEVE_D0 | DONG | DONG | không | s=0,25: (a) n_pos 0/8 (can 7), (b) dDD -7,70 vs -2,0, (c) nhanh 2022 -719 vs 0 - xa |
| SW_ENTRY_P0 | DONG | DONG | không | E0X2: a truot Holm (p 0,049 vs alpha 0,0111), b dDD -1,57 vs -1,0, c nhanh 2022 -201 vs 0 |
| WAVE_TAPER | DONG (0/3 PASS) | DONG (0/3 PASS) | không | TA: (a) n_pos 6/8 (can 7) dù CI/Holm dat; (d) 1/4 ky (can 3) - ca 3 bien the truot (d) |

### 3a. SMALL_WAVE P1 (cửa: g1 n_pos ≥ 7 ∧ CI90 lo > 0 ∧ Holm; g2 med dDD ≥ −2; g3 med dPnL2022 ≥ 0; g4 không năm nào < −10 % |nền|)
| bt | thước | n_pos | CI90 | p | α Holm | g1 | g2 (med dDD) | g3 (dPnL22) | g4 (năm ok) | PASS | med dCalmar |
|---|---|---|---|---|---|---|---|---|---|---|---|
| VA | v1 | 0 | [-1.0549; -0.5235] | 1.0000 | 0.1000 | T | -8.977 T | -6928 T | 3/4 T | T | -0.7207 |
| VA | v2 | 0 | [-1.0498; -0.5217] | 1.0000 | 0.1000 | T | -8.883 T | -6928 T | 3/4 T | T | -0.7138 |
| VB | v1 | 8 | [1.1916; 2.6230] | 0.0000 | 0.0333 | Đ | 7.987 Đ | 7221 Đ | 1/4 T | T | 2.2401 |
| VB | v2 | 8 | [1.1916; 2.6230] | 0.0000 | 0.0333 | Đ | 7.987 Đ | 7221 Đ | 1/4 T | T | 2.2401 |
| VAB | v1 | 3 | [-0.6498; -0.0459] | 0.9785 | 0.0500 | T | -5.815 T | -3933 T | 3/4 T | T | -0.2122 |
| VAB | v2 | 3 | [-0.6034; 0.0119] | 0.9400 | 0.0500 | T | -5.279 T | -3933 T | 3/4 T | T | -0.1658 |

### 3b. WAVE_TAPER (cửa: (a) n_pos ≥ 7 ∧ CI90 lo > 0 ∧ Holm; (b) med dDD ≥ 0; (c) med tỉ số CAGR seed ≥ 0,75 [ERRATA1]; (d) ≥ 3/4 kỳ)
| bt | thước | n_pos | CI90 | p | α | (a) | (b) | (c) | (d) | PASS |
|---|---|---|---|---|---|---|---|---|---|---|
| TA | v1 | 6 | [0.0884; 0.3334] | 0.0015 | 0.0333 | T | 2.824 Đ | 0.9031 Đ | 1/4 T | T |
| TA | v2 | 6 | [0.1053; 0.3354] | 0.0005 | 0.0333 | T | 2.824 Đ | 0.9031 Đ | 1/4 T | T |
| TB | v1 | 6 | [-0.0402; 0.0894] | 0.2395 | 0.0500 | T | 1.861 Đ | 0.8971 Đ | 1/4 T | T |
| TB | v2 | 6 | [-0.0396; 0.0904] | 0.2265 | 0.0500 | T | 1.861 Đ | 0.8971 Đ | 1/4 T | T |
| TC | v1 | 2 | [-0.1058; 0.0529] | 0.7375 | 0.1000 | T | 0.404 Đ | 0.9388 Đ | 1/4 T | T |
| TC | v2 | 2 | [-0.1058; 0.0529] | 0.7375 | 0.1000 | T | 0.404 Đ | 0.9388 Đ | 1/4 T | T |
v2 trùng số A1 (CI90 TA [0,105; 0,335], wtp-a-s99 maxDD -13.317 vs v1 -13.699).

### 3c. SW_SLEEVE_D0 — D4 (cửa: (a) n_pos ≥ 7 ∧ med > 0; (b) med dDD ≥ −2; (c) med nhánh 2022 ≥ 0; (d) ≥ 3/4 kỳ nhánh > 0)
| s | thước | n_pos | med dCalmar | (b) med dDD | (c) nhánh 2022 | (d) | GO |
|---|---|---|---|---|---|---|---|
| 0.25 | v1 | 0 | -0.3109 | -7.703 T | -719 T | 3/4 Đ | T |
| 0.25 | v2 | 0 | -0.3109 | -7.703 T | -719 T | 3/4 Đ | T |
| 0.5 | v1 | 0 | -0.4427 | -14.254 T | -1438 T | 3/4 Đ | T |
| 0.5 | v2 | 0 | -0.4425 | -14.254 T | -1438 T | 3/4 Đ | T |

### 3d. SW_ENTRY_P0 (cửa: (a) n_pos ≥ 7 ∧ CI90 lo > 0 ∧ Holm 9; (b) med dDD ≥ −1; (c) med nhánh 2022 ≥ 0; (d) ≥ 3/4 kỳ). Sanity E0X0 v1 -0.3110 / v2 -0.3110 (ref −0,311 ± 0,03)
| ô | thước | n_pos | CI90 | p | α Holm | (a) | (b) med dDD | (c) nhánh 2022 | (d) | PASS | med dCalmar |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E0X0 | v1 | 0 | [-0.4319; -0.2705] | 1.0000 | 0.0143 | T | -7.703 T | -722 T | 3/4 Đ | T | -0.3110 |
| E0X0 | v2 | 0 | [-0.4312; -0.2695] | 1.0000 | 0.0143 | T | -7.703 T | -722 T | 3/4 Đ | T | -0.3110 |
| E0X1 | v1 | 0 | [-0.2526; -0.0719] | 1.0000 | 0.0167 | T | -3.866 T | -1562 T | 3/4 Đ | T | -0.0918 |
| E0X1 | v2 | 0 | [-0.2527; -0.0720] | 1.0000 | 0.0167 | T | -3.866 T | -1562 T | 3/4 Đ | T | -0.0918 |
| E0X2 | v1 | 7 | [0.0014; 0.1645] | 0.0490 | 0.0111 | T | -1.574 T | -201 T | 3/4 Đ | T | 0.1408 |
| E0X2 | v2 | 7 | [0.0014; 0.1644] | 0.0490 | 0.0111 | T | -1.574 T | -201 T | 3/4 Đ | T | 0.1407 |
| E1X0 | v1 | 0 | [-0.6005; -0.4018] | 1.0000 | 0.0200 | T | -8.928 T | -1463 T | 3/4 Đ | T | -0.4269 |
| E1X0 | v2 | 0 | [-0.6005; -0.4018] | 1.0000 | 0.0200 | T | -8.928 T | -1463 T | 3/4 Đ | T | -0.4269 |
| E1X1 | v1 | 0 | [-0.4613; -0.2387] | 1.0000 | 0.0250 | T | -4.872 T | -3008 T | 3/4 Đ | T | -0.2559 |
| E1X1 | v2 | 0 | [-0.4577; -0.2345] | 1.0000 | 0.0250 | T | -4.772 T | -3008 T | 3/4 Đ | T | -0.2560 |
| E1X2 | v1 | 2 | [-0.2187; -0.0217] | 1.0000 | 0.0333 | T | -2.339 T | -1236 T | 3/4 Đ | T | -0.0330 |
| E1X2 | v2 | 2 | [-0.2187; -0.0217] | 1.0000 | 0.0333 | T | -2.339 T | -1236 T | 3/4 Đ | T | -0.0330 |
| E2X0 | v1 | 0 | [-0.6031; -0.4088] | 1.0000 | 0.0500 | T | -8.275 T | -1908 T | 3/4 Đ | T | -0.4264 |
| E2X0 | v2 | 0 | [-0.6031; -0.4088] | 1.0000 | 0.0500 | T | -8.275 T | -1908 T | 3/4 Đ | T | -0.4265 |
| E2X1 | v1 | 0 | [-0.4955; -0.2442] | 1.0000 | 0.1000 | T | -4.699 T | -3185 T | 3/4 Đ | T | -0.2632 |
| E2X1 | v2 | 0 | [-0.4956; -0.2442] | 1.0000 | 0.1000 | T | -4.654 T | -3185 T | 3/4 Đ | T | -0.2632 |
| E2X2 | v1 | 1 | [-0.2226; -0.0216] | 0.9995 | 0.0125 | T | -2.223 T | -1324 T | 3/4 Đ | T | -0.0358 |
| E2X2 | v2 | 1 | [-0.2227; -0.0213] | 0.9995 | 0.0125 | T | -2.199 T | -1324 T | 3/4 Đ | T | -0.0358 |

**E0X2:** ΔCalmar med 0.1408 → 0.1407; p 0.0490 → 0.0490; α Holm 0.0111 → 0.0111 (thứ tự Holm v2: E0X2,E2X2,E0X0); CI90 [0.0014; 0.1645] → [0.0014; 0.1644]; (b) -1.574 → -1.574; (c) -201 → -201 ⇒ PASS T → T.

### 3e. Nền tsx-x14 (thước ngày UTC, DEV < 2024-07-01)
| seed | Calmar v1 | Calmar v2 | maxDD v1 | maxDD v2 |
|---|---|---|---|---|
| a1 | 2.3419 | 2.3419 | -16.704 | -16.704 |
| s7 | 2.0853 | 2.0853 | -17.281 | -17.281 |
| s13 | 2.2776 | 2.2776 | -17.174 | -17.174 |
| s21 | 1.8963 | 1.8963 | -19.155 | -19.155 |
| s99 | 2.7610 | 2.7610 | -14.619 | -14.619 |
| s123 | 2.1005 | 2.1005 | -17.215 | -17.215 |
| s777 | 3.8035 | 3.8035 | -11.751 | -11.751 |
| s2024 | 2.1709 | 2.1709 | -17.176 | -17.176 |

## 4. Các nghiên cứu khác dùng thước (grep `gvz_mtm` / `reset_rule_score._work|run_mtm` trong repo + w3)
Các nghiên cứu 10–11/2026 chấm CAGR22/DD22 trên cửa sổ 2022–2024/2025 ⇒ chồng VALIDATION (≥ 2024-07-01, machine-only) ⇒ KHÔNG chấm lại ở đây; ghi verdict cũ + biên từ result doc. Ảnh hưởng của lỗi lên CAGR chỉ qua equity ở ngày mốc; lên DD phút: GOLIVE_QUARTERLY đo Δ = 0 trên X14.
| nghiên cứu | script | cửa sổ | verdict cũ | biên | trạng thái |
|---|---|---|---|---|---|
| GOLIVE_QUARTERLY | research/golive_quarterly/mtm_dev.py, quarterly.py | DEV 2022-25 (quy) | mo ta | - | DA TU SUA trong bang (10-25, phat hien loi dau tien, chua sua gvz_mtm); DD22/quy Delta=0; la tham chieu M7 |
| TS_MKT_EXT X14 | research/tsx/tsx_driver.py (+ docs/result/ts_mkt_ext/deep/*) | CAGR22/DD22 2022-24(25) | GO | G1 CI99 lo +1,89 (>0); G2 dDD22 -0,0005 vs >= -3pp; G3 4/4 vs 3; G4 -0,6% vs -5% => xa | khong cham lai (cua so chua VALIDATION); xa nguong, GOLIVE_QUARTERLY do DD22 X14 Delta = 0 |
| B15_V11 | docs/result/b15_v11/b15_score.py | DEV 2022-24 + HO W9 | KHONG DAT (GO DEV, HO khong CONFIRM) | D3 8/8 vs 6/8; HO dCalmar>=0 3/8 vs 5/8 => xa | khong cham lai (VALIDATION/HO); xa nguong |
| ISO_RISK | research/analysis/iso_score_v.py, iso_tab2.py | CAGR22/DD22 2022-24 | B15 GO / V1S4 GO (bi B15_V11 thay) | E: DD xau nhat -31,0 (V1S4) vs 40% (22,5%); GO = CI99 dCAGR22 > 0: lo +4,51/+7,10 => xa | khong cham lai (VALIDATION); da bi thay the |
| SEED_BLEND | research/analysis/seed_blend.py | DD22 2022-24 | NO-GO | k4 dDD22 can >= +2,0 ca 2 nhom: -0,00/+1,35 (thieu 0,65 = 32%); k2 1/4 vs 3/4 => xa | khong cham lai (VALIDATION); xa nguong |
| BOOK_HEDGE (+BIGCOIN/DYN/ALT/ETH, capacity) + BOOK_HEDGE_AUDIT | research/analysis/book_hedge*.py, capacity_alt.py, hedge_audit.py | DD22 2022-24, 2023+ | chi ZIL h0,5 qua 4 tieu chi; MASTER khuyen BO ZIL | chua trich bien tung tieu chi | khong cham lai (VALIDATION); ho da dong vi ly do khac (rui ro idiosyncratic) |
| BTC_BASE | docs/result/btc_base/bb_core.py, bb_run.py | toan ky DEV 2022-25 + HO | GO w*=0,3 theo luat (MASTER ghi: rui ro tang nhanh hon loi) | dd_rule seed xau nhat -37,8% vs <= 40% => bien 2,2pp (5,5%) < 20% | CO BIEN < 20% - khong cham lai vi cua so chua VALIDATION (>= 2024-07-01) => MASTER quyet |
| GATE_VZ | research/gvz/gvz_score.py | DEV 2022-24 | NO-GO VA/VB | mean dCAGR_DEV can >= +1,5: VA +0,68, VB +0,39 => xa | khong cham lai (VALIDATION); xa nguong |
| NUP / NUP2 | research/nup*/mtm_new.py, mtm_parquet.py | DEV | NO-GO | truot G4 SigmaPnL (thuc hien, khong qua MTM) | khong anh huong verdict |
| R1_S1 ablation (C-LIVE, C1/C2) | research/r1_s1/r1_score.py, r1_score2.py | DEV 2022-25 | TUONG DUONG (C-LIVE) | |mean dCAGR22| 1,77 <= 2pp => bien 0,23pp (11,5%) < 20%; |dDD| 0,18 <= 3 xa | CO BIEN < 20% - khong cham lai vi cua so chua VALIDATION => MASTER quyet (CAGR chi doi neu ngay moc co chan 00:00) |
| TSX_V2_SIM / TSX_V3 / TSX_V3_JAVA | research/tsx_v2_sim/score.py, tsx_v3/score.py, tsx_v3_java/score.py | CAGR22/DD22 2022-25 | T25 ung vien + canh bao HO (khong vao v1.2); L45/C420 khong | T25 mong: R1 2 seed +0,002/+0,012pp; R3 dung 6/8 (S21 -0,0007) | CO BIEN < 20% - khong cham lai (VALIDATION); quyet dinh da dong (khong dua vao v1.2) |
| DCAGRID_A3 | w3/dcagrid/dg_score.py | DEV 2022-25 | 'co dong gop' theo chu, 1 su kien; maxDD sau hon 1,79pp => giu nguyen | chua trich | khong cham lai (VALIDATION) |
| P15_STAB S2 | w3/p15_stab/s2/score/s3_mtm.py | CAGR22/maxDD22 | E8 KHONG DAT | (e) 0,726 vs <= 0,6 (khong qua MTM); (f) dCAGR22 -2,03 vs >= -1,5 (35%) => xa | khong cham lai; xa nguong |
| R3_GATE / NUP4 (kernel Kaggle chep cong thuc) | docs/result/res1109_raw/r3_gate/orch*/mtm_kernel.py, nup4_fix/.../mtm_kernel.py | ? | ? | chua danh gia | co the dinh cung loi - chua danh gia |
| Ho reset_rule_score goc (ticker bin, 09-10/2026) | research/analysis/*_driver.py (~40 file), reset_rule_*.py | nhieu | nhieu | - | khong cham lai duoc: nguon ticker bin da xoa (doi nguon gia = doi thuoc) |
| ENTRY_CONFIRM, MD_STRAT, TS_AFTER, HO2026_NOTF, MKT_UP | ec_a.py, ms_a.py, ts_after.py, notf_score.py, mu_a.py | - | - | - | khong anh huong (theo grep) |

**Biên < 20 % cần MASTER quyết (đụng VALIDATION nếu chấm lại):** BTC_BASE (dd_rule −37,8 vs 40 %), R1_S1 C-LIVE (|ΔCAGR22| 1,77 vs 2), TSX_V3_JAVA T25 (R1/R3 sát ngưỡng). Cả ba đã có quyết định đóng/không áp dụng vì lý do khác.

## 5. Tệp
- Sửa: `research/gvz/gvz_mtm.py` (`_work_vision_v2`, `use_fix_midnight`), test `research/gvz/test_gvz_mtm_midnight.py`.
- Chấm lại: `research/mtm_fix_1206/rs_score.py` (P1, WT), `rs_d0.py`, `rs_p0.py`, `cmp_wt.py`, `mk_report.py`; JSON thô `~/claude_master/w3/mtm_fix_1206/rs_*.json`.
- Không tune, không biến thể mới, không chạy sim, không push Kaggle, không đụng 242. Không sửa kết quả gốc (D0.json, P0.json, SCORE_P1, WT_SCORE).
