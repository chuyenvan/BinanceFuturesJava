# PREREG_SMALL_WAVE_1203 — ERRATA1 (03/12/2026 ~18:45 +07) — khoá thiết kế P1 TRƯỚC khi có bất kỳ số P1 nào

## 1. Trạng thái P0 (claw SW0 + A1 Opus PASS-WITH-MINOR, `docs/result/small_wave/`)
- Theo chữ prereg (đã hiệu chỉnh "0 PASS" bằng lệnh thật printDone a1): S-a 89,4 % ĐẠT; S-b P0.2 +1,571 % [+1,153; +1,980] /
  P0.3 +3,061 % [+2,175; +3,897] = 0,513 ĐẠT SÁT (P(≥0,5) ≈ 0,54); S-c 3/4 (nhờ 2021H2 = 9 đợt tháng 12/2021, CI chứa 0); S-d ~340/năm.
- KHÔNG BỀN: (i) t* trong prereg là EX-POST (lỗi thiết kế MASTER); vào nhân quả ở phút đầu đợt +1,334 %, tỉ số 0,436 ⇒ S-b trượt;
  (ii) bỏ 10 đợt lãi nhất ⇒ 0,477; (iii) 2022 ÂM ở mọi biến thể (t* −0,34 %) trong khi P0.3 2022 +2,6 %.
- Mô tả ngoài prereg (đã bị nhìn — NHIỄM): vào ở phút đầu tiên max r/q_t ≥ 0,5: 294 đợt, +2,35 %, tỉ số 0,77.
  P0.4 (printDone tsx): phút PASS 1 của đợt +4,67 %, phút 2–5 +0,28 % (CI chứa 0), phút 6+ +4,58 % (80 chân).

## 2. Quyết định MASTER
P0 đạt theo chữ ⇒ được phép P1, nhưng mọi lựa chọn dưới đây được làm SAU khi thấy số DEV ⇒ kết quả P1 trên DEV là IN-SAMPLE,
không đủ để GO. Phép thử quyết định = VALIDATION 2024-07-15 → 2025-12-31 (CHỈ MÁY, người chỉ thấy PASS/FAIL + DSR), rồi HOLDOUT 2026
(owner). P1 chỉ chạy khi owner đồng ý (tốn Opus viết Java + A1 + ~16–24 run Kaggle).

## 3. Biến thể P1 (Java, cờ env, mặc định OFF; OFF phải byte-identical với nền X14 — test bắt buộc)
- **V-A SMALLWAVE_ADMIT:** đợt thị trường D15 định nghĩa NHÂN QUẢ như prereg §2 (phút nóng tính tại t chỉ dùng dữ liệu ≤ t).
  Trong đợt đang mở CHƯA có PASS nào, tại phút ĐẦU TIÊN mà max_c r/q_t ≥ 0,5: mở top-5 S1 (sp thấp = tốt, bỏ coin đang giữ),
  size như chân thường; tối đa 1 lần / đợt; thoát X14 giữ nguyên. φ = 0,5 cố định (đã chọn sau khi nhìn — ghi nhận nhiễm).
- **V-B WAVE_FIRST_ONLY:** trong một đợt D15 (cửa sổ [đầu đợt − 15′, cuối đợt + 60′]), chỉ phút PASS ĐẦU TIÊN được mở chân;
  các phút PASS sau trong cùng đợt bị chặn (không nạp skip-quota khác ngoài cơ chế sẵn có).
- **V-AB:** cả hai.

## 4. Cửa P1 (mỗi biến thể vs nền, 8 seed ghép cặp, DEV 2021-07 → 2024-06, MTM gvz_mtm, Holm 3)
1. ΔCalmar MTM > 0 ở ≥ 7/8 seed và cận dưới CI90 (bootstrap ghép cặp theo seed) > 0.
2. maxDD MTM không sâu hơn nền quá 2,0 pp (trung vị seed).
3. **2022:** trung vị ΔPnL 2022 ≥ 0 (cửa mới, do P0 âm 2022).
4. Không năm nào ΔPnL trung vị < −10 % PnL nền năm đó.
5. Báo chen lệnh: số chân nền bị mất / thêm, vốn dùng TB/đỉnh, số lần sổ đầy (không phải cửa).
Đạt ⇒ chọn đúng 1 biến thể có trung vị ΔCalmar cao nhất trong số đạt ⇒ VALIDATION máy 1 lần (cửa: ΔCalmar > 0 cận dưới CI90 > 0,
DSR > 0,5, maxDD ≤ nền + 2 pp) ⇒ HOLDOUT 2026 (owner). Không đạt ⇒ ĐÓNG SMALL_WAVE.

## 5. Không được
Không quét φ, top-k, cửa sổ đợt; không thêm biến thể; không xem số VALIDATION theo kỳ.
