# SW_ENTRY_P0 — chiến lược VÀO/THOÁT cho chân sập-nhỏ (SW), lưới 3 × 3 offline — 05/12/2026

Prereg: `docs/prereg/PREREG_SW_ENTRY_P0_1205.md` (commit 80b9f12d, sha256 e07ce322…; code assert sha trước khi chạy). Code: `research/sw_entry_p0/` (se_common, se_events, se_ohlc, se_sim, se_parity, se_check, se_diag_miss, se_score, se_report, run_sim.sh). Số thô: `P0.json`. Thư mục làm việc (file tạm, log): `~/claude_master/w3/sw_entry_p0/`. KHÔNG sim Java, KHÔNG Kaggle, KHÔNG 242. CHƯA commit.
**IN-SAMPLE DEV** (lần nhìn DEV thứ 4 cho ý "đón sập nhỏ").

## 0. Verdict theo chữ prereg: **ĐÓNG** — 0/9 ô đạt ⇒ đóng hẳn họ "đón sập nhỏ"

- Không ô nào qua (a): 8/9 ô ΔCalmar trung vị ≤ 0 (CI90 nằm hẳn dưới 0 ở 7 ô). Ô duy nhất dương là **E0X2** (vào như VA, không DCA, time-stop 24 h): ΔCalmar trung vị +0,141, 7/8 seed > 0, CI90 [+0,001; +0,164], p_boot 0,049 > α Holm 0,0111 ⇒ (a) TRƯỢT; đồng thời (b) ΔmaxDD −1,57 pp < −1 pp TRƯỢT và (c) nhánh 2022 trung vị −201 USD TRƯỢT. Chỉ (d) đạt.
- Mọi ô trượt (b) và (c); mọi ô đạt (d) (2022 âm, 3 kỳ khác dương — cả theo trung vị lẫn từng seed).
- **H-E (vào sau xác nhận bật/ổn định) BỊ BÁC**: ở mọi X, E1/E2 tệ hơn E0 (ROI TB thấp hơn 0,24–0,45 pp, 2022 âm hơn, DD sâu hơn). Không có ca "sập nhỏ hoá sập lớn" nào bị tránh: E1/E2 không bỏ sự kiện nào (xem §2), chỉ vào trễ 14–20′ ở giá kém hơn.
- **H-X (thoát ngắn, không DCA) chỉ đúng một phần**: cắt đuôi trái (p5 −22 % → −14 %, đóng góp nhánh trong đợt DD #1 −10 pp → −2,2 pp) nhưng cắt luôn lãi (ROI TB +2,0 % → +1,1 %, win 79 % → 64 %); 2022 vẫn âm; DD ghép vẫn sâu hơn nền > 1 pp.

## 1. Thiết lập (khoá trước khi đọc số)
- Sự kiện = chân `SMALLWAVE` leg0 của `swp1-va-<seed>` (8 seed), start < 2024-07-01 +07 (lọc bằng `d0.legs_dev` TRƯỚC khi dùng): **25 212 sự kiện**, 5 217 cặp (sym, phút) duy nhất, 703/670/679/677/657/680/678/686 đợt; 208 chân DCA con (100 % đóng cùng giờ cha). Mỗi sự kiện gắn đợt D15 qua `SWAVE_ADMIT`/`SWAVE_WAVE_END` trong sim.out VA (đọc dòng < 20240701). Đợt thiếu END: 0.
- Giá 1′: Aerospike Oracle `kline_1m_opt` (nguồn của SW0, chỉ `get`), 36 tháng 2021-07 → 2024-06, chỉ sym cần, cắt ts < C (2024-06-30 17:00 UTC); cache 0,74 GB nén. Funding: `funding_data` (286/287 sym). Tick: `exchange_info_pin.json`.
- Engine thoát: `~/claude_master/w3/opt/b/code/exit_engine_b.py` KHÔNG sửa; chỉ đổi tham số (`Params(ts_hours, ext_hours, ext_days)`) + danh sách leg truyền vào. PnL = `exit_engine_b.leg_pnl` (phí 0,000982 + 2 slip, funding engine vào leg đầu) như parity V2. Cửa sổ engine 22 ngày; cụm còn mở tại C ⇒ pnl 0, te = C (như score_p1/D0).
- Vào: E0 = phút gốc t0, giá = entry ledger VA; E1 = phút đầu t ∈ [t0, t0+120′] có close(t)/close(t−15′) − 1 ≥ 0 (cần cả 2 nến), giá close(t); E2 = phút kết thúc đợt (`SWAVE_WAVE_END end` = lastHot + 15′, đúng code `SwaveWaveState`) nếu ≤ t0 + 240′, giá close.
- Thoát: X0 = trailing nền (arm 0,07, giveback 1, cap 0,03) + time-stop 168 h + EXT X14 (214 ngày, 336 h; `SIM_LOSER_TS_EXT_*` của tsx-x14-a1, trùng swp1-va) + DCA; X1/X2 = không DCA, trailing nền, time-stop 48 h / 24 h.
- Chấm: như D4 SW_SLEEVE_D0 (`d0.py` import nguyên): nền `tsx-x14-<seed>` (MTM phút, nguồn giá score_p1), leg0 nhánh = 0,25 × 0,0225 × E_nền(t_vào − 1′), chân DCA con cùng hệ số; danh mục = nền + 0,25 × (nhánh đơn vị − 35 000); chỉ số NGÀY (`d0.metrics` ≡ `score_p1.DevState`). Bootstrap 2 000 lần seed 20261203 trên 8 hiệu ghép cặp; Holm 9 (α 0,10 một phía) cho (a); chọn ô = Calmar ghép trung vị cao nhất trong các ô PASS (không có).

### Lựa chọn mở (MO) — ghi lại, không đổi verdict
- **[MO-1] DCA của X0 ở E1/E2**: engine không tự quyết DCA (Java DCA chỉ ở tick có tín hiệu thị trường + ngưỡng lỗ theo margin/budget — không tái lập offline). Dùng chân DCA con LEDGER của chính chân VA (thời điểm/giá/tỉ lệ USDT so với leg0), chỉ khi phút DCA > phút vào mới; engine tự bỏ nếu cụm đã thoát. Ảnh hưởng nhỏ: 208 (E0/E1), 205 (E2) chân DCA trên 25 212 cụm.
- **[MO-2] X1/X2 tắt EXT X14** (prereg chỉ ghi "time-stop 48 h/24 h"; X0 ghi rõ "X14 như nền").
- **[MO-3] Bù giá MTM**: WAVES 2022-04-01 và 2022-04-02 vắng TRỌN cả ở nguồn MTM (res1109 kl + FILL v3) lẫn Aerospike; chỉ chân E2 (1 cặp sym-phút × 8 seed) chạm ⇒ MTM thiếu 2/tag. Bù 1 điểm/ngày = close Aerospike cuối cùng trước đó (giá đứng yên — đúng như engine thấy). Chỉ thêm sym-ngày vắng hoàn toàn ⇒ nền và 6 ô E0/E1 không đổi (missing 0 trước khi bù).
- E0 dùng giá entry ledger (= close nến t0 ở ~99 % chân) để parity/sanity đúng nghĩa; E1/E2 dùng close Aerospike.

## 2. Kiểm tra (validate trước khi báo)
- **Parity E0X0 vs chân VA thật: ĐẠT** — 25 204/25 212 cụm (99,97 %) khớp phút thoát ±1′ (99,96 % đúng phút); từng seed 99,97 %; số leg khớp 100 %; |ΔROI| trung vị 3e-9, p99 1e-7, 99,92 % ≤ 1e-4; ΣPnL ledger 343 718 vs engine 343 673 USD; khớp status 99,4 %; mở tại C 145/145. 8 cụm lệch đều có status ledger STOP_LOSS_DONE. Ngưỡng prereg 95 %.
- **Sanity D4: ĐẠT** — E0X0 ΔCalmar trung vị **−0,3110** (D0: −0,311, dung sai ±0,03); lệch từng seed so với D0 ≈ −5e-5; ΔmaxDD −7,70 pp (D0 −7,70), nhánh 2022 −722 (D0 −719). Calmar nền 8 seed tái lập D0 (assert < 1e-9).
- MTM `missing = 0` cho 8 nền + 72 tag nhánh (sau [MO-3]).
- Phút vào: E2 == wave_end 100 %; t0 → wave_end: min 1′, trung vị 20′, p90 31′, max 67′ ⇒ không đợt nào > 240′ (tỉ lệ bỏ E2 = 0). E1: trễ min 0′, trung vị 14′, p90 24′, max 77′, 5,0 % vào ngay t0; không sự kiện nào hết 120′ không xác nhận (tỉ lệ bỏ E1 = 0). Kiểm độc lập E1 (300 cặp ngẫu nhiên, tính lại r15 bằng pandas): 0 lệch.
- Governance: chỉ chân start < 2024-07-01 +07 (assert), giá ts < C (assert), sim.out lọc < 20240701; không in dòng printDone/chân thô (chỉ số tổng hợp); không đọc secret; không đụng wave_taper / wtp-*. Đĩa: df 9,7 → 8,9 GB (file tạm của tôi 0,75 GB), không chạm ngưỡng 7 GB.

## 3. Bảng
### Bảng cửa 9 ô (s = 0,25; Holm 9 cho (a))
| ô | (a) n_pos | CI90 ΔCalmar | p_boot | α Holm | (a) | ΔCalmar trung vị | (b) ΔmaxDD tv pp | (b) | (c) nhánh 2022 tv | (c) | (d) kỳ >0 (tv) | (d) | PASS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E0X0 | 0/8 | [-0.432; -0.270] | 1.0000 | 0.0143 | TRƯỢT | -0.311 | -7.70 | TRƯỢT | -722 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E0X1 | 0/8 | [-0.253; -0.072] | 1.0000 | 0.0167 | TRƯỢT | -0.092 | -3.87 | TRƯỢT | -1562 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E0X2 | 7/8 | [+0.001; +0.164] | 0.0490 | 0.0111 | TRƯỢT | +0.141 | -1.57 | TRƯỢT | -201 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E1X0 | 0/8 | [-0.600; -0.402] | 1.0000 | 0.0200 | TRƯỢT | -0.427 | -8.93 | TRƯỢT | -1463 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E1X1 | 0/8 | [-0.461; -0.239] | 1.0000 | 0.0250 | TRƯỢT | -0.256 | -4.87 | TRƯỢT | -3008 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E1X2 | 2/8 | [-0.219; -0.022] | 1.0000 | 0.0333 | TRƯỢT | -0.033 | -2.34 | TRƯỢT | -1236 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E2X0 | 0/8 | [-0.603; -0.409] | 1.0000 | 0.0500 | TRƯỢT | -0.426 | -8.27 | TRƯỢT | -1908 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E2X1 | 0/8 | [-0.496; -0.244] | 1.0000 | 0.1000 | TRƯỢT | -0.263 | -4.70 | TRƯỢT | -3185 | TRƯỢT | 3/4 | ĐẠT | **—** |
| E2X2 | 1/8 | [-0.223; -0.022] | 0.9995 | 0.0125 | TRƯỢT | -0.036 | -2.22 | TRƯỢT | -1324 | TRƯỢT | 3/4 | ĐẠT | **—** |

### PnL nhánh theo kỳ (trung vị 8 seed, USD, s = 0,25) + CAGR/maxDD ghép (trung vị)
| ô | 2021H2 | 2022 | 2023 | 2024H1 | tổng | CAGR ghép tv % | maxDD ghép tv % | Calmar ghép tv | (d) từng seed ≥3/4 |
|---|---|---|---|---|---|---|---|---|---|
| E0X0 | +3626 | -722 | +7232 | +10351 | +20193 | 47.58 | -24.89 | 1.912 | có |
| E0X1 | +2667 | -1562 | +5037 | +8032 | +14000 | 44.86 | -20.82 | 2.148 | có |
| E0X2 | +1461 | -201 | +4540 | +7334 | +13140 | 44.34 | -18.47 | 2.405 | có |
| E1X0 | +3411 | -1463 | +7020 | +8742 | +17546 | 46.38 | -26.04 | 1.781 | có |
| E1X1 | +2209 | -3008 | +4605 | +6652 | +10480 | 43.24 | -21.85 | 1.978 | có |
| E1X2 | +850 | -1236 | +4146 | +5543 | +9210 | 42.54 | -19.26 | 2.213 | có |
| E2X0 | +3126 | -1908 | +6281 | +8783 | +16218 | 45.77 | -25.41 | 1.761 | có |
| E2X1 | +2017 | -3185 | +4410 | +6393 | +9697 | 42.94 | -21.74 | 1.968 | có |
| E2X2 | +844 | -1324 | +3673 | +5371 | +8667 | 42.31 | -19.13 | 2.210 | có |

Nền (trung vị 8 seed): CAGR 38.20 %, maxDD ngày -17.17 %, Calmar 2.224.

### Mô tả (không phải cửa) — cụm SW gộp 8 seed, ROI = ΣPnL cụm / Σ vốn cụm (lev 1)
| ô | cụm | giữ lại % | bỏ | trễ vào tv (′) | ROI TB % | ROI tv % | win | p5 % | TB 5 % tệ nhất | min % | giữ tv h | p90 h | lý do thoát | DCA gộp | mở tại C |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E0X0 | 25212 | 100.0 | 0 | 0 | +2.01 | +5.29 | 79.2 % | -22.2 | -31.8 | -99.0 | 22.0 | 168.0 | trail 19659, time 5363, bars_end 145, delist 45 | 208 | 145 |
| E0X1 | 25212 | 100.0 | 0 | 0 | +1.19 | +4.50 | 68.9 % | -17.3 | -27.2 | -96.5 | 22.0 | 48.0 | trail 16082, time 9114, delist 16 | 0 | 0 |
| E0X2 | 25212 | 100.0 | 0 | 0 | +1.09 | +4.19 | 64.4 % | -14.1 | -21.2 | -78.6 | 22.0 | 24.0 | trail 13417, time 11795 | 0 | 0 |
| E1X0 | 25212 | 100.0 | 0 | 14 | +1.77 | +5.10 | 78.6 % | -23.5 | -32.7 | -99.0 | 25.9 | 168.0 | trail 19425, time 5602, bars_end 140, delist 45 | 208 | 140 |
| E1X1 | 25212 | 100.0 | 0 | 14 | +0.82 | +4.39 | 66.7 % | -18.1 | -27.7 | -96.5 | 25.9 | 48.0 | trail 15535, time 9661, delist 16 | 0 | 0 |
| E1X2 | 25212 | 100.0 | 0 | 14 | +0.71 | +3.88 | 62.6 % | -15.1 | -21.9 | -78.5 | 24.0 | 24.0 | time 12623, trail 12589 | 0 | 0 |
| E2X0 | 25212 | 100.0 | 0 | 20 | +1.61 | +5.07 | 77.4 % | -23.1 | -33.1 | -98.9 | 26.8 | 168.0 | trail 19210, time 5818, bars_end 132, delist 52 | 205 | 132 |
| E2X1 | 25212 | 100.0 | 0 | 20 | +0.74 | +4.39 | 66.3 % | -17.9 | -28.0 | -96.5 | 26.8 | 48.0 | trail 15444, time 9752, delist 16 | 0 | 0 |
| E2X2 | 25212 | 100.0 | 0 | 20 | +0.65 | +3.87 | 61.9 % | -14.9 | -21.6 | -77.1 | 24.0 | 24.0 | time 12801, trail 12411 | 0 | 0 |

ROI TB theo kỳ (%, cụm gộp 8 seed):
| ô | 2021H2 | 2022 | 2023 | 2024H1 |
|---|---|---|---|---|
| E0X0 | +3.10 (n 4541, win 83 %) | -0.10 (n 6043, win 74 %) | +2.14 (n 8044, win 78 %) | +3.04 (n 6584, win 83 %) |
| E0X1 | +2.19 (n 4541, win 74 %) | -0.83 (n 6043, win 63 %) | +1.43 (n 8044, win 66 %) | +2.05 (n 6584, win 74 %) |
| E0X2 | +1.18 (n 4541, win 66 %) | -0.05 (n 6043, win 61 %) | +1.27 (n 8044, win 63 %) | +1.87 (n 6584, win 69 %) |
| E1X0 | +2.92 (n 4541, win 83 %) | -0.48 (n 6043, win 72 %) | +2.08 (n 8044, win 78 %) | +2.67 (n 6584, win 82 %) |
| E1X1 | +1.84 (n 4541, win 71 %) | -1.61 (n 6043, win 58 %) | +1.31 (n 8044, win 66 %) | +1.73 (n 6584, win 72 %) |
| E1X2 | +0.71 (n 4541, win 64 %) | -0.62 (n 6043, win 59 %) | +1.13 (n 8044, win 62 %) | +1.40 (n 6584, win 66 %) |
| E2X0 | +2.66 (n 4541, win 82 %) | -0.64 (n 6043, win 71 %) | +1.84 (n 8044, win 77 %) | +2.65 (n 6584, win 81 %) |
| E2X1 | +1.69 (n 4541, win 71 %) | -1.66 (n 6043, win 59 %) | +1.22 (n 8044, win 65 %) | +1.68 (n 6584, win 72 %) |
| E2X2 | +0.69 (n 4541, win 63 %) | -0.63 (n 6043, win 59 %) | +1.01 (n 8044, win 60 %) | +1.36 (n 6584, win 66 %) |

### 5 đợt DD sâu nhất của nền — trung vị 8 seed theo hạng (cụm SW mở trong [đỉnh, đáy] / đóng góp nhánh pp đỉnh)
| ô | #1 | #2 | #3 | #4 | #5 |
|---|---|---|---|---|---|
| E0X0 | 64 / -10.05 | 41 / -5.72 | 95 / -1.82 | 101 / -1.53 | 100 / -1.45 |
| E0X1 | 60 / -4.85 | 40 / -5.11 | 94 / -1.46 | 95 / -1.07 | 96 / -1.07 |
| E0X2 | 60 / -2.20 | 40 / -3.59 | 94 / -1.43 | 95 / -1.36 | 96 / -1.01 |
| E1X0 | 64 / -10.63 | 41 / -5.99 | 95 / -2.05 | 101 / -1.96 | 100 / -1.87 |
| E1X1 | 60 / -5.24 | 40 / -5.36 | 94 / -1.85 | 95 / -1.24 | 96 / -1.11 |
| E1X2 | 60 / -2.50 | 40 / -3.81 | 94 / -1.43 | 95 / -1.42 | 96 / -1.10 |
| E2X0 | 64 / -10.16 | 42 / -6.39 | 95 / -2.08 | 102 / -1.91 | 101 / -1.88 |
| E2X1 | 60 / -5.22 | 42 / -5.72 | 94 / -1.74 | 95 / -1.12 | 96 / -1.07 |
| E2X2 | 60 / -2.44 | 42 / -3.78 | 94 / -1.40 | 95 / -1.39 | 96 / -1.23 |

### ΔCalmar theo seed
| ô | a1 | s7 | s13 | s21 | s99 | s123 | s777 | s2024 |
|---|---|---|---|---|---|---|---|---|
| E0X0 | -0.411 | -0.343 | -0.237 | -0.178 | -0.657 | -0.274 | -0.381 | -0.279 |
| E0X1 | -0.059 | -0.132 | -0.045 | -0.038 | -0.168 | -0.075 | -0.552 | -0.108 |
| E0X2 | +0.120 | +0.148 | +0.212 | +0.160 | +0.118 | +0.133 | -0.267 | +0.177 |
| E1X0 | -0.559 | -0.432 | -0.400 | -0.262 | -0.783 | -0.421 | -0.733 | -0.393 |
| E1X1 | -0.244 | -0.298 | -0.226 | -0.164 | -0.417 | -0.246 | -0.824 | -0.266 |
| E1X2 | -0.082 | -0.020 | +0.003 | +0.004 | -0.110 | -0.046 | -0.548 | -0.005 |
| E2X0 | -0.594 | -0.353 | -0.415 | -0.302 | -0.812 | -0.438 | -0.699 | -0.398 |
| E2X1 | -0.264 | -0.223 | -0.250 | -0.188 | -0.435 | -0.274 | -0.910 | -0.263 |
| E2X2 | -0.089 | +0.019 | -0.011 | -0.007 | -0.127 | -0.061 | -0.558 | -0.004 |

## 4. Nhận định
1. **Vào trễ hơn = tệ hơn, không lọc được gì.** Đợt D15 rất ngắn (kết thúc trung vị 20′ sau phút gốc) và coin gần như luôn bật lại trong ≤ 77′ ⇒ E1/E2 không loại sự kiện nào; chỉ là vào trễ ở giá cao hơn (đã hồi một phần) ⇒ ROI TB thấp hơn E0 0,24–0,45 pp ở mọi X, 2022 âm hơn (E0X0 −0,10 % → E1X0 −0,48 %, E2X0 −0,64 %), đóng góp nhánh trong đợt DD #1 không giảm. "Sập nhỏ hoá sập lớn" xảy ra SAU khi đợt nhỏ kết thúc và coin đã bật — xác nhận 15′ không phân biệt được.
2. **Thoát ngắn đổi lãi lấy đuôi, không đủ.** X2 (24 h) cắt p5 từ −22 % xuống −14 % và đóng góp nhánh ở đợt DD #1 từ −10 pp xuống −2,2 pp, giữ (d) đạt, nhưng lãi nhánh tổng giảm ~35 % và 2022 vẫn âm (−201). Trên Calmar, E0X2 là ô duy nhất dương (+0,141; Calmar ghép trung vị 2,405 vs nền 2,224) nhưng DD ghép vẫn sâu hơn nền 1,57 pp và s777 âm (−0,267) ⇒ trượt (a) Holm, (b), (c).
3. Thứ tự rõ ràng: X2 > X1 > X0 và E0 > E1 ≈ E2 ở hầu hết chỉ số; không có tương tác E×X nào đảo chiều.
4. Kết luận theo prereg: **ĐÓNG hẳn họ "đón sập nhỏ"** (VA, sleeve D4, và 9 cách vào/thoát này). Mọi hướng dựa trên E0X2 (in-sample, đã nhìn 4 lần) đều là chọn-sau-khi-thấy-số — không đề xuất mở tiếp.

## 5. Bất thường / ghi chú
1. E1/E2 tỉ lệ bỏ = 0 % — khác kỳ vọng ngầm của prereg (cửa sổ 120′/240′ không bao giờ ràng buộc). Đã kiểm độc lập (§2), không phải lỗi.
2. [MO-3] WAVES 2022-04-01/02 vắng nến ở cả Aerospike lẫn Vision lake; engine coi là không có giá (không kích delist vì < 2 ngày). Ảnh hưởng 1 sự kiện/seed ở ô E2.
3. 8/25 212 cụm E0X0 lệch phút thoát (đều STOP_LOSS_DONE); status khớp 99,4 % (chưa tách nguyên nhân 0,6 % lệch nhãn; phút thoát và PnL vẫn khớp 99,9 %).
4. ROI "cụm" ở bảng mô tả gồm cả chân DCA (X0), nên E0X0 +2,01 % hơi khác D1 của D0 (+1,96 %, chỉ leg SMALLWAVE).
5. Sanity/parity khớp gần tuyệt đối vì E0X0 chính là chân VA được engine tái lập; số 8 cụm lệch không đáng kể với cửa.
6. Cache OHLC Aerospike (`~/claude_master/w3/sw_entry_p0/ohlc`, 0,74 GB) + funding + sim_*.parquet giữ lại cho audit; tái tạo được (se_ohlc.py fetch ~35′). Có thể xoá sau audit.
