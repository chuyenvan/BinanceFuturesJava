# PREREG_SMALL_WAVE_1203 — ERRATA2 (03/12/2026 19:10 +07) — đặc tả NHÂN QUẢ cho code P1 + cách chấm. Viết TRƯỚC khi có code/số P1.
[stated] Owner 03/12 19:03: "thử cả đi cái nào rồi phân tích kết quả" ⇒ P1 chạy cả V-A, V-B, V-AB theo ERRATA1.

## 1. Đợt thị trường nhân quả (dùng chung V-A, V-B; tính trong sim mỗi phút sau khi nến t đóng)
- D15(t) = trung vị qua symbol (có close tại t và t−15; loại index/stable theo đúng danh sách code P0 `docs/result/small_wave/code/`)
  của close[t]/close[t−15] − 1.
- hot(t) ⇔ D15(t) ≤ phân vị 0,005 của D15 trong 90 ngày TRƯỚC t (bộ đệm giá trị theo phút, tính lại đầu mỗi giờ, khởi động 7 ngày
  — chưa đủ 7 ngày thì không hot) VÀ D15(t) ≤ −1,0 %.
- Trạng thái đợt: ACTIVE từ phút hot đầu tiên; kết thúc khi đã qua 15 phút liên tiếp không hot (đợt mới nếu hot lại sau đó).
  TAIL = 60 phút sau khi đợt kết thúc.

## 2. V-A SMALLWAVE_ADMIT (cờ `SIM_SW_ADMIT=1`, mặc định 0)
- Điều kiện tại phút t: đợt ACTIVE; KHÔNG có phút PASS gate nào (≥ 1 ứng viên r ≥ q_t) trong [đầu đợt − 15′, t]; đợt chưa "admitted";
  max r/q_t trên ứng viên phút t (cùng tập ứng viên gate: sau loại coin đang giữ, theo luật skipFull hiện có) ≥ 0,5.
- Hành động: mở top-5 theo S1 (sp thấp = tốt) trong các ứng viên đó, đi đúng đường vào lệnh + sizing + throttle như chân PASS;
  gắn nhãn `level=SMALLWAVE`; đánh dấu đợt admitted (kể cả chỉ mở được < 5). Sổ đầy (managerBudget null) ⇒ bỏ, KHÔNG đánh dấu.
- Không đổi cách nạp r vào GateRatioBuffer; không đổi thoát lệnh X14, DCA, BIG_DOWN.

## 3. V-B WAVE_FIRST_ONLY (cờ `SIM_SW_FIRST_ONLY=1`, mặc định 0)
- Khi một phút PASS mở được ≥ 1 chân tại t0 ⇒ bật KHOÁ: các phút PASS sau KHÔNG mở chân mới cho tới khi: không còn đợt ACTIVE,
  TAIL đã hết, và đã qua ≥ 60 phút kể từ max(t0, phút hot cuối cùng thấy được từ t0). Khoá bật lại ở phút PASS kế tiếp sau khi mở.
- Phút PASS bị khoá vẫn nạp r vào buffer như bình thường (không đổi quota). BIG_DOWN, DCA, thoát lệnh không đổi.

## 4. Chạy và chấm
- OFF (cả 2 cờ 0) phải cho printDone byte-identical với `tsx-x14-a1` (md5) ⇒ dùng lại 8 run nền `tsx-x14-*`; nếu không trùng ⇒
  chạy lại nền 8 seed bằng jar mới, ghi lý do.
- 3 biến thể × 8 seed {a1, s7, s13, s21, s99, s123, s777, s2024}, cùng cấu hình khoá của gói X14 (K24 + skipFull + TS_MKT_EXT X14).
- Chấm CHỈ trên DEV: chân có start < 2024-07-01 +07; MTM theo ngày (gvz_mtm, missing = 0 bắt buộc) 2021-07-01 → 2024-06-30.
  Nếu sim chạy quá 2024-06-30, phần sau là VALIDATION: script chấm phải cắt; người không đọc.
- Calmar = CAGR / |maxDD| trên MTM DEV. Cửa theo ERRATA1 §4; CI90 ΔCalmar = bootstrap 2 000 lần (seed 20261203) trên 8 hiệu ghép cặp;
  Holm trên 3 biến thể (α 0,10 một phía ⇒ 0,033 / 0,05 / 0,10). Báo thêm: số chân SMALLWAVE, số phút PASS bị khoá, chân nền mất, vốn dùng.
