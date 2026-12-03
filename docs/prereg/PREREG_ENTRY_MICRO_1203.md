# PREREG_ENTRY_MICRO_1203 — TIMING_FIN + FLOW_TILT (P0, chỉ đo trên DEV)

Ngày 2026-12-03 15:40 +07. Người thiết kế: MASTER. Người chạy: claw (OpenClaw) trong `~/claude_master/w3/emicro/`.
Chỉ đạo owner 03/12: "đồng ý cả 2 việc define kĩ cho claw làm". Commit file này TRƯỚC khi tải dữ liệu / đo.

## 0. Phạm vi và luật dữ liệu
- Chỉ DEV: lệnh có `start` (GMT+7) < 2024-06-16 00:00 +07. Không đọc dữ liệu thị trường ≥ 2024-07-01.
- Tập lệnh: printDone gói X14 8 seed `~/kaggle_sim/out/tsx-x14-{a1,s7,s13,s21,s99,s123,s777,s2024}/storage/printDone.csv`.
  Seed chính = a1. Sự kiện duy nhất E = (sym, start) gộp 8 seed (đo giá khớp không phụ thuộc seed).
- Quy ước: `start` = giờ MỞ nến tín hiệu M theo GMT+7 ⇒ s_ms (UTC) = start − 7h. Hệ quyết định sau khi nến M đóng:
  live hiện tại in `[GATE]` ở giây +6,5 của phút M+1 ⇒ τ_now = s_ms + 66,5 s. Ingestor WS chốt nến ở +4,0 s ⇒ τ_new = s_ms + 64,5 s
  (4,0 s + 0,5 s tính toán, cố định trước).
- Nguồn tick: không có trong kho nội bộ (dữ liệu EXEC 1012 đã xoá) ⇒ tải Binance Vision `futures/um/daily/aggTrades` và
  `futures/um/monthly/klines/1m` (lý do: cần taker buy và print từng giao dịch; Aerospike `kline_1m_opt` không có taker).
  Kiểm sha256 với `.CHECKSUM`, cắt cửa sổ, xoá zip ngay. Mẫu code tham khảo: `research/analysis/exec_fetch.py`.

## 1. TIMING_FIN — quyết định sớm 2 giây có rẻ hơn không
- Giá khớp P(τ) = VWAP các print taker-mua (`is_buyer_maker = false`) từ τ + L tới khi đủ notional N; nếu 3 s chưa đủ thì nới tới
  30 s (cờ `thin`); 30 s vẫn thiếu ⇒ phần thiếu tính ở print cao nhất (cờ `short`). L = 0,25 s (chính); 0,10 / 0,50 (độ nhạy).
  N = `margin` của dòng printDone a1 (notional); sự kiện không có ở a1 ⇒ trung vị margin của các seed có.
- Chi phí c(τ) = P(τ)/close_M − 1 (bps); close_M = giá print cuối cùng có transact_time < s_ms + 60 000.
- **Chỉ số chính** Δ = c(66,5) − c(64,5) (bps, dương = quyết định sớm rẻ hơn), trên mọi sự kiện E.
- Mô tả (không chấm): đường cong TB c(τ) với τ − s_ms ∈ {61,5; 62; 63; 64; 64,5; 65; 66,5; 68; 70; 75; 90; 120} s.
- Kỳ: 2021H2, 2022, 2023, 2024H1 (theo s_ms +07). CI90 bootstrap cụm NGÀY +07, 2 000 lần, seed 20261203.
- **GO-KỸ-THUẬT (cả 4):** (a) TB Δ (trọng số đều) ≥ 2,0 bps và cận dưới CI90 > 0; (b) TB Δ > 0 ở ≥ 3/4 kỳ;
  (c) TB Δ > 0 khi L = 0,50; (d) Δ (bps) × Σ notional chân a1 DEV ≥ 1 % ΣPnL a1 DEV. Không đạt ⇒ ĐÓNG, giữ +6,5 s.
- GO chỉ dẫn tới: prereg riêng sửa timer jar (default giữ +6,5 s, cờ bật), A1 code, đo lại trên live — làm SAU pilot. Không đổi gì ở P0.

## 2. FLOW_TILT — nghiêng size theo cường độ taker bán trong cú sập
- Giả thuyết (chiều chốt trước): coin bị taker bán mạnh hơn trong 15 phút trước tín hiệu hồi tốt hơn (Kitron & Wengrowicz 2026).
  Prior THẤP: B4 `tss_reversal` đảo dấu theo năm (VZ_B4_CONFIRM), CONF_SIZE p 0,55, mọi filter cũ cắt leg vẫn lãi.
- Đặc trưng (chỉ nến 1m Vision có `taker_buy_quote_volume`, chỉ nến ≤ M — nến M đã đóng trước quyết định):
  - F1 `tss15` = 1 − 2·Σtbq/Σq trên nến M−14..M (dương = taker bán ròng).
  - F2 `sellz` = ln Σ(q − tbq) trên M−14..M − ln(trung vị tổng-15-phút-trượt của (q − tbq) trong 7 ngày trước, nến
    M−10 094..M−15). Thiếu > 20 % nến trong 7 ngày ⇒ NaN (loại, báo số).
- Kết quả: `profit` (ROI %) của dòng printDone seed a1, chỉ dòng là CHÂN ĐẦU của cụm (claw xác định bằng cột, ghi rõ trong CHOICES;
  không chắc ⇒ [MO] và dừng). Robustness: 8 seed.
- Chuẩn hoá nhân quả: z_t = (F − mean)/sd trên các chân TRƯỚC t (mở rộng dần, tối thiểu 200 chân); 2021H2 chỉ để khởi động.
- **Chỉ số chính:** Spearman IC(F, profit) gộp 2022–2024H1; CI bootstrap cụm ngày 2 000 lần seed 20261203.
- **QUA P0 (mỗi đặc trưng, Holm trên 2):** (a) IC > 0 và cận dưới CI một phía mức Holm (0,05/2 rồi 0,05) > 0;
  (b) IC > 0 ở cả 2022, 2023, 2024H1; (c) bỏ 5 % chân lãi nhất vẫn IC > 0; (d) báo |Spearman(F, pred15m)|, |Spearman(F, symbolPred)| —
  nếu > 0,5 ghi "trùng thông tin gate/S1" (không phải điều kiện).
- Mô tả (không chấm): tilt w = clip(1 + 0,5·z, 0,5, 1,5); ΔΣPnL = Σ(w − 1)·pnl theo kỳ, kèm ΣPnL nền. Ghi rõ: bỏ qua ràng buộc vốn ⇒
  không phải kỳ vọng hệ.
- IC âm có ý nghĩa ⇒ báo, KHÔNG GO (chiều đã chốt). Qua P0 ⇒ prereg P1 sim Java iso-notional 8 seed (owner duyệt; owner 10-19 không
  muốn tăng size — tilt giữ tổng notional, mức tối đa ×1,5 mỗi chân phải nói rõ khi xin duyệt).

## 3. Kiểm hợp lệ (bắt buộc, ghi trong REPORT trước mọi số)
- V1 tải: sha256 khớp 100 %; liệt kê file thiếu.
- V2 phủ: ≥ 98 % sự kiện E có ≥ 1 print taker-mua trong [τ_now, τ_now + 30 s]; ≥ 95 % chân có đủ F1.
- V3 close_M từ aggTrades vs close kline Vision cùng nến: lệch tương đối ≤ 1e-6 ở ≥ 85 % (EXEC từng đo 91,8 % do gán biên phút) —
  dưới 85 % ⇒ dừng báo.
- V4 `entry` printDone vs close_M: báo phân bố tỉ số (sim X14 có chi phí vào bucket) — không phải cổng.
- V5 nhân quả: unit test chứng minh F chỉ dùng nến ≤ M (chèn giá trị cực lớn vào nến M+1 không đổi F).
- V6 tái lập: 3 sự kiện ngẫu nhiên (seed 20261203) in đủ print dùng để tính P(64,5), P(66,5).

## 4. Không được
Không tune L, τ, N, cửa sổ 15′, 7 ngày, hệ số 0,5 sau khi thấy số. Không thêm đặc trưng. Không đọc 2024-07 trở đi. Không gọi số
ΔΣPnL mô tả là lợi nhuận kỳ vọng.
