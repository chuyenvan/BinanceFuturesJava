# ERRATA1 — PREREG_WAVE_TAPER_1205 (d3267296) — 05/12/2026, TRƯỚC khi chạy lưới (chưa có số biến thể nào)
Sau A1_CODE (PASS-WITH-MINOR, `~/claude_master/w3/wave_taper/audit/A1_CODE.md`).
- E1 (M3) Cửa (c) BINDING = trung vị theo seed của tỉ số ghép cặp CAGR_biến thể / CAGR_nền ≥ 0,75 (`gc_med_seed_ratio` trong json). Tỉ số các trung vị (`gc_ratio_of_medians`) chỉ báo cáo. Nếu verdict in sẵn của score_wt dùng cách khác, MASTER chấm lại từ json theo E1.
- E2 (M2) Giữ đúng chữ: BIG_DOWN tính là leg0 (6,4 % leg0). Không đổi.
- E3 (M1, M4, M5) Chỉ mô tả khi diễn giải: throttle U bù một phần (leg m=0,5 thực ≈ 0,60× nền; vài leg k=1 vùng 2022-05/11 to hơn nền 2–3×); làm tròn stepSize < 1 % leg; 3–9 cụm giờ thoát đổi do dây chuyền size/DCA.
- Sự cố governance nhỏ: A1 `head -3` printDone smoke in 2 dòng 2025-11-21 (VALIDATION) — không dùng, ghi nhận (lần 2 cùng kiểu ⇒ brief agent sau phải cấm head trên printDone, chỉ đọc qua bộ lọc thời gian).
