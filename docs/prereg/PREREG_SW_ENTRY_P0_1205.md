# PREREG SW_ENTRY_P0 — 05/12/2026 (MASTER) — viết TRƯỚC khi có số
Owner 05/12 18:17: "giới hạn/giảm size chỉ là 1 cách… rõ ràng có tín hiệu tốt ⇒ tìm chiến lược vào cho hợp lý".
Căn cứ (SW_SLEEVE_D0 421880c3, đã audit): chân sập-nhỏ (SW) ROI TB +1,96 %, win 79 %, NHƯNG 21 % dính time-stop 168 h (TB −15,2 %), 2022 âm, và lỗ trùng các đợt DD của nền ⇒ vấn đề nằm ở ĐUÔI TRÁI + thời điểm/giữ lệnh, không phải tỉ lệ thắng.
Giả thuyết: (H-E) vào SAU khi có xác nhận bật/ổn định tránh được ca "sập nhỏ hoá sập lớn"; (H-X) thoát ngắn, không DCA cắt đuôi trái.
CẢNH BÁO: lần nhìn DEV thứ 4 cho ý này ⇒ IN-SAMPLE; trọng tài = VALIDATION máy 1 lần (cần owner).

## Tập tín hiệu (khoá)
Sự kiện SW = (seed, đợt D15 nhân quả ERRATA2, coin) đúng như chân SMALLWAVE leg0 của run VA `swp1-va-<seed>` (8 seed). Chỉ < 2024-07-01. Mô phỏng OFFLINE trên nến 1 phút, chi phí như exit_engine_b (`~/claude_master/w3/opt/b/code/exit_engine_b.py`, parity V2 ≥ 99 % với Java) — xác nhận lại parity E0X0 với chân VA thật trước khi chấm (≥ 95 % cụm khớp thoát ±1′, nếu không ⇒ DỪNG).

## Lưới 3 × 3 = 9 ô (khoá)
Vào:
- E0: như VA (phút gốc của chân SW).
- E1: xác nhận bật — phút đầu tiên t ≥ phút gốc mà close(t)/close(t−15) − 1 ≥ 0 của CHÍNH coin đó, trong ≤ 120′; không có ⇒ bỏ.
- E2: ổn định — phút kết thúc đợt (sau 15′ liên tiếp không hot), nếu ≤ 240′ từ phút gốc; không ⇒ bỏ.
Giá vào = close phút quyết định (như X14 printDone).
Thoát:
- X0: engine nền (trailing + DCA −50/−75/−90 % + time-stop 168 h, X14 như nền).
- X1: KHÔNG DCA, trailing nền, time-stop 48 h.
- X2: KHÔNG DCA, trailing nền, time-stop 24 h.

## Chấm (như D4 của SW_SLEEVE_D0, s = 0,25 cố định)
Danh mục = nền tsx-x14-<seed> (không đổi) + nhánh SW ô (E,X), size leg0 = 0,25 × 0,0225 × E_nền(t−1′); không chiếm K24/U/q_t (CẬN TRÊN). MTM ngày.
Cửa mỗi ô (Holm 9 cho (a)):
 (a) ΔCalmar > 0 ở ≥ 7/8 seed và CI90 bootstrap cận dưới > 0;
 (b) ΔmaxDD trung vị ≥ −1 pp;
 (c) PnL nhánh 2022 trung vị ≥ 0;
 (d) PnL nhánh > 0 ở ≥ 3/4 kỳ (2021H2/2022/2023/2024H1).
Mô tả thêm (không cửa): ROI/chân, win, đuôi 5 %, tỉ lệ bị bỏ (E1/E2), chân mở trong 5 đợt DD sâu nhất nền.
Sanity: ô E0X0 phải tái lập D4 s=0,25 của D0 (ΔCalmar trung vị −0,311 ±0,03) — lệch ⇒ DỪNG.
Đạt ≥ 1 ô ⇒ chọn 1 ô Calmar cao nhất ⇒ prereg P1 Java (sleeve flag, xử lý trùng symbol/margin) ⇒ VALIDATION máy. Không ô nào đạt ⇒ ĐÓNG hẳn họ "đón sập nhỏ".
Không thêm ô, không đổi ngưỡng sau khi thấy số.
