# PREREG SW_SLEEVE_D0 — 05/12/2026 (MASTER) — viết TRƯỚC khi đọc số mới
Bối cảnh: SMALL_WAVE P1 đóng (77b33126). Owner 05/12: "rõ ràng bỏ qua các nhịp crash nhỏ… tách 2 nhánh song song dùng chung vốn, flag riêng".
Cảnh báo: DEV đã nhìn 3 lần cho ý này ⇒ mọi kết quả D0 là IN-SAMPLE; trọng tài cuối là VALIDATION máy 1 lần.

## Dữ liệu (chỉ đọc, KHÔNG chạy sim mới)
Run P1 có sẵn: nền tsx-x14-<seed>, VA swp1-va-<seed>, VB swp1b-vb-<seed>; 8 seed a1,s7,s13,s21,s99,s123,s777,s2024. CHỈ < 2024-07-01. MTM ngày như score_p1 (fill kl v3).

## D1–D3 (mô tả, không cửa)
- D1 chân SMALLWAVE (VA): số, ROI TB/trung vị, theo năm, theo bậc sâu đợt, lý do thoát, thời gian giữ.
- D2 phân rã ΔPnL VA−nền = (i) PnL chân SW + (ii) PnL chân nền bị mất + (iii) chân nền còn lại đổi size (do U dùng chung trong b = min(0,045C; 0,0225C(1−U/0,6))) + (iv) chân nền mới/đổi do q_t phản hồi.
- D3 chân SW đang mở trong 5 đợt DD sâu nhất của nền (ngày, số chân, đóng góp DD).
- D-VB: VB cắt chân nền nào (phút PASS thứ ≥2 trong đợt): ROI các chân bị cắt theo năm; đóng góp DD của chúng trong 5 đợt DD sâu nhất.

## D4 — cận trên "nhánh độc lập" (offline, có cửa đi P2)
Danh mục ghép = nền (không đổi) + chân SW của VA tách ra, size cố định s × size leg0 danh nghĩa nền (không chiếm slot K24, không đổi U nền, không nạp q_t). s ∈ {0,25; 0,5} khoá trước.
GO-P2 (Java sleeve flag) nếu ở ÍT NHẤT một s:
 (a) ΔCalmar MTM ngày > 0 ở ≥ 7/8 seed và trung vị > 0;
 (b) ΔmaxDD (MTM ngày) không tệ hơn −2 pp trung vị;
 (c) PnL nhánh SW năm 2022 trung vị ≥ 0;
 (d) PnL nhánh SW > 0 ở ≥ 3/4 kỳ (2021H2/2022/2023/2024H1).
Không đạt ⇒ ĐÓNG hẳn hướng "đón nhịp sập nhỏ" (kể cả dạng sleeve).
Ghi chú: D4 là CẬN TRÊN (bỏ qua xung đột vị thế cùng symbol, margin, gộp one-way) — đạt D4 chưa đủ; P2 cần prereg riêng.

## Hướng phụ (CHỈ ghi nhận, không chấm ở D0): giới hạn số chân/đợt hoặc giảm size phút PASS sau trong đợt (từ dấu hiệu VB giảm DD) — nếu mở cần prereg riêng.
