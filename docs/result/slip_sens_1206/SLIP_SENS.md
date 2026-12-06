# SLIP_SENS_1206 — độ nhạy edge DEV với trượt giá vào kiểu live

- Prereg: `docs/prereg/PREREG_SLIP_SENS_1206.md` @ 03359303 (sha256 7d122ed0). Script: `research/slip_sens_1206/slip_sens.py` (+ `mk_md.py`).
- Dữ liệu: 8 seed nền `tsx-x14-*` (K24 + skipFull + X14), CHỈ chân start < 2024-07-01 +07 (mở qua C: te = C, pnl = 0). Không chạy sim mới.
- MTM: gvz_mtm v2 (use_fix_midnight True) + score_wt nguon gia/DevState. Năm DEV = 2,9999.
- Đợt sập: D15 nhân quả ERRATA2 từ `SWAVE_WAVE_START/END` sim.out `wtp-a-<seed>`; luật [start,end) khớp cờ `active=` WTAPER_LEG0 = 1,0000, 1,0000, 1,0000, 1,0000, 1,0000, 1,0000, 1,0000, 1,0000 (8 seed); tập đợt DEV giống hệt nhau giữa 8 seed (1309 đợt).
- Chi phí kịch bản cộng THÊM vào chi phí sim, chỉ phía vào, trừ tiền mặt tại phút mở (bậc 1, giữ nguyên đường đi lệnh).

## Sanity S0
S0 vs `docs/result/wave_taper/WT_SCORE.json` (Calmar, CAGR, maxDD nền 8 seed — bản A1 độc lập) + Calmar 4 kỳ nền vs `~/claude_master/w3/mtm_fix_1206/rs_wt_v2.json` (bản chấm lại WAVE_TAPER bằng thước v2 của MTM_FIX_1206; WT_SCORE.json không lưu Calmar kỳ nền): sai số tương đối max **5.46e-07** (ngưỡng 1e-3) ⇒ **KHỚP**. Mảng phút vs DevState: |Δ| max 0.0e+00.
Ghi chú: lần chạy đầu đối chiếu Calmar kỳ với `WT_SCORE_scorewt_raw.json` (thước v1, trước MTM_FIX_1206) ⇒ lệch tới 18.1 % ở kỳ 2023/2024H1 (DD kỳ nhỏ, chân kết thúc 00:00 UTC) — đúng bằng chênh v1↔v2 (rs_wt_v1 vs rs_wt_v2: s13 2023 Calmar 20,10 vs 23,74). Prereg khoá thước v2 ⇒ đổi nguồn đối chiếu kỳ sang rs_wt_v2; Calmar/CAGR/maxDD toàn kỳ không đổi giữa v1 và v2.

## Nhóm leg DEV (trung vị 8 seed)
| nhóm | trượt S1/S2/S3 bps | số leg (med) | notional vào med (USD) |
|---|---|---|---|
| BIG_DOWN | 36 / 127 / 254 | 152 | 131193 |
| IN_WAVE | 36 / 64 / 128 | 1837 | 1334249 |
| OUT | 36 / 12 / 24 | 428 | 199731 |

## Kết quả theo kịch bản (trung vị 8 seed [min; max])
| kịch bản | Calmar | CAGR % | maxDD % | Calmar/S0 (med seed) | chi phí thêm USD (med) | tỉ lệ lãi từ ngày sập | seed CAGR > 0 |
|---|---|---|---|---|---|---|---|
| S0 | 2,224 [1,896; 3,804] | 38,20 [36,04; 44,70] | -17,17 [-19,16; -11,75] | 1,000 | 0 | 0,677 | 8/8 |
| S1 | 1,956 [1,667; 3,359] | 35,14 [32,96; 41,72] | -17,95 [-19,96; -12,42] | 0,880 | 5995 | 0,638 | 8/8 |
| S2 | 1,782 [1,513; 3,074] | 32,78 [30,56; 39,42] | -18,37 [-20,43; -12,82] | 0,801 | 10453 | 0,603 | 8/8 |
| S3 | 1,362 [1,146; 2,406] | 26,87 [24,58; 33,71] | -19,67 [-21,81; -14,01] | 0,608 | 20905 | 0,486 | 8/8 |

### Calmar theo kỳ (trung vị 8 seed)
| kịch bản | 2021H2 | 2022 | 2023 | 2024H1 |
|---|---|---|---|---|
| S0 | 6,105 | 0,654 | 22,325 | 6,033 |
| S1 | 4,785 | 0,511 | 19,391 | 5,009 |
| S2 | 4,268 | 0,436 | 17,858 | 4,121 |
| S3 | 2,793 | 0,231 | 14,072 | 2,507 |

### Từng seed (Calmar S0 / S1 / S2 / S3; CAGR S3)
| seed | S0 | S1 | S2 | S3 | CAGR S3 % |
|---|---|---|---|---|---|
| a1 | 2,342 | 2,062 | 1,879 | 1,442 | 27,76 |
| s7 | 2,085 | 1,825 | 1,652 | 1,240 | 24,58 |
| s13 | 2,278 | 2,003 | 1,827 | 1,402 | 27,78 |
| s21 | 1,896 | 1,667 | 1,513 | 1,146 | 24,99 |
| s99 | 2,761 | 2,435 | 2,217 | 1,639 | 28,92 |
| s123 | 2,100 | 1,844 | 1,678 | 1,276 | 25,11 |
| s777 | 3,804 | 3,359 | 3,074 | 2,406 | 33,71 |
| s2024 | 2,171 | 1,909 | 1,738 | 1,321 | 25,97 |

## Tần suất C2 (proxy: ≥ 3 leg trượt > 250 bps trong 24 h)
| kịch bản | ngày C2/năm (med seed) | max seed | sự kiện/năm (med) |
|---|---|---|---|
| S2 (hằng số) | 0,00 | 0,00 | 0,00 |
| S3 (hằng số) | 5,00 | 5,00 | 5,00 |
| bootstrap 62 fill (1 000 lần × 8 seed) | trung vị 5,33 · p90 6,67 | – | trung vị 5,00 · p90 6,00 |

Phân phối live dùng cho bootstrap: BIG_DOWN n=8 mean 127,0 med 42,8 max 526,0 (> 250: 2); IN_WAVE n=24 mean 42,5 med 20,6 max 370,5 (> 250: 1); OUT n=30 mean 7,1 med -8,5 max 193,3 (> 250: 0).
Bootstrap theo seed (ngày/năm trung vị / p90): a1 5,3/6,3; s7 5,3/6,7; s13 5,3/6,7; s21 5,0/6,3; s99 5,3/6,7; s123 5,0/6,3; s777 5,0/6,3; s2024 5,3/6,7.
Chi phí kỳ vọng bootstrap (trung bình nhóm × notional) trung vị seed: 7480 USD.

## Kết luận theo quy tắc khoá trước
- (1) Calmar S2 trung vị 1,782 ≥ 0,75 × S0 = 1,668 ? **ĐẠT**
- (2) CAGR S3 > 0 ở ≥ 7/8 seed: 8/8 ⇒ **ĐẠT**
- **VERDICT: EDGE CÒN**

## Giới hạn
- Bậc 1: không mô phỏng phản hồi chi phí lên size/U/stop/DCA (size tỉ lệ equity ⇒ chi phí thật hơi nhỏ hơn khi equity giảm, nhưng đường lệnh có thể đổi); bỏ qua trượt phía thoát (live chưa đo) ⇒ chi phí thật có thể CAO hơn.
- Trượt live từ 62 fill / 2 ngày giao dịch, 1 cú sập lớn ⇒ n nhỏ, đuôi bất định; nhóm live 'trong sập' theo cửa sổ thời gian INVEST, nhóm DEV theo đợt D15.
- C2 proxy giả định trượt độc lập giữa các leg; thực tế trượt cùng phút sập tương quan ⇒ bootstrap có thể ĐÁNH THẤP tần suất C2.
