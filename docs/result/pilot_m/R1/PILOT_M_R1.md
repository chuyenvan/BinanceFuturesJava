# PILOT-M-R1 — tổng kết pilot 5.000 (24/11 07:00 → 07/12 07:00 +07)

- Căn cứ: `PREREG_PILOT_M` 2a21fe35 + ERRATA1 c0f35f3c, ERRATA2 efc4f9c1, ERRATA3 230efcef, ERRATA4 9af4f068, ERRATA5 (commit trước R1 cùng đợt, chỉ áp từ D=07/12). Mốc R1 (prereg mục 7): "cụm đóng thứ 30 (tính từ 24/11 07:00) hoặc 08/12 07:00, cái nào trước" ⇒ **mốc đạt 05/12 07:30:11** (cụm #30 = OUSDT, TRAILING_STOP). Báo cáo làm 07/12 (trễ ~2,5 ngày vì điều tra latch C2), phủ **toàn bộ 13 ngày đã chấm chính thức D=24/11…06/12** (47 cụm đóng); số "tới cụm #30" ghi riêng khi khác.
- Theo prereg: R1 là **đầu vào** cho quyết định 10.000; quyết định đó cần prereg riêng. PILOT-M không quyết thay owner. **Không dùng PnL để chấm** (chỉ mô tả tỉ lệ dd ở một dòng).
- Nguồn: 13 báo cáo ngày `docs/result/pilot_m/D_2026*.md|json` (24/11, 25/11 ở `~/claude_master/v12/pilot_m/`), log cộng dồn `pull242/2026-12-06/logs/full.log@1796606580_154739493.gz` (lọc cửa sổ, 534 713 dòng), `deploy/golive_monitor_cron.log[.1]`; script chỉ-đọc `docs/result/pilot_m/R1/r1_agg.py` (logging, không ghi trường tiền). Số máy: `PILOT_M_R1.json`.
- Kiểm chéo với công cụ ngày (khớp): tổng CLOS 47 = Σ I10 13 ngày; trượt vào lũy kế n 62, median 0,0, max 526,0 bps = M-X D=04/12; trượt ra trailing D=04/12 n 24 / median 93,2 / max 402,6 và D=05/12 n 28 / median 21,2 / max 135,4 = M-X ngày (p90 lệch ≤ 4 bps do cách nội suy phân vị).

## 1. Kết luận cho owner (đọc phần này là đủ)
1. **Logic jar chạy đúng thiết kế trên mọi mục chấm được từ log**: 13/13 ngày M-I (I3, I4, I8–I12) đạt hoặc không có sự kiện; 4 time-stop 168 h đúng hạn (M-T DAT 28/11); sizing cứng (M-S) đạt 62/62 leg; vào lệnh M-E0 đạt 62/62; RECON đối chiếu khớp mọi giờ; 47 cụm đóng đều bằng lý do hợp lệ (43 TRAILING_STOP, 4 TIME_STOP_168H; 0 STOP_LOST/LIQUIDATION/ADL/lệch vị thế). Ngày ĐỎ duy nhất (04/12, D1 HUSDT) là **báo sai của công cụ** — chấm lại thông tin bằng ERRATA5 ⇒ D1 DAT.
2. **Chi phí khớp lệnh thật cao hơn giả định sim rõ rệt, cả vào lẫn RA**: trượt vào TB +36 bps/leg (sập: BIG_DOWN TB +127 bps), trượt **ra** trailing TB +63 bps/lần khớp (median +24; ngày sập 04/12 median +93, max +403) — sim chỉ tính 0,67 bps mỗi chiều. Thước SLIP_MODEL mới chỉ đo phía VÀO; **phía RA chưa có trong bất kỳ phép đo DEV nào**.
3. **Phần cốt lõi "live so với backtest" (M-E, M-G, I1/I2/I5–I7, D2–D4, L-S/L-S2) vẫn KCD_CAU_TRUC** — chưa có công cụ Vision/rig qua A1. Tức là pilot đã chứng minh *bot làm đúng luật*, nhưng **chưa chứng minh *kết quả live bám backtest***.
4. Khuyến nghị: **giữ vốn 5.000**, chưa tăng lên 10.000 cho tới khi đủ các điều kiện ở mục 7 (đo + đưa trượt ra vào thước, có thêm fill ngoài mẫu, giảm độ trễ đặt lệnh, fit lại thước hằng tuần, xong công cụ Vision/rig).

## 2. Bảng từng ngày (bậc chính thức, không ghi đè)

| D | bậc | mục VI_PHAM | SUBMIT (M-E0) | cụm đóng | lũy kế | công cụ | ghi chú |
|---|---|---|---|---|---|---|---|
| 24/11 | XANH | – | 0 | 1 | 1 | 8bc4da41 | ZIL trailing; X14 OFF |
| 25/11 | XANH | – | 0 | 2 | 3 | 8bc4da41 | X14 ON |
| 26/11 | XANH | – | 0 | 0 | 3 | 364ee37d | restart pilot_on 12:21 (K1 trong khung owner) |
| 27/11 | XANH | – | 0 | 1 | 4 | 364ee37d | 1 lần -4130 có stop thay thế |
| 28/11 | XANH | – | 0 | 4 | 8 | 364ee37d | 4 TIME_STOP_168H 11:08 đúng hạn (M-T DAT) |
| 29/11 | XANH | – | 0 | 0 | 8 | 364ee37d | |
| 30/11 | VÀNG | K1, K2 | 0 | 0 | 8 | 364ee37d | đổi jar HOTFIX-NET1 có chủ đích 21:44 |
| 01/12 | VÀNG | K2 | 0 | 0 | 8 | 364ee37d | hằng JAR cũ trong công cụ (ERRATA4; chấm lại v6 XANH) |
| 02/12 | XANH | – | 0 | 0 | 8 | ca3bcd73 | 3 GET retry OK (GOAWAY) = NET1 hoạt động |
| 03/12 | VÀNG | M-X | 30 | 6 | 14 | ca3bcd73 | 30 lệnh pilot đầu tiên; AGT trượt vào 193 bps > c2Warn |
| 04/12 | **ĐỎ** | D1, K2, K6, M-X | 32 | 13 | 27 | ca3bcd73 | đợt 32 lệnh 05:26–06:08 05/12 (sập); latch C2 06:08; D1 = báo sai (ERRATA5 ⇒ DAT, bậc thông tin VÀNG) |
| 05/12 | VÀNG | K2, K6 | 0 | 13 | 40 | ca3bcd73 | latch giữ cả ngày; 14 ERROR S1 do oi_feat STALE 09:22–09:35; **cụm #30 07:30:11**; crontab bị ghi đè 20:53–21:52 |
| 06/12 | VÀNG | K2 | 0 | 7 | 47 | ca3bcd73 | owner reset latch 22:21:52; sau đó 0 lệnh tới 07:00 |

Tổng: 7 XANH · 5 VÀNG · 1 ĐỎ (báo sai). Không có ngày KHONG_CHAM_DUOC. Các VÀNG đều có nguyên nhân đã giải thích: đổi jar có chủ đích (30/11, 01/12), trượt vào > c2Warn (03/12, 04/12), latch C2 kéo dài (04–06/12), oi_feat stale (05/12).

## 3. Cụm đóng (47; tới cụm #30: 26 TRAILING_STOP + 4 TIME_STOP_168H)

| lý do | số cụm | ghi chú |
|---|---|---|
| TRAILING_STOP | 43 | đều qua ARM → STOP → ALGO TRIGGERED (I4d, I8, I10 DAT) |
| TIME_STOP_168H | 4 | BREV/ICNT/IRYS/SOPH 28/11 11:08:21–22, đúng cửa sổ (due − 2 s; due + 120 s]; X14 OFF |
| khác (STOP_LOST_61S / LIQUIDATION / ADL / EXTERNAL / DELIST / ...) | 0 | |

- 8 cụm mở từ micro (vốn 1.000, trước pilot) đều đã đóng hết trước 28/11 11:09. 39 cụm mở trong pilot (34 PREDICT, 5 BIG_DOWN) đã đóng; **22 cụm còn mở** lúc 07/12 07:00 (gồm HUSDT có 1 leg DCA).
- Giờ giữ cụm pilot đã đóng: median 8,3 h, max 78,6 h (n 39). Mọi cụm đã đóng chỉ có 1 leg (DCA duy nhất HUSDT vẫn mở).

## 4. Trượt giá (bps; dương = bất lợi)

**Vào** (s_in = avg/ref − 1, ref = close nến quyết định; 62 fill, 2 ngày có lệnh):

| nhóm | n | median | TB | p90 | max | > 170 | > 250 |
|---|---|---|---|---|---|---|---|
| tất cả | 62 | 0,0 | +36,3 | +153,9 | +526,0 | 6 | 3 |
| PREDICT | 53 | 0,0 | +22,4 | +98,2 | +370,5 | | |
| BIG_DOWN | 8 | +42,9 | +127,0 | +417,3 | +526,0 | | |
| DCA | 1 | +46,6 | | | | | |
| D=03/12 | 30 | −8,5 | +7,1 | +88,6 | +193,3 | 1 | 0 |
| D=04/12 (đợt sập 05/12 sáng) | 32 | +24,0 | +63,6 | +226,1 | +526,0 | 5 | 3 |

**So thước SLIP_MODEL_1206 (571b87c6)**: C = max(0, −14,38 + 0,1502·vol_rel), U(q0,8) = max(0, −2,71 + 0,3267·vol_rel). Thước được **fit trên đúng 62 fill này** ⇒ so sánh là **trong mẫu**: TB thực 36,3 vs C (kẹp 0) 30,4 vs U 89,6; 79 % fill ≤ U (kỳ vọng 80 %), riêng nhóm trong sóng sập 71 % ⇒ C **đánh giá thấp** trượt trong sập (TB thực 42,5 vs C 32,6). Từ 05/12 06:08 **không có fill mới** (latch, rồi 0 tín hiệu) ⇒ **chưa có kiểm ngoài mẫu**.

**Ra**:

| loại | n | median | TB | p90 | max | ghi chú |
|---|---|---|---|---|---|---|
| trailing (truot= của dòng "stop khop", 1 − px/stop) | 88 lần khớp / 43 cụm | +24,0 | +63,2 | +173,4 | +402,6 | 22 lần > 100, 4 lần > 250 |
| trailing ngày 04/12 (sập) | 24 | +93,2 | +138,3 | +321,4 | +402,6 | |
| trailing ngày 05/12 | 28 | +21,2 | +36,3 | +129,0 | +135,4 | |
| TIME_STOP MARKET (1 − exitAvg/px dòng TIME-STOP) | 4 | +0,5 | +1,4 | | +6,4 | |

- Sim nền (`tsx-x14-*`): `SIM_SLIPPAGE_RATE` 0,67 bps mỗi chiều (INVEST_1206 mục b). Lệch ra trailing ~+60 bps TB/lần khớp, tập trung ngày sập; không có trong SLIP_MODEL (giới hạn đã nêu "bỏ trượt thoát"). Chưa có trọng số theo notional (mô tả thô).
- **Độ trễ**: SUBMIT sau đóng nến median 8,07 s (p10 6,7 · p90 12,1 · max 13,8); FILL sau SUBMIT median 0,39 s (p90 1,28). Thành phần chính của trượt vào khi sập là drift trong ~8 s này (INVEST_1206).

## 5. Sự kiện vận hành
| sự kiện | thời gian | ảnh hưởng | trạng thái |
|---|---|---|---|
| Đổi jar HOTFIX-NET1 (55fe7e20) có chủ đích | 30/11 21:44 | K1/K2 VÀNG 30/11, K2 VÀNG 01/12 (hằng số công cụ) | ERRATA4 + công cụ v6; ổn định từ đó |
| GOAWAY / `GET retry OK` (NET1 thử lại 1 lần) | 02/12: 3 · 05/12: 2 · 06/12: 7 | 0 ERROR do IOException kể từ đổi jar | NET1 hoạt động đúng |
| Latch KILLSW C2 NO_NEW_ENTRY | 05/12 06:08:07 (3/3 adverse > 2,5 %: LAB 526, VELVET 371, BEAT 371 bps) → C2 tự CLEAR 06/12 05:48 (2/3) → **owner RESET 06/12 22:21:52** | chặn mở mới + DCA ~40 h (KS_BLOCKED 2 374 lần); vẫn quản lý vị thế, 17 cụm đóng (trailing) trong thời gian latch | cơ chế an toàn đúng thiết kế |
| oi_feat STALE (`[OI-GUARD-2]` 121→134′) | 05/12 09:22–09:35 (16 WARN, 14 ERROR `[S1] skip tick`) | fail-closed lệnh mới (latch đang chặn sẵn); tự hồi 09:36 | nguyên nhân gốc CHƯA rõ (cần log ingestor 242); lỡ 1 lượt giờ là vượt 120′ |
| Sự cố crontab Oracle (agent ghi đè crontab) | 05/12 20:54:10 → 21:52:12 (khoảng trống TOM TAT 58′) | giám sát monitor/deadman/pull gián đoạn; bot không bị ảnh hưởng | owner khôi phục; luật cứng mới (mọi lệnh phức tạp qua file .sh) |
| KILLSW "A40 equity null ⇒ giữ trạng thái cũ" | 7 lần 24/11–29/11 (trước đổi jar) | A40 mù 1 nhịp | 0 lần từ 30/11 |
| MINUTE-INCOMPLETE | 30/11 17:34 (1 lần) | chặn lệnh mới 1 phút | đúng thiết kế |

Ghi chú công cụ: K2 D=05/12 ghi 693 vi phạm nhưng json chỉ giữ 200 sự kiện đầu (MAX_LIST) ⇒ khoảng trống 58′ không hiện trong danh sách (bậc ngày không đổi vì latch đã VI_PHAM).

## 6. Mục KCD_CAU_TRUC còn treo (không bao giờ tính đạt)
| mục | thiếu gì | hệ quả |
|---|---|---|
| M-E (L-E/L-N/V10a), I7, D4, L-S2, **M-G** | wrapper rig `tools/pilot_m/rlive_day.sh` (nhánh từ add24_wt 8d397ce2) + A1 | **chưa so được live ↔ backtest** (lõi của pilot); thống kê M-G đăng ký trước (tỉ lệ cùng lý do thoát, Δ phút/Δ giá thoát, nhóm A/B/C/D) **chưa có** |
| I1, I2, I5, I6, D2, D3, L-S | công cụ `tools/pilot_m/pilot_m_vision.sh` + A1 (quyền dữ liệu Vision ĐÃ có — ADD7 c1a752c1) | chưa kiểm stop so HIGH/markLOW, arm trễ, DCA bị lỡ |
| M-S S5/S6 | quy trình chép `run/c3live_exchangeInfo.json` hằng ngày (ERRATA) | chưa kiểm làm tròn qty theo stepSize |
| K7 | Q4 — oracle_seen chỉ ghi trên 242 | gián tiếp qua K2 deadman=OK |
| (mô tả, ERRATA5 G3) so từng leg với SLIP_MODEL | cần vol_rel từ nến Vision | chỉ so được theo nhóm (mục 4) |

## 7. Phát hiện + mức nghiêm trọng
| # | phát hiện | mức | ghi chú |
|---|---|---|---|
| F1 | Trượt **ra** trailing TB +63 bps/lần khớp, ngày sập median +93 — không có trong sim lẫn SLIP_MODEL | **CAO** (kinh tế) | chưa biết edge DEV còn bao nhiêu khi cộng cả vào + ra |
| F2 | Trượt **vào** khi sập: BIG_DOWN TB +127, 3 leg > 250 ⇒ latch C2; drift ~8 s | **CAO** | SLIP_MODEL C đã định giá (Calmar 2,224 → 2,036), U → 1,627; C có thể thấp trong sập |
| F3 | Lõi so sánh live ↔ backtest (M-E/M-G/Vision) chưa làm sau 13 ngày | **CAO** (thiếu bằng chứng cho 10.000) | |
| F4 | Đợt dồn 32 leg/42′, U 0,25 → 0,47 cùng một cú sập (đúng thiết kế, ~p94 DEV) | TRUNG BÌNH | rủi ro tập trung; hướng "giới hạn chân/đợt" cần prereg |
| F5 | C2 khả năng cao bắn lại ở cú sập kế (DEV proxy 2,7–3,7 ngày/năm, U tất định 6,2) | TRUNG BÌNH | mỗi lần latch = owner phải reset tay |
| F6 | oi_feat lỡ 1 lượt giờ ⇒ vượt 120′ (biên mỏng); nguyên nhân gốc chưa rõ | TRUNG BÌNH-THẤP | fail-closed, mất cơ hội không mất tiền |
| F7 | Giám sát Oracle gián đoạn 58′ do lỗi thao tác agent | TRUNG BÌNH (quy trình) | đã có luật cứng |
| F8 | D1 báo sai leg DCA nhánh legacy | THẤP (công cụ) | sửa ERRATA5 + công cụ v7 |
| F9 | Sổ giấy ShadowBookC3 nhận DCA không kiểm bậc (`DetectEntrySignal2TradeNormal.java:1396-1400`) | THẤP (chỉ parity sổ giấy) | ERRATA5 G2: ngoài phạm vi chấm tiền thật |
| F10 | Công cụ cắt danh sách vi phạm ở 200 ⇒ có thể giấu lý do khác (K2 05/12) | THẤP | đề nghị in thêm đếm theo lý do |

Mô tả (không dùng chấm): dd thấp nhất trong cửa sổ −5,52 % (05/12), cuối 06/12 −1,84 %; cách ngưỡng A40 (−40 %) ≥ 34 điểm %.

## 8. Khuyến nghị cho owner (owner quyết; mọi thay đổi chiến lược cần prereg + DEV)
- **Giữ vốn 5.000**; **không tăng lên 10.000** ở thời điểm này. Lý do: chưa có bằng chứng live ↔ backtest (F3) và chi phí thực thi thật chưa được định giá đủ (F1, F2). Không có bằng chứng jar sai với tiền thật ⇒ không cần dừng pilot.
- **Điều kiện trước khi tăng vốn** (đề xuất đưa vào prereg quyết định 10.000):
  1. **Đo + mô hình hoá trượt RA** (trailing + time-stop) như SLIP_MODEL đã làm cho phía vào, rồi chạy lại DEV 8 seed với chi phí vào + ra; cửa khoá trước (vd Calmar C ≥ 0,75 × S0) phải còn đạt.
  2. **Thêm fill ngoài mẫu**: tối thiểu một số lượng đăng ký trước (vd ≥ 60 fill mới, có ≥ 1 đợt sập) để kiểm thước SLIP_MODEL ngoài mẫu (tỉ lệ ≤ U ~0,8; nhóm trong sập riêng).
  3. **Giảm độ trễ đặt lệnh** (8 s sau đóng nến → mục tiêu vài giây; gửi song song trong mẻ) — sửa jar ⇒ A1 + owner deploy; đo lại drift sau sửa (hệ số thước sẽ đổi).
  4. **Fit lại thước trượt hằng tuần** (vào + ra) trên toàn bộ fill tích lũy, theo prereg cố định công thức/cửa trước khi fit; báo kèm PILOT-M.
  5. **Hoàn tất công cụ Vision (`pilot_m_vision.sh`) và rig (`rlive_day.sh`)** qua A1, chấm lại MỌI ngày từ 24/11 (Q1/Q2) để có M-G và M-E.
  6. Quy định trước cách xử lý **latch C2** khi sập (reset theo tiêu chí nào, sau bao lâu) để không phụ thuộc phán đoán tại chỗ.
- Việc phụ: lấy log BinanceDataIngestor 242 khung 05/12 07:20–09:40 để tìm nguyên nhân oi_feat; cảnh báo tuổi OI > 90′; sửa bug sổ giấy ShadowBookC3 trong jar kế tiếp (A1); công cụ in đếm vi phạm theo lý do.

## 9. ERRATA5 (cùng đợt) — tóm tắt
- G1 D1: leg DCA không có dòng `[LIVE-DCA-GRID]` = nhánh LEGACY; bỏ (c), (e) chấp nhận symbolPred bất kỳ; (a)(b)(d) giữ. Bằng chứng chốt bậc = dòng SUBMIT DCA_LEVEL1 (`C3LiveEntry.java:295`, chỉ in sau `:238` gridDue đúng) + (a) tính lại đúng đầu vào gridDue. Leg legacy không khớp (không có ref) ⇒ KCD_CAU_TRUC. G2: bug ShadowBookC3 ngoài phạm vi. G3: SLIP_MODEL chỉ là tham chiếu mô tả.
- Công cụ v7 sha256 a53e3a85…; test 451/451; chấm lại thông tin D=04/12: D1 DAT (HUSDT nhánh legacy, ref/avg0 − 1 = −0,500872), bậc thông tin VÀNG; bản chính thức giữ ĐỎ.
- Test công cụ v7: 451/451 PASS (v6 trên fixture cũ chỉ 345/417 vì fixture in jar=01cfbb43 sau ERRATA4 — đã sửa fixture lấy `P.JAR`); mutant 42/42 bị giết (39 cũ + 3 ERRATA5).
