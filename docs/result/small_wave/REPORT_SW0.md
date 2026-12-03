# REPORT_SW0 — SMALL_WAVE P0 (DEV, 03/12/2026)

Người chạy: UNIDEEP (OpenClaw), `~/claude_master/w3/swave/`. Đặc tả: `PREREG_SMALL_WAVE_1203.md` (03/12 15:40 +07).
Mốc DEV: mọi ts < `CUT=1719792000000` (2024-07-01 00:00 UTC); entry ≤ `1718557140000` (2024-06-16 23:59 +07).
Nguồn: res1109 1m close; Aerospike `127.0.0.1:3222` ns `test` `kline_1m_opt`/`funding_data` (chỉ `get`);
printDone + `dots_<ARM>.npz` của WG0; engine `exit_engine_b.py` cấu hình X14. Không đọc ≥2024-07-01; không ghi Aerospike.

## 0. Kiểm hợp lệ V1–V4

| check | kết quả | bằng chứng |
|---|---|---|
| V1 tái lập gate a1/8 seed vs printDone (chuẩn WG0 1 %/quý) | **TRUOT 0/8** | `out/v1_repro8.json`: max abs(dev pass) 7,9–35,4 %; max abs(dev seen) 0,37 %. Giống WG0 từng quý: lệch chỉ ở 2021Q4–2022Q3 (cửa sổ bộ đệm 90 ngày đầu). 2022Q4–2024Q2 khớp 0,0 %. |
| V2 engine: 200 cụm a1 ngẫu nhiên (seed 20261203) | **DAT 200/200** | `out/v2.json`: 100 % abs(ROI engine − ledger) ≤ 1e-4; max 9,4e-9; status/minute/price 100 %. |
| V3 nhân quả D15/q | **DAT** | `out/v3.json`: chèn cú sập tương lai (200k phút × 80 coin); D15 và q trước t_c lệch 0,0; hot flags giống 100 % (2.499 giờ). |
| V4 10 đợt 0 PASS sâu nhất | **ĐÃ IN** | `out/v4.json`: 2 coin mới niêm yết <7 ngày, 3 nghi delist, 0 cú nhảy 1m >50 %. Không thấy giá lỗi rõ. |

V1 ghi đúng trạng thái: đây là hạn chế đã biết của WG0 (không đủ 90 ngày trước 2021-12), không phải lỗi mới.
Prereg chỉ đặt điều kiện DỪNG cho V2; V2 DAT nên tiếp tục. P0.1 dùng gate tái lập (mask skipFull WG0) như yêu cầu.

## 1. Đợt theo thị trường (D15) — bậc × kỳ

D15 = trung vị 15′ return qua coin (loại index/stable), 2021-12-01..2024-06-16; phút nóng = D15 ≤ q0,5 % 90 ngày
(tính lại mỗi giờ, warm 7 ngày) và ≤ −1,0 %. 6.555 phút nóng (0,48 %), **1.083 đợt** (1.094 đợt trước cắt entry).

| bậc | kỳ | đợt | 0 PASS | % 0 PASS | max r/q_t p50 | held top-24 TB | % phút full |
|---|---|---:|---:|---:|---:|---:|---:|
| Q1 | 2022 | 7 | 7 | 100,0 | 0,291 | 3,43 | 0,0 |
| Q1 | 2023 | 185 | 176 | 95,1 | 0,362 | 1,54 | 0,0 |
| Q1 | 2024H1 | 23 | 23 | 100,0 | 0,427 | 3,13 | 0,0 |
| Q2 | 2022 | 51 | 44 | 86,3 | 0,303 | 6,16 | 0,0 |
| Q2 | 2023 | 89 | 87 | 97,8 | 0,412 | 1,29 | 0,0 |
| Q2 | 2024H1 | 75 | 71 | 94,7 | 0,465 | 4,22 | 0,0 |
| Q3 | 2022 | 93 | 84 | 90,3 | 0,363 | 5,83 | 0,0 |
| Q3 | 2023 | 58 | 52 | 89,7 | 0,473 | 1,90 | 0,0 |
| Q3 | 2024H1 | 67 | 60 | 89,6 | 0,514 | 3,72 | 0,0 |
| Q4 | 2021H2 | 5 | 5 | 100,0 | 0,383 | 0,00 | 0,0 |
| Q4 | 2022 | 133 | 113 | 85,0 | 0,376 | 6,51 | 0,0 |
| Q4 | 2023 | 42 | 38 | 90,5 | 0,588 | 1,60 | 0,0 |
| Q4 | 2024H1 | 38 | 31 | 81,6 | 0,628 | 4,04 | 0,0 |
| Q5 | 2021H2 | 4 | 4 | 100,0 | 0,384 | 3,91 | 0,0 |
| Q5 | 2022 | 121 | 71 | 58,7 | 0,565 | 6,22 | 0,0 |
| Q5 | 2023 | 54 | 24 | 44,4 | 0,615 | 1,87 | 0,0 |
| Q5 | 2024H1 | 38 | 16 | 42,1 | 0,730 | 5,76 | 0,0 |

Tổng: Q1 215 (95,8 % 0 PASS), Q2 215 (93,9 %), Q3 218 (89,9 %), Q4 218 (85,8 %), Q5 217 (53,0 %).
Theo kỳ: 2021H2 9 đợt (100 %), 2022 405 (78,8 %), 2023 428 (88,1 %), 2024H1 241 (83,4 %).
Lý do 0 PASS: max r/q_t trong đợt p50 = 0,428 (p90 0,708) — đợt hiếm khi chạm q_t; TB 3,73 coin top-24 bị giữ
(max 24); phút sổ đầy = 0,0 % trong cửa sổ đợt (mask skipFull a1 rỗng, các seed khác cũng không trúng phút full).
Khoảng cách tới Q5 trước p50 = 3.774′; q_t đầu đợt / median 90 ngày p50 = 1,00 (1,37 max).
8 seed: 0 PASS toàn bộ 83,4–84,9 % đợt; riêng Q2–Q4 89,9–90,8 % (a1 89,9 %). Đối chiếu WAVE_GATE (mô tả): 108 đợt m(t) ≥ q99,9 %; 1.002/1.083 đợt D15 chồng lấn ít nhất một đợt WAVE_GATE.

## 2. ROI P0.2 (0 PASS) vs P0.3 (có PASS) — engine thật + phí + funding

906 đợt 0 PASS; 870 đợt có ≥1 chân top-5 vào được (36 đợt không còn candidate không bị giữ tại t*).
Engine X14 trên OHLC Aerospike, entry = close nến t* × (1+bucket EXEC: NC 0,0007 / C1 0,0018 / C2 0,0019 / C4 0,0032),
PnL = phí 0,000982 + 1 slip ra 0,000067 + funding; cửa sổ 22 ngày. Mỗi chân 1 USDT, mua đều top-5 S1.

| nhóm | đợt | chân | TB ROI cụm | CI90 (bootstrap đợt) | P(mean>0) | median | % đợt âm |
|---|---:|---:|---:|---|---:|---:|---:|
| P0.2 0 PASS, vào t* = max r/q_t | 870 | 4.291 | **+1,594 %** | [+1,167 %, +2,020 %] | 1,000 | +4,32 % | 28,2 % |
| P0.3 có PASS, vào phút PASS đầu | 177 | 710 | **+2,949 %** | [+1,984 %, +3,816 %] | 1,000 | +5,16 % | 16,9 % |

Tỷ lệ TB P0.2 / TB P0.3 = **0,541** (ngưỡng S-b 0,5); nếu tính TB theo chân (không gộp đợt) là 1,561 % / 2,667 % = 0,585. Ổn định: bỏ 6 đợt OPEN_AT_WINDOW_END (17 chân, MTM −10,2 %)
thì TB P0.2 = +1,676 %. Theo bậc: Q1 +2,63 %, Q2 +0,99 %, Q3 +0,91 %, Q4 +2,08 %, Q5 +1,16 %.
Theo kỳ P0.2: 2021H2 +2,18 % (9 đợt), 2022 −0,23 % (288), 2023 +2,41 % (373), 2024H1 +2,66 % (200).
Trạng thái chân P0.2: 3.352 trail, 922 time-stop, 17 mở tại CUT; P0.3: 604 trail, 106 time-stop.
Kiểm engine trên chính các chân P0.3 khớp ledger: 296 cụm replay, median |ΔROI| = 1,2e-9, 99,3 % ≤1e-4,
status 100 % (`out/p03_ledger_replay.json`); phần lệch còn lại do P0.3 cố ý dùng bucket entry còn ledger X14 không bucket.

## 3. P0.4 — ROI chân X14 thật theo thứ tự phút PASS trong đợt

Cụm ledger a1 (`clusters_r1a3_a1.parquet`, `ret=pnl/capital`), bootstrap cụm NGÀY 2.000 lần.

| nhóm phút PASS | chân | ngày | TB ROI | CI90 |
|---|---:|---:|---:|---|
| phút 1 | 1.214 | 77 | **+4,364 %** | [+3,412 %, +5,158 %] |
| phút 2–5 | 643 | 44 | **+0,271 %** | [−3,116 %, +3,388 %] |
| phút 6+ | 80 | 9 | **+3,514 %** | [+0,775 %, +5,298 %] |

Phút 1 tốt hơn hẳn nhóm 2–5 (CI 2–5 chứa 0): mở cả loạt phút sau phút đầu không thêm ROI, đúng hướng nghi vấn
"mở cả loạt phút làm loãng". Nhóm 6+ chỉ 80 chân/9 ngày, không kết luận.

## 4. Chữ ký S-a..S-d (prereg §4)

| chữ ký | ngưỡng | giá trị | kết quả |
|---|---|---|---|
| S-a | ≥25 % đợt Q2–Q4 có 0 PASS (a1) | **89,9 %** (585/651) | **DAT** |
| S-b | TB P0.2 ≥ 0,5×TB P0.3 VÀ CI90 dưới P0.2 > 0 | 0,541 ≥ 0,5; CI dưới +1,167 % > 0 | **DAT** (sát ngưỡng) |
| S-c | TB P0.2 > 0 ở ≥3/4 kỳ | 3/4: 2021H2 +2,18 %, 2023 +2,41 %, 2024H1 +2,66 %; 2022 −0,23 % | **DAT** (đúng 3/4) |
| S-d | số đợt 0 PASS dùng được ≥20/năm (TB) | 870 đợt / 2,54 năm = **342/năm** | **DAT** |

**Kết luận theo luật prereg: ĐẠT cả 4 chữ ký ⇒ chuyển MASTER viết ERRATA chọn ≤3 biến thể P1** (tôi không tự chọn
biến thể, không chạy thêm biến thể ngoài prereg).

## 5. Bất thường / giới hạn (CHUA GIAI THICH nếu chưa có bằng chứng)

1. **pred.bin 7 seed bị xoá sau WG0.** `~/claude_master/1004/...` không còn; chỉ a1 còn. Đã dùng archive
   `dots_<ARM>.npz` của WG0 + lock printDone; A1 tự dựng lại khớp dots A1 từng phút. Xem `[MO-SW0-1]`.
2. **V1 TRUOT 0/8** đúng như WG0; lệch chỉ ở 2021Q4–2022Q3 do bộ đệm 90 ngày. Không đổi định nghĩa. V2 DAT nên
   không dừng theo prereg.
3. **t* là EX-POST trong đợt.** Chọn phút max r/q_t cần biết hết đợt; P0.2 là "vào giả định" theo prereg, không
   phải quy tắc causal. P1 phải dùng biến thể causal (ngưỡng φ·q_t) — đây là lý do chính khiến S-b chưa đủ để kết luận live.
4. **17 chân OPEN_AT_WINDOW_END** tại CUT: đợt 12–14/06/2024, entry ≤16/06 nhưng X14 `SIM_LOSER_TS_EXT_DAYS`
   có 19/06–10/07 nên time-stop bị hoãn quá CUT. Đã MTM tại close 30/06 (bảo thủ); bỏ ra TB P0.2 +1,676 %.
5. **S-b sát ngưỡng:** ratio 0,541; bootstrap độc lập 2.000 lần P(ratio ≥0,5) ≈ 0,62. **S-c đúng 3/4**: 2021H2 chỉ
   9 đợt (CI chứa 0) và 2022 âm nhẹ. Nếu 2021H2 đảo dấu, S-c thành 2/4 ⇒ TRUOT. Đây là điểm mong manh cần P1 xác nhận.
6. **Chia bậc:** depth liên tục, không ties; đã chia theo hạng đúng 20 %/bậc (`[MO-SW0-4]`). Nếu dùng
   `np.quantile` literal thì Q1..Q5 = 217/216/217/216/217 và S-a = 89,83 % (thay vì 89,86 %) — không đổi kết luận.
   Bậc chỉ để mô tả/S-a, không dùng cho ROI.
7. **0 PASS cao (84 %)** vì cửa sổ đợt ngắn (median 3–4 phút; ±15′/+60′ ≈ 80 phút) trong khi toàn DEV chỉ có 453 phút
   PASS a1. S-a vì vậy gần như chắc chắn đạt; giá trị thông tin nằm ở P0.2/P0.3.
8. **Funding LIT** vẫn là điểm lệch đã biết của engine (ledger 0, engine >0); ảnh hưởng cục bộ, V2 vẫn 200/200.
9. D15 bắt đầu 2021-12 (res1109 không có 2021-07..11); "2021H2" = 12/2021. Không đọc dữ liệu sau CUT.
10. 7/906 cửa sổ 0-PASS không có phút trên lưới market (không có tick) — bỏ khỏi thống kê chẩn đoán, không ảnh hưởng ROI.

## 6. Tái lập

```bash
cd ~/claude_master/w3/swave
python3 code/sw0_gate.py A1                 # A1 từ pred.bin (còn) -> tmp/gate_A1.npz
python3 code/sw0_gate_all.py                # 8 seed -> out/gate_min.parquet + out/v1_repro8.json
python3 code/sw0_waves.py                   # D15 + đợt -> out/waves.parquet
python3 code/sw0_p01.py                     # P0.1 -> out/p01.json/waves_pass.parquet
python3 code/sw0_targets.py                 # t* top-5 -> out/targets_p0{2,3}.parquet
python3 code/sw0_need.py                    # danh sách tháng/mã cần -> tmp/need_ohlc.json
python3 code/sw0_fetch.py                   # Aerospike read-only -> tmp/ohlc (36 tháng, ~33′)
python3 code/sw0_engine.py                  # P0.2/P0.3 ROI -> out/engine_p0{2,3}.parquet
python3 code/sw0_roi.py                     # ROI/CI/S/P0.4 -> out/roi.json
python3 code/sw0_v2.py; python3 code/sw0_v3.py; python3 code/sw0_v4.py
python3 code/sw0_final.py                   # out/sw0_result.json
```

Đầu ra chính: `out/gate_min.parquet` (12.266.368 dòng, 124 MB), `out/waves.parquet`, `out/p01.json`,
`out/engine_p02.parquet`, `out/engine_p03.parquet`, `out/roi.json`, `out/v2.json`, `out/v3.json`, `out/v4.json`,
`out/sw0_result.json`, `CHOICES_SW0.md`, `SHA256SUMS_SW0.txt`. Log: `logs/*.log`.
