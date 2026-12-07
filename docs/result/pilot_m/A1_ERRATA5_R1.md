# A1 ĐỘC LẬP — PILOT-M ERRATA5 (công cụ v7) + PILOT-M-R1

Auditor A1 (Opus, độc lập với tác giả), 07/12/2026 ~19:30–20:00 +07, Oracle `~/claude_master/vz_e1_wt` (branch research/vz-e1).
Đối tượng: `cb56c17c` (ERRATA5 + công cụ v7, so với cha `09140d7b`) và `d4b3822b` (PILOT-M-R1).
Không kết nối 242, không đọc secret, không chạy `--official`, không ghi `~/claude_master/v12/pilot_m/` hay `docs/result/pilot_m/D_*`, không sửa công cụ.
Script A1: `tools/pilot_m/a1_e5/` (a1_tests.py, a1_mutants.py, a1_r1.py, a1_cmp.py, strip_e5.py); số máy R1: `docs/result/pilot_m/A1_ERRATA5_R1_counts.json`.

## VERDICT
| đối tượng | verdict | dùng được? |
|---|---|---|
| (1) ERRATA5 + công cụ v7 (sha256 a53e3a85540821655912d5a56c96d140c6bd78131fad4715ef78c6f765aad24e) | **PASS-WITH-MINOR** | **CÓ** — dùng v7 chấm chính thức D=07/12. Minor chỉ là độ phủ test, không phải lỗi hành vi công cụ. |
| (2) PILOT-M-R1 (`PILOT_M_R1.md|json`, `r1_agg.py`) | **PASS** | CÓ — 6 nhóm số đếm lại độc lập khớp. |

## (1) ERRATA5 / v7

### (a) Cơ chế code — tự mở source jar 55fe7e20 (worktree `~/claude_master/w3/c3_net1` HEAD `ac508dcf`, khớp)
| khẳng định ERRATA5 | dòng code thật | kết luận |
|---|---|---|
| bước chốt bậc DCA | `C3LiveEntry.java:231-243`: `in.dca` ⇒ cần giữ cụm, không leg treo (:235), `gridDue.due(firstEntryPrice, in.refPx, legCount)` (:238), `legIdx = legCount` (:242) | ĐÚNG |
| SUBMIT chỉ in khi qua :238 | `:286` trả SUBMITTED sau mọi kiểm; `:294-295` `LOG.info("[C3-LIVE] SUBMIT ...")` chỉ ở case SUBMITTED; `DCA_NOT_DUE` → `LOG.debug` (:297-301) | ĐÚNG |
| ref= = refPx | `:284 refSink.accept(sym, in.refPx)`; `C3LiveHook.java:98` ref = `ticker.priceClose`; `:112-113` `dca = (level == DCA_LEVEL1)` | ĐÚNG |
| firstEntryPrice = giá khớp leg 0 | `LiveBookC3.java:364-369` (CONFIRMED ⇒ avgPx); legCount = số leg không huỷ (:299-303) + :235 cấm leg treo ⇒ = số leg đã khớp ⇒ (b) đúng | ĐÚNG |
| gridDue | `C3LiveRuntime.java:420` → `DcaUtils.shouldDcaGrid` (:32-43) `last/first − 1 <= level[legCount−1]`, mặc định `-0.50,-0.75,-0.90` (`Configs.java:217-218`) = `LEVELS` công cụ | ĐÚNG (jar float, công cụ double + 1e-6: HUSDT cách biên 8,7e-4 ≫) |
| hai nguồn gọi leg DCA | legacy `DetectEntrySignal2TradeNormal.java:473-491`, `:499-513` (symbolPred = `getSymbolPred(..)`), lưới `paperDcaGrid` `:1222-1253` (in `[LIVE-DCA-GRID]` :1231/:1245, symbolPred null :1236/:1247); cả hai → `createOrderBuyRequest0` → `C3LiveHook.onLeg` (:1371-1372, trước sổ giấy) | ĐÚNG (ERRATA ghi :1372 — đúng dòng gọi onLeg) |
| gate DCA bỏ symbolPred | `:1315-1316` truyền `predictSymbolTrade = (levelChange == PREDICT_SYMBOL_TRADE)` = false cho DCA ⇒ `AIRejectFilter.java:96` `sp = null` ⇒ ngưỡng cơ sở (:113-121); lý do PASS `PERFECT: 15M(x%)` (:202-203); dòng AI PASS in symbolPred gốc (:1338) | ĐÚNG ⇒ (e) chấp nhận symbolPred bất kỳ cho nhánh legacy là đúng cơ chế |
| G2 sổ giấy | `:1396-1400` DCA vào ShadowBookC3 chỉ kiểm `isHolding`, không kiểm bậc | ĐÚNG; không ảnh hưởng tiền thật (LiveBookC3) |

### (b) Diff công cụ (đọc toàn bộ 1032 dòng diff)
- `pilot_m_daily.py`: chỉ đổi (i) `PREREG_SHA` → `+E4+E5`; (ii) `Item` thêm danh sách `kcdc` + trạng thái KCD_CAU_TRUC theo thứ tự VP > KCD > KCDC > KCSK > DAT (khớp `PRIO`, khớp ERRATA5); chỉ `chk_D1` gọi `add(KCDC, ..)` (v6 không có lời gọi `add(KCDC)` nào — các mục KCDC khác dùng `force`, không đổi); (iii) `chk_D1`: phân nhánh lưới/legacy bằng dòng `[LIVE-DCA-GRID]` trong `[dts+60s; t_SUBMIT]`, legacy bỏ (c), (e') bất kỳ symbolPred, legacy không khớp ⇒ KCDC, ghi `nhanh_leg_DCA`; nhánh lưới giữ nguyên (c)(e-null) + E8; (iv) `render.short()` hiển thị lý do KCDC. Không ngưỡng/mục nào khác bị đổi. README chỉ đổi tiêu đề + dòng D1.
- (a)(b)(d) giữ nguyên cho cả hai nhánh (kiểm bằng mutant A1M2/A1M3 + test A1 T1/T2).

### (c) Sửa test cũ — HỢP LỆ, không che lỗi v6
- Fixture `jar` 01cfbb43 → `P.JAR`: ERRATA4 (`9af4f068`) đổi hằng `JAR` của công cụ thành 55fe7e20 (git log -L xác nhận). Chạy v6 + test v6: **345/417**, 72 FAIL — 69 dòng lỗi nêu K2, 3 còn lại (`a_sach_bac_XANH`, `a_dong_dau_md`, `d_thieu_pull_bac_XANH_truoc_D3`) là hệ quả bậc VANG do K2.
- Chạy **v6 trên bộ test v7 bỏ 7 ca ERRATA5** (bản sao tạm, không sửa repo): **416/417**, FAIL duy nhất `a_dong_dau_md` (chuỗi prereg mới) ⇒ việc sửa fixture không che hành vi nào của v6.

### (d) Test + mutant (A1 tự chạy)
- v7: **451/451 PASS**; mutant tác giả **42/42 GIẾT** (khớp báo cáo).
- A1 tự viết 8 tình huống / 10 kiểm (`a1_tests.py`): v7 **10/10 PASS**; v6 4/10 (đúng kỳ vọng: v6 xử legacy như lưới).
- 10 mutant A1 nhắm ERRATA5 (`a1_mutants.py`):

| mutant | bộ test tác giả | + a1_tests |
|---|---|---|
| A1M1 legacy nới bậc +0,01 (chấp nhận ref/avg0−1 ∈ (−0,5; −0,49]) | SỐNG | GIẾT (T1a) |
| A1M2 legacy bỏ (a) | GIẾT | GIẾT |
| A1M3 legacy bỏ (b) | SỐNG | GIẾT (T2) |
| A1M4 legacy bỏ (d) | SỐNG | SỐNG — gần tương đương: (d) "leg k−1 đã khớp" hầu như là hệ quả của (b) k = số leg đã khớp |
| A1M5 legacy KCDC → KCD | GIẾT | (không nhắm) |
| A1M6 legacy vẫn đòi symbolPred null | GIẾT | GIẾT |
| A1M7 dòng lưới của symbol KHÁC cũng tính | SỐNG | GIẾT (T3) |
| A1M8 dòng lưới trước dts+60s cũng tính | SỐNG | GIẾT (T4) |
| A1M9 legacy bỏ yêu cầu `PERFECT: 15M(` | SỐNG | GIẾT (T6) |
| A1M10 legacy bỏ cửa sổ AI PASS | SỐNG | GIẾT (T7) |

Bộ tác giả giết 3/10, gộp a1_tests giết 9/10.

### (e) Chạy v7 KHÔNG --official (ra `/tmp/m1205/a1e5/e_out`)
- D=2026-12-04: **D1 = DAT** (HUSDT DCA_LEVEL1 05/12 05:50:06.588, nhánh legacy, ref/avg0−1 = **−0,500872**, legIdx 1, AI PASS 15M 41,94 % symbolPred 0,118); 30 mục còn lại **trùng trạng thái + bậc mục + mau** với bản chính thức (DO); bậc thông tin VÀNG (K2, K6, M-X). Trùng hoàn toàn với `info/D_20261204_errata5_check.json` của tác giả.
- D=2026-12-06: **VÀNG, chỉ K2**; 31/31 mục trùng bản chính thức (trạng thái, bậc mục, mau).

### Minor (không chặn dùng v7)
- **MIN-1 (độ phủ test)**: bộ test v7 không bắt 6 mutant ERRATA5 (biên (a) legacy, (b) legacy, nhận diện dòng lưới theo symbol/cửa sổ, tiền tố PERFECT và cửa sổ AI PASS của nhánh legacy). Hành vi v7 đúng ở cả 6 (a1_tests 10/10). Đề nghị chép các ca T1–T7 vào `pm_tests.py` ở bản công cụ kế tiếp (không đổi sha v7 bây giờ).
- **MIN-2 (test giòn)**: kiểm `E5_D1_legacy_DAT_ghi_15M` ném IndexError (dừng cả bộ) thay vì FAIL khi danh sách rỗng — vẫn tính là "giết" nhưng che các ca phía sau.
- **MIN-3 (heuristic phân nhánh, chiều chặt)**: trong cùng tick, nếu dòng `[LIVE-DCA-GRID]` cùng symbol (site=level, :494) đã in trước lời gọi legacy (:509, nhánh isDcaAlt) mà leg lưới không SUBMIT, leg legacy sẽ bị xếp LƯỚI ⇒ (e) đòi null ⇒ VI_PHAM giả. Hiếm; sai về phía chặt, không nới. Nếu xảy ra ⇒ MASTER đọc `nhanh_leg_DCA` + symbolPred trước khi kết luận.
- Ghi chú: bộ test có 1 ca âm gọi `--official --max-ts` — bị chặn ở kiểm tham số (`pilot_m_daily.py:2282`) trước mọi ghi; A1 xác nhận thư mục chính thức không đổi sau khi chạy.

## (2) PILOT-M-R1 — đếm lại độc lập
Nguồn: `pull242/2026-12-06/logs/full.log@1796606580_154739493.gz` (log cộng dồn, dòng đầu 16/11 09:21, cuối 07/12 08:23 ⇒ phủ cửa sổ), lọc [24/11 07:00; 07/12 07:00) +07 = 534 713 dòng; `~/claude_master/v12/pilot_m/D_2026*.json` (bản `docs/result/pilot_m/D_*.json` 26/11–06/12 byte-identical). Regex viết riêng (`a1_r1.py`), không import công cụ.

| số | tác giả | A1 | khớp |
|---|---|---|---|
| cụm đóng 24/11→06/12 | 47 (43 TRAILING + 4 TIME_STOP) | 47 dòng `DA DONG tren san` (43 TRAILING_STOP + 4 TIME_STOP_168H); 47 dòng `[C3-LIVE-BOOK] dong cum` cùng lý do; Σ I10 mau 13 ngày = 47 | ✔ |
| cụm thứ 30 | OUSDT 05/12 07:30 | OUSDT TRAILING_STOP 05/12 07:30:11.295 (#29 EVAAUSDT 07:17:03, #31 BIGTIMEUSDT 07:55:01) | ✔ |
| trượt RA trailing | n 88, TB +63,2, median +24,0, max 402,6; >100: 22, >250: 4 | n 88, TB +63,16, median +23,99, max +402,57; >100: 22, >250: 4; 43/43 cụm TRAILING có ≥ 1 dòng `stop khop` | ✔ |
| trượt RA 04/12 | n 24, median +93,2, max 402,6 | n 24, median +93,18, TB +138,3, max +402,57 | ✔ |
| trượt RA 05/12 | n 28, median 21,2, max 135,4 | n 28, median 21,23, max 135,44 | ✔ |
| trượt VÀO | 62 fill, TB +36,3, median 0,0, max 526,0; BIG_DOWN n 8 TB +127; PREDICT n 53 TB +22,4; DCA +46,6 | 62 SUBMIT / 62 fill (0 PX_CORRECTED), TB +36,28, median 0,0, max +525,99; BIG_DOWN 8 / +127,04; PREDICT 53 / +22,39; DCA +46,59 | ✔ |
| bậc ngày | 7 XANH / 5 VÀNG / 1 ĐỎ | 7 / 5 / 1 (VÀNG: 30/11, 01/12, 03/12, 05/12, 06/12; ĐỎ: 04/12) | ✔ |

- **Dấu trượt ra**: `FillAccounting.java:232-234` in `truot = 1 − px/stopPrice` cho fill BÁN đóng long theo trailing ⇒ khớp dưới stop = dương = **bất lợi** — đúng định nghĩa R1. A1 tính lại từ px/stop khớp trường `truot=` (lệch ≤ 0,05 bps do làm tròn 5 chữ số); 7/88 fill âm (khớp trên stop, có lợi).
- Bẫy định dạng: 3 dòng `stop khop` và 4 dòng FILL có giá dạng khoa học (`E-`) — regex `[0-9.]+` bỏ sót (lần chạy đầu A1 ra 85/58); `r1_agg.py` dùng `\S+` nên đúng.
- Không kiểm (ngoài phạm vi giao): so SLIP_MODEL (79 % ≤ U), độ trễ, sự kiện vận hành mục 5, khuyến nghị.
