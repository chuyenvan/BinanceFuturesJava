# PREREG WAVE_TAPER — 05/12/2026 (MASTER) — viết TRƯỚC khi có số
Owner 05/12 16:15 duyệt hướng "giảm size" (không cắt lệnh) cho các phút vào lệnh sau trong cùng một đợt sập.
Căn cứ: SW_SLEEVE_D0 (421880c3) — chân nền ở phút PASS ≥ 2 trong đợt giải thích trung vị 93 % mức sụt ở 2 đợt DD sâu nhất nhưng vẫn lãi ngoài sập; VB (cắt hẳn) trượt vì mất CAGR.
CẢNH BÁO: dấu hiệu lộ ra từ DEV ⇒ DEV là IN-SAMPLE; trọng tài = VALIDATION máy 1 lần (2024-07-15→2025-12-31), rồi HO 2026 theo quyết định owner.

## Định nghĩa (khoá)
- Đợt = đợt D15 NHÂN QUẢ của ERRATA2 (SMALL_WAVE, d751142a): ACTIVE từ phút hot đầu, kết thúc sau 15′ liên tiếp không hot. Dùng lại code SwavePolicy (worktree ~/src_wt_swave), KHÔNG đổi định nghĩa.
- k = thứ tự của phút trong đợt mà hệ nền mở ≥ 1 leg0 mới (DCA không tính). Mọi leg0 cùng phút dùng chung k. Phút vào lệnh ngoài đợt: k = 1.
- Hệ số m(k) nhân vào size leg0; mọi leg DCA của cụm kế thừa m của leg0. Gate, S1, K24, q_t, thoát lệnh, time-stop, X14 KHÔNG đổi.
- Biến thể (cờ SIM_WAVE_TAPER, mặc định OFF; OFF phải byte-identical tsx-x14-a1 md5 dc62609b):
  - T-A: m = 1 nếu k = 1; 0,5 nếu k ≥ 2.
  - T-B: m = max(0,25; 0,7^(k−1)).
  - T-C: m = 1 nếu k ≤ 2; 0,5 nếu k ≥ 3.

## Chạy
8 seed ghép cặp a1,s7,s13,s21,s99,s123,s777,s2024 vs nền tsx-x14-*; chấm DEV < 2024-07-01; MTM ngày như score_p1 (fill kl v3). 24 run Kaggle.

## Cửa (mỗi biến thể; Holm 3 cho (a))
(a) ΔCalmar MTM ngày > 0 ở ≥ 7/8 seed và CI90 bootstrap ghép cặp cận dưới > 0;
(b) ΔmaxDD (MTM ngày) trung vị ≥ 0 (DD không được tệ hơn);
(c) CAGR biến thể ≥ 0,75 × CAGR nền (trung vị seed) — chặn kiểu VB cắt quá tay;
(d) ΔCalmar trung vị > 0 ở ≥ 3/4 kỳ (2021H2 / 2022 / 2023 / 2024H1) — không chỉ nhờ 2022.
Đạt ⇒ chọn 1 biến thể Calmar cao nhất ⇒ đề xuất VALIDATION máy 1 lần (cần owner). Không đạt ⇒ ĐÓNG.
Không thêm biến thể, không đổi tham số sau khi thấy số.

## Liên quan live
Kết quả nghiên cứu, KHÔNG đổi jar pilot. Nếu qua VALIDATION + HO ⇒ port riêng vào nhánh c3-live, prereg riêng.
