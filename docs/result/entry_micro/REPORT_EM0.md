# REPORT_EM0 — ENTRY_MICRO: TIMING_FIN + FLOW_TILT (chỉ DEV)

Ngày **2026-12-03**. Người chạy: claw/UniDeep (`~/claude_master/w3/emicro/`). Pre-reg `PREREG_ENTRY_MICRO_1203.md` sha256 `449a0c8fa8f8e171fb25b800630cb316c5df66e72ac9778953aefb11ce5747d7`.
Seed: a1, s7, s13, s21, s99, s123, s777, s2024. Cắt DEV: `start < 2024-06-16 00:00 +07` ⇔ `s_ms < 1718470800000` (UTC). Mọi ts thị trường đọc vào đều assert `< 1719792000000` (2024-07-01 UTC). Nguồn tick: data.binance.vision (aggTrades daily + klines 1m monthly), sha256 với `.CHECKSUM`, cắt cửa sổ và xoá zip ngay.

## 0. Kiểm hợp lệ V1..V6 (chạy TRƯỚC khi đọc số)

| Mã | Ngưỡng pre-reg | Đo | Kết |
|---|---|---|---|
| V1 tải | sha256 khớp 100%; liệt kê file thiếu | aggTrades: 2440/2440 file sha OK, 0 thiếu; klines: 1915/1922 file sha OK, 7 thiếu (danh sách dưới) | PASS |
| V2 phủ | ≥98% sự kiện có ≥1 print taker-mua trong [τ_now, τ_now+30 s]; ≥95% chân đủ F1 | 99.815% sự kiện; F1 đủ 100.000% số chân (100.000% sự kiện) | PASS |
| V3 close_M vs kline | lệch tương đối ≤1e-6 ở ≥85% | 100.000% (n=4332), p95=0.0, max=0.0 | PASS |
| V4 entry vs close_M | báo phân bố (không phải cổng) | n=2370; p5=p50=p95=1.0000; tỉ số<0,99: 0.93% (min 0.324); >1,01: 0.04% | báo |
| V5 nhân quả | chèn giá trị cực lớn vào nến M+1, F1/F2 không đổi | F1=0.377 → 0.377; F2=0.003 → 0.003 | PASS |
| V6 tái lập | 3 sự kiện ngẫu nhiên in đủ print | XVS eid=4209, SAND eid=3376, STRAX eid=3632 | PASS |

File thiếu kline: `AXL_2024-02`, `COMBO_2023-05`, `ENA_2024-03`, `GAL_2022-04`, `MYRO_2024-02`, `RNDR_2023-01`, `YGG_2023-07` (không có tháng đó trên Vision; các sự kiện liên quan chỉ mất F2, xem mục 3).

**Tập chân theo kỳ** (8 seed, `start < 2024-06-16 +07`):

| Kỳ | chân | chân đầu cụm | sự kiện E | symbol | BIG_DOWN | DCA |
|---|---|---|---|---|---|---|
| 2021H2 | 4680 | 4680 | 987 | 121 | 256 | 0 |
| 2022 | 4856 | 4608 | 1326 | 141 | 160 | 248 |
| 2023 | 6067 | 6063 | 1306 | 212 | 400 | 4 |
| 2024H1 | 3317 | 3309 | 713 | 173 | 368 | 8 |
| Tổng | 18920 | 18660 | 4332 | 276 | 1184 | 260 |

## 1. TIMING_FIN — quyết định sớm 2 giây

`P(τ)` = VWAP print taker-mua từ `τ+L` tới đủ notional `N` (3 s, nới 30 s = `thin`; thiếu = `short`, phần thiếu ở print cao nhất). `c(τ)=P(τ)/close_M−1` (bps). `Δ=c(66,5)−c(64,5)`, trọng số đều trên sự kiện E; `L=0,25` chính, `0,50` cho điều kiện (c).

| Kỳ | n | TB Δ (bps) | CI90 | n ngày | Δ tại L=0,10 | Δ tại L=0,50 |
|---|---|---|---|---|---|---|
| 2021H2 | 987 | -1.397 | [-3.235, 0.442] | 23 | -1.615 | -1.085 |
| 2022 | 1325 | 2.549 | [-0.075, 5.822] | 38 | 2.454 | 2.243 |
| 2023 | 1299 | 0.290 | [-3.374, 3.523] | 49 | -0.436 | -1.239 |
| 2024H1 | 713 | 4.084 | [0.818, 6.490] | 26 | 4.473 | 4.828 |
| POOLED | 4324 | 1.223 | [-0.313, 2.798] | 136 | 0.990 | 0.864 |

**Bốn điều kiện GO-KỸ-THUẬT:**

| Điều kiện | Ngưỡng | Đo | Kết |
|---|---|---|---|
| (a) | TB Δ ≥ 2,0 bps và cận dưới CI90 > 0 | TB 1.223 bps, cận dưới -0.313 | KHÔNG |
| (b) | TB Δ > 0 ở ≥3/4 kỳ | 3/4 kỳ dương (2022 +2.549, 2023 +0.290, 2024H1 +4.084; 2021H2 -1.397) | ĐẠT |
| (c) | TB Δ > 0 tại L=0,50 | 0.864 bps | ĐẠT |
| (d) | Δ(bps)×Σnotional a1 DEV ≥ 1% ΣPnL a1 DEV | theo nghĩa USD: 201.619 USD vs 1%×57921.974 = 579.220 USD | KHÔNG |

Bản trong số theo sự kiện của (d): `Σ(Δ_i/1e4 × N_i) = 398.698 USD` — cũng dưới ngưỡng 579.220 USD.

**Kết luận mục 1: ĐÓNG (không GO-KỸ-THUẬT).** Điều kiện (a) và (d) không đạt; (b),(c) đạt. Giữ quyết định ở +6,5 s, không đổi gì ở P0. Δ dương nhẹ (mua sớm rẻ hơn trung bình 1,22 bps) nhưng CI chứa 0 và dưới ngưỡng 2 bps; kỳ 2021H2 còn âm. Không có cơ sở kỹ thuật để đổi timer.

**Đường cong mô tả (không chấm), TB c(τ) bps toàn DEV:**

| τ−s (s) | 61.5 | 62.0 | 63.0 | 64.0 | 64.5 | 65.0 | 66.5 | 68.0 | 70.0 | 75.0 | 90.0 | 120.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TB c(τ) | 1.654 | 1.681 | 3.147 | 3.821 | 4.051 | 4.656 | 5.273 | 6.353 | 6.360 | 7.465 | 10.120 | 12.676 |

Cờ tính P tại Δ: ok 3839, thin 465, short 20, noprint 8 (tổng 4332). close_M có đủ cho 4332/4332 sự kiện.

## 2. FLOW_TILT — nghiêng size theo taker bán trong cú sập

Mẫu: 1736 chân ĐẦU cụm của seed a1 (2022–2024H1, 100 ngày). F1 đủ 100%; F2 có 1676 chân (96.54%). F1 `tss15 = 1−2Σtbq/Σq` (15 nến M−14..M); F2 `sellz = lnΣ(q−tbq) − ln median(tổng 15′ trượt 7 ngày trước)`. Kết quả: `profit` (ROI %).

| Đặc trưng | IC gộp | CI 1 phía (2,5% / 5%) | p(IC≤0) | 2022 | 2023 | 2024H1 | bỏ 5% lãi nhất | corr pred15m | corr symbolPred | Holm α / cận dưới | QUA P0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | -0.011 | [-0.083, -0.073] | 0.570 | 0.009 | -0.067 | 0.040 | -0.002 | 0.264 | 0.207 | 0.025 / -0.083 | KHÔNG |
| F2 | -0.011 | [-0.086, -0.075] | 0.591 | -0.002 | -0.024 | -0.022 | -0.004 | 0.159 | 0.177 | 0.05 / -0.075 | KHÔNG |

- F1: (a)=không, (b)=không, (c)=không; trùng thông tin gate/S1: không (|corr| max 0.264 ≤ 0,5).
- F2: (a)=không, (b)=không, (c)=không; trùng thông tin gate/S1: không (|corr| max 0.177 ≤ 0,5).

**Kết luận mục 2: KHÔNG QUA P0 cho cả F1 và F2.** IC gộp âm nhẹ (F1 -0.011, F2 -0.011) và cận dưới CI một phía < 0; không kỳ nào đủ cả 3 tiêu chí (b),(c); chiều âm không có ý nghĩa thống kê nên chỉ báo, không GO (chiều đã chốt trước). Không đặc trưng nào trùng mạnh với gate/S1.

**Robustness 8 seed — IC(F, profit) gộp 2022–2024H1 (chân đầu mỗi seed):**

| Đặc trưng | a1 | s7 | s13 | s21 | s99 | s123 | s777 | s2024 |
|---|---|---|---|---|---|---|---|---|
| F1 | -0.011 | -0.028 | -0.025 | -0.012 | -0.005 | -0.016 | -0.022 | -0.005 |
| F2 | -0.011 | -0.017 | -0.001 | -0.008 | 0.012 | -0.001 | -0.030 | 0.017 |

**Tilt mô tả (không chấm, bỏ qua ràng buộc vốn — không phải kỳ vọng hệ):** `w=clip(1+0,5z, 0,5; 1,5)`, `ΔΣPnL=Σ(w−1)pnl`.

| Đặc trưng | 2021H2 | 2022 | 2023 | 2024H1 | Gộp 2022–2024H1 |
|---|---|---|---|---|---|
| F1 | -140.222 / nền 6946.697 | 1394.339 / nền 3484.698 | -1971.442 / nền 33349.047 | 896.393 / nền 12830.014 | 319.289 / nền 49663.759 (n=1736) |
| F2 | 1635.993 / nền 6946.697 | -72.579 / nền 3484.698 | 3061.164 / nền 33349.047 | 1277.176 / nền 12830.014 | 4265.761 / nền 49663.759 (n=1736) |

## 3. Điều bất thường / giới hạn

1. **Sự kiện tập trung theo ngày sập:** 4332 sự kiện chỉ trên **136 ngày +07** (nhiều nhất 158 sự kiện/ngày). Bootstrap cụm ngày vì vậy có ít đơn vị (23/38/49/26 theo kỳ; gộp 136), CI rộng. Đây là bản chất tín hiệu, không phải lỗi.
2. **Cột `maxmin15m` rỗng 100%** trong printDone; `lastentry == entry` 100%. V4: `entry/close_M` bằng đúng 1,0 ở 99.03% chân a1 (p5=p50=p95=1,0000), nhưng có đuôi trái 0.93% (nhỏ nhất 0.324) tập trung ở vài mốc sập, và đuôi phải 0.04% (lớn nhất 1.106). Không thấy một mức 'chi phí vào bucket' đều như brief giả định; đuôi trái là các lần giá rơi tiếp sau close_M (hoặc giả định khớp của sim).
3. **Sự kiện loại khỏi TIMING:** noprint 8 (0.18%), không có close_M 0. 20 sự kiện `short` vẫn tính (VL tính theo print cao nhất).
4. **Kline thiếu 7 tháng** (mục 0) → F2 = NaN ở 103 sự kiện (2,4%); F1 vẫn đủ 100% vì chỉ cần 15 nến quanh M.
5. **Đường cong c(τ) tăng đơn điệu** từ 1,65 bps (61,5 s) lên 12,68 bps (120 s): mua càng muộn càng đắt sau cú sập; Δ dương nhưng nhỏ hơn ngưỡng. 2021H2 Δ âm, 2024H1 Δ dương mạnh — không ổn định theo thời gian.
6. **F2 tilt mô tả +4265.761 USD** trên nền 49663.759 USD nhưng IC ≈ 0: chênh lệch do đuôi/phân bố và cách chuẩn hoá z, không phải bằng chứng tín hiệu; không dùng để GO (và bỏ qua ràng buộc vốn).
7. **V3 khớp 100%** (khác EXEC 91,8%): ở đây so `close_M` = print cuối cùng trước biên phút với close kline cùng nến, đúng định nghĩa, không dính lỗi gán biên phút.
8. Tải: aggTrades 16.55 GB + klines 2.87 GB (zip xoá ngay), out cuối 0.42 GB.

## 4. Kiểm tay GMT+7 ↔ UTC (3 ví dụ)

| start (GMT+7) | s_ms (UTC, int64) | UTC | +07 |
|---|---|---|---|
| 2021-07-09 07:41 | 1625791260000 | 2021-07-09 00:41:00+00:00 | 2021-07-09 07:41:00+07:00 |
| 2022-03-14 00:00 | 1647190800000 | 2022-03-13 17:00:00+00:00 | 2022-03-14 00:00:00+07:00 |
| 2024-06-15 23:59 | 1718470740000 | 2024-06-15 16:59:00+00:00 | 2024-06-15 23:59:00+07:00 |

## 5. Tái lập

```bash
cd ~/claude_master/w3/emicro
python3 code/em0_legs.py                       # out/legs.parquet, out/events.parquet, out/need.json
flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_fetch.py agg 4
flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_fetch.py kl 4
flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_timing.py   # out/timing.json
flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 code/em0_flow.py     # out/flow.json
python3 code/test_em0.py                       # unit test (assert)
nice -n 15 python3 code/em0_valid.py           # out/valid.json, out/v6_samples.json
python3 code/em0_finalize.py                   # out/em0_result.json
python3 code/em0_report.py                     # REPORT_EM0.md
```

Đầu ra chính: `out/legs.parquet` (18920 chân), `out/events.parquet` (4332 sự kiện), `out/timing.json`, `out/flow.json`, `out/valid.json`, `out/v6_samples.json`, `out/em0_result.json`. SHA256: `SHA256SUMS_EM0.txt`.

