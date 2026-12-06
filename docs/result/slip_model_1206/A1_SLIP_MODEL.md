# A1 ĐỘC LẬP — SLIP_MODEL_1206 — 06/12/2026

- Đối tượng: prereg `docs/prereg/PREREG_SLIP_MODEL_1206.md` @ 4423ee8e (sha256 4f740573… — đã kiểm khớp), kết quả `SLIP_MODEL.md|json` @ aa8a6e34.
- Script A1 (viết TRƯỚC khi đọc `slip_model.py`): `research/slip_model_1206/a1/a1_slip_model.py` (fit + DEV + C2), `a1_gov.py` (quản trị dữ liệu, kiểm cùng nguồn, độ phủ U LOO). Số máy: `research/slip_model_1206/a1/A1_SLIP_MODEL.json`, `a1_gov.json`.
- A1 tự đọc nến fill trực tiếp từ zip Vision daily cục bộ (`parity_v11w/vision/klines_1m`), KHÔNG dùng `fill_bars.parquet` của tác giả; tự join nến DEV vào leg; tự fit QuantReg; tự cài chi phí bậc 1 + C2 đúng chữ; tái dùng hạ tầng MTM `slip_sens.py`/`score_wt.py`/`gvz_mtm` v2 (`use_fix_midnight(True)`) như prereg quy định. Bootstrap C2 dùng RNG 7202612 (khác 20261206 của tác giả).

## Verdict A1: **PASS-WITH-MINOR** — "EDGE CÒN" ĐÚNG
Mọi số quyết định tái lập tới sai số số học (max rel lệch từng seed C/U Calmar/CAGR/maxDD/chi phí 2,2e-12). Không có lệch > 1e-3. Một minor về diễn đạt hiệu chuẩn (m1), không đổi kết luận.

## Bảng A1 vs tác giả

| hạng mục | A1 | tác giả | lệch |
|---|---|---|---|
| slip_bps tính lại từ avg/ref | max |Δ| 9,3e-10 bps so cột csv | — | khớp |
| căn nến fill (|ref/close−1| ≤ 1 bps) | 62/62 = 1,000 (max 0,0005 bps) | 1,000 | khớp |
| M1 q0,5 (a, b) | −14,3764 / 0,150225 | −14,3764 / 0,150225 | ~1e-12 |
| M1 q0,8 (a, b) | −2,70754 / 0,326674 | −2,70754 / 0,326674 | ~1e-11 |
| M2 q0,5 c_part | −0,0665 | −0,0665 | khớp |
| MAE LOO q0,5 M1 / M2 | 48,492 / 48,318 | 48,492 / 48,329 | M2 rel 2,3e-4 (nghiệm QR LOO không duy nhất) |
| tỉ số M2/M1 → chọn | 0,9964 → M1 | 0,9966 → M1 | khớp quyết định |
| Spearman vol_rel / part | 0,3527 / −0,2778 | 0,3527 / −0,2778 | khớp |
| căn nến DEV ≤ 2 bps: start−1′ / start | 0,0163 / 0,9900 (19 049/19 241) | 0,0163 / 0,9900 | khớp ⇒ start |
| leg thiếu nến / part kẹp | 0 / 1–2 mỗi seed | 0 / 1–2 | khớp |
| Sanity S0 vs SLIP_SENS S0 (8 seed) | max rel 0 | 0 | ĐẠT |
| S2 (SLIP_SENS) Calmar từng seed | rel 0 | — | khớp |
| Calmar trung vị S0 / C / U | 2,2242 / 2,0355 / 1,6271 | 2,2242 / 2,0355 / 1,6271 | ≤ 8e-13 |
| CAGR trung vị S0 / C / U | 38,20 / 35,68 / 30,15 | 38,20 / 35,68 / 30,15 | ≤ 7e-13 |
| maxDD trung vị S0 / C / U | −17,17 / −17,53 / −18,53 | như nhau | ≤ 2e-13 |
| Calmar kỳ C (21H2/22/23/24H1) | 5,439 / 0,579 / 19,921 / 4,930 | như nhau | ~1e-12 |
| Calmar kỳ U | 3,992 / 0,395 / 16,095 / 3,113 | như nhau | ~1e-12 |
| chi phí thêm trung vị C / U (USD) | 4 901 / 14 988 | 4 901 / 14 988 | khớp |
| tỉ lệ lãi ngày sập C / U | 0,645 / 0,555 | 0,645 / 0,555 | khớp |
| phân phối slip DEV (C/U × 3 nhóm, med/p90/p99) | trùng tới 3 chữ số | — | khớp |
| U CAGR > 0 | 8/8 (min 28,04 %) | 8/8 | khớp |
| Cửa 1: C ≥ 0,75 × S0 = 1,6682 | 2,0355 ĐẠT | ĐẠT | — |
| C2 bootstrap đúng chữ (RNG khác) med / p90 ngày/năm | 2,67 / 3,67 | 2,67 / 3,67 | 0 (trong ±1) |
| C2 trung vị từng seed | a1 2,67 · s7 2,33 · s13 2,33 · s21 2,33 · s99 2,67 · s123 2,67 · s777 3,00 · s2024 2,67 | như nhau | 0 |
| C2 tất định C / U (ngày, từng seed) | C 2/0/0/0/2/0/2/0 · U 17/18/19/18/19/19/20/17 | như nhau | 0 |

## Quản trị dữ liệu
- `dev_bars.parquet`: 8 131 dòng, 280 sym, nguồn vision_monthly 100 %; số nến open_time ≥ C (2024-06-30 17:00 UTC) = **0**; nến muộn nhất cách C 18 195 phút. Không trùng (sym, open_time). Không in nội dung nến.
- Kiểm cùng nguồn A1 (độc lập với tác giả, rel ≤ 1e-9): k2021 (tháng < 2021-12) O/H/L/C/qv 1 669/1 669; res1109 kl close 6 462/6 462; 0 dòng không ghép được.
- `fetch_bars.py` (đọc code): zip monthly/daily tải vào BỘ NHỚ (`urllib` → bytes → `zipfile`), lọc `isin(need)` với need < C (assert trước và sau), chỉ ghi `dev_bars.parquet` + `fill_bars.parquet` + `fetch_info.json`; không ghi zip ra đĩa. Nhánh fill: 62/62 dùng zip cục bộ (không tải). Log chỉ số tổng hợp.
- File tạm: `~/claude_master/w3/slip_model_1206/` chỉ có dev_bars/fill_bars/fetch_info/3 log (quét chuỗi ngày ≥ 2024-07 ngoài timestamp log: 0 lần); `/tmp/m1205/slipm/` chỉ script/prereg/commit msg, không có file dữ liệu.
- Dữ liệu 2026: `fill_bars.parquet` đúng 62 dòng, cid duy nhất và = tập cid của 62 fill (không nến nào khác).

## Căn nến + dấu trượt
- Fill: slip = (avg/ref − 1)·1e4, BUY ⇒ dương = bất lợi; ref = close nến open_time = barmin (62/62 ≤ 1 bps).
- DEV: entry = close nến open_time = start (+07 → UTC) ở 99,0 % leg ≤ 2 bps; start−1′ chỉ 1,6 % ⇒ chọn start đúng prereg. Chi phí trừ vào equity tại phút mở m0 (cùng phút với nến), giữ vĩnh viễn.

## Minor / bất thường
- m1 (diễn đạt): MD ghi "trong sập dự báo TB 29,9 vs thực 42,5" — 29,9 là dự báo central CHƯA kẹp 0; kịch bản C dùng max(0, ·) có TB 32,6 (cột "C kẹp 0 TB" có trong bảng). Kết luận định tính (central dưới thực ở nhóm trong sập) không đổi. "U phủ 0,71" là riêng nhóm trong sập; toàn bộ 0,79 (A1 đo thêm: độ phủ U LOO = in-sample ở cả 3 nhóm 0,875 / 0,708 / 0,833).
- i1 (thông tin, tác giả đã nêu): central đánh giá thấp trượt trong sập (nơi ~65 % lãi), U Calmar/S0 = 0,730 < 0,75 ⇒ biên an toàn của "EDGE CÒN" nằm giữa C và U; quy tắc khoá dùng C cho cửa 1 nên verdict đúng chữ.
- i2: C2 bootstrap dùng residual in-sample gộp (đồng phương sai) ⇒ có thể đánh giá thấp tần suất C2 (đuôi > 250 bps không gắn riêng BIG_DOWN); tác giả đã nêu, U tất định ~6,2 ngày/năm là cận trên thô.
- i3: lệch nhỏ MAE LOO M2 (2,3e-4 tương đối) do nghiệm QuantReg không duy nhất trên fold LOO; không ảnh hưởng chọn M1 (0,996 ≫ 0,90).
