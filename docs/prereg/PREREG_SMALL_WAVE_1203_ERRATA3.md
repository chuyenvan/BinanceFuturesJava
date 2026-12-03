# PREREG_SMALL_WAVE_1203 — ERRATA3 (03/12/2026 ~22:30 +07) — sửa đặc tả V-B + chốt 4 điểm minor. Viết TRƯỚC khi có số P1.
Nguồn: A1 audit code `~/claude_master/w3/swave_p1/audit/A1_CODE.md` (PASS-WITH-MINOR). Chưa có run biến thể nào được chấm.

## 1. Sửa V-B (M4 — lỗi thiết kế MASTER trong ERRATA2 §3)
- Hiện tượng (smoke a1, chỉ đếm): coin PASS bị khoá không vào lệnh ⇒ không thành "coin đang giữ" ⇒ ở lại pool và nạp r cao mỗi phút
  ⇒ q_t bị đẩy lên; số phút PASS toàn run VB 8 086 vs nền 3 220; 2022Q1 VB 0 PASS vs nền 103. Như vậy V-B theo ERRATA2 đo
  "first-only + ngưỡng gate trôi", không phải ý tưởng first-only.
- Đặc tả mới: trong thời gian KHOÁ, coin có r ≥ q_t (PASS) mà bị chặn mở được đưa vào tập `blocked_held` — xử lý Y NHƯ coin đang giữ
  ở nền (loại khỏi pool ứng viên và KHÔNG nạp r vào GateRatioBuffer) cho tới khi khoá kết thúc; hết khoá thì tập này xoá rỗng.
  Mục tiêu: động học bộ đệm q_t gần nền nhất có thể. Mọi phần khác của ERRATA2 §3 giữ nguyên.
- Phải có unit test cho hành vi này và chạy lại PARITY OFF a1 (md5 trùng tsx-x14-a1) + smoke VB (chỉ đếm: phút khoá, số PASS theo quý
  so với nền — kỳ vọng cùng cỡ nền).

## 2. V-A giữ nguyên
Hiệu ứng phản hồi (run V-A giữ thêm coin ⇒ ít ứng viên ⇒ q_t thấp hơn ⇒ admit nhiều hơn: 703 đợt vs 294 ở P0) là hành vi thật của hệ
khi bật V-A, KHÔNG sửa. Ô VA chạy bằng jar 480c9ea0 (đã A1); ô VB, VAB chạy bằng jar mới sau sửa §1 (đường V-A không đổi — A1 kiểm diff).

## 3. Chốt các minor
- M1: V-B khoá cả phút PASS ngoài đợt — giữ đúng chữ ERRATA2 (33/34 lần khoá smoke nằm trong đợt).
- M2: TAIL = phút hot cuối + 15′ lặng + 60′ = +75′ — giữ đúng chữ ERRATA2 (khác P0 +60′, ghi nhận).
- M3: Calmar CHÍNH = MTM theo NGÀY (gvz_mtm cuối ngày UTC) như ERRATA2; maxDD theo phút báo phụ, không dùng cho cửa.
- M7: trước khi chấm biến thể, script chấm phải tái lập Calmar/maxDD nền 2024H1 khớp nguồn tham chiếu có sẵn
  (`docs/result/GOLIVE_QUARTERLY.md` quarterly_x14 / mtm_vision) — không khớp ⇒ dừng báo MASTER.
- M5: parity chỉ seed a1 — chấp nhận (cùng jar, cùng code path; OFF không chạy đường mới).
