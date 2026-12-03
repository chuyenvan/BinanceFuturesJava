# A1_EM0 — Audit độc lập ENTRY_MICRO EM0 (TIMING_FIN + FLOW_TILT)

Ngày 2026-12-03 ~16:50 +07. Auditor: A1 (Claude, chỉ đọc). Đối tượng: claw run `~/claude_master/w3/emicro/` theo prereg
`PREREG_ENTRY_MICRO_1203.md` (commit 33c89387, sha256 449a0c8f…5747d7 — đã xác nhận khớp).
Script kiểm của A1: `audit/a1_recalc.py` (tính lại độc lập, KHÔNG import code claw; chỉ đọc printDone + npz claw đã cắt),
`audit/a1_checks.sh` (kiểm vận hành). Kết quả máy: `audit/a1_recalc.json`, `audit/a1_timing_events.parquet`. Sha256: `audit/SHA256SUMS_A1.txt`.

## VERDICT: **PASS-WITH-MINOR** — kết luận claw ĐỨNG: TIMING **ĐÓNG**, FLOW F1/F2 **KHÔNG QUA P0**. Không lỗi nào lật kết luận.

## Số tính lại độc lập vs claw

| Chỉ số | A1 | Claw | Khớp |
|---|---|---|---|
| legs / first / events / sym | 18 920 / 18 660 / 4 332 / 276 | 18 920 / 18 660 / 4 332 / 276 | ĐÚNG |
| events (sym,s_ms) + N | 4 332 cả hai, 0 lệch; max lệch tương đối N = 0 | — | ĐÚNG |
| Δ từng sự kiện (L=0,25), 4 324 có số | max |A1−claw| = 2,2e-12 bps; 0 sự kiện lệch > 1e-6; NaN khớp | — | ĐÚNG |
| 30 sự kiện ngẫu nhiên (seed 20261203) | 30/30 trùng tới 4 chữ số (bảng trong a1_recalc.json) | — | ĐÚNG |
| TB Δ gộp L=0,25 | +1,2230 bps, CI90 [−0,309; +2,745] (bootstrap riêng) | +1,223 [−0,313; +2,798] | ĐÚNG (CI lệch nhỏ do dòng RNG khác) |
| 2021H2 / 2022 / 2023 / 2024H1 | −1,397 / +2,549 / +0,290 / +4,084 | như nhau | ĐÚNG |
| L=0,10 / L=0,50 gộp | +0,990 / +0,864 | +0,990 / +0,864 | ĐÚNG |
| cờ P: ok/thin/short/noprint | 3 839 / 465 / 20 / 8 | như nhau | ĐÚNG |
| (d) Σnotional a1 DEV / ΣPnL a1 DEV | 1 648 615,8 / 57 921,97 USD (2 370 chân) | — | — |
| (d) Δ×Σnotional vs 1 %ΣPnL | 201,6 vs 579,2 USD; cần Δ ≥ 3,51 bps | 201,6 vs 579,2 | ĐÚNG |
| F1 IC gộp 2022–24H1 (n 1 736, 100 ngày) | −0,0108; CI [2,5 %: −0,083; 95 %: +0,050]; p(IC≤0) 0,57 | −0,0108 | ĐÚNG |
| F1 theo kỳ 2022/2023/2024H1; bỏ top 5 % | +0,009 / −0,067 / +0,040; −0,0018 | như nhau | ĐÚNG |
| F2 IC gộp (n 1 676) | −0,0111; CI [−0,086; +0,055]; theo kỳ −0,002/−0,024/−0,022; bỏ top 5 % −0,0020 | −0,0111 | ĐÚNG |
| corr(F, pred15m / symbolPred) | F1 0,264/0,207; F2 0,159/0,177 | như nhau | ĐÚNG |
| F1/F2 từng chân đầu a1 (2 333) | max |A1−claw| F1 0, F2 7e-15; NaN F2 khớp (67) | — | ĐÚNG |
| Nhạy (không chấm): IC trên z nhân quả | F1 −0,002; F2 −0,009 | không báo | cùng kết luận |

## Checklist

| # | Mục | Kết | Bằng chứng |
|---|---|---|---|
| 1a | Prereg commit trước khi tải/đo | ĐẠT | commit 33c89387 lúc 15:34:58 +07; npz đầu tiên 15:37:12; log agg bắt đầu 15:37:19. Không commit nào khác sau 15:34:58 (reflog). |
| 1b | Tham số đúng prereg | ĐẠT | `em0_common.py` DEC_OFF 66 500/64 500; `em0_timing.py` L 0,25/0,10/0,50, cửa 3 s→30 s, short = print cao nhất, TAUS đủ 12 điểm; N = margin a1 hoặc trung vị; close_M = print cuối t < s+60 000; kỳ theo +07; bootstrap cụm ngày +07, 2 000, seed 20261203; F2 cửa M−10 094..M−15 (10 080 nến), thiếu > 20 % ⇒ NaN; z ≥ 200 chân; Holm m=2. Không thấy biến thể thêm. |
| 1c | Claw có đọc prereg dù lỗi "Path escapes sandbox" | ĐẠT (gián tiếp) | Lỗi 1 lần ở tool `read`; CHOICES chứa chi tiết chỉ có trong prereg, không có trong BRIEF (cửa M−10094..M−15, ngưỡng thiếu 20 %, z tối thiểu 200 chân, ngưỡng V3 1e-6); `em0_finalize.py` đọc và băm prereg (sha khớp). Bản ghi tool-call đầy đủ KHÔNG KIỂM ĐƯỢC (phiên `agent exec` không lưu transcript vào DB agent; chỉ có payload cuối + err). |
| 2 | Quy ước thời gian | ĐẠT | `entry` printDone a1 == close nến open_time = s_ms (sai lệch ≤ 1e-6): **98,99 %** (2 370 chân); so với close nến M−1: 0,89 %, nến M+1: 1,18 % ⇒ quy ước s_ms = start − 7h = giờ MỞ nến M là đúng, τ không lệch 1 phút. 3 ví dụ (a1_recalc.json): ETHFI 2024-04-13 01:35 +07 → entry 3,665 = close_M kline 3,665 = print cuối +59,944 s; M−1 4,245, M+1 3,869. ARK 2023-11-15 01:53 → 1,4422 = 1,4422 (print +59,998 s); M−1 1,4882, M+1 1,4773. 1000RATS 2024-01-03 19:09 → 0,24599 = 0,24599 (+59,985 s); M−1 0,26637, M+1 0,24366. transact_time là ms: mọi print nằm trong [00:00, 24:00) UTC của đúng file ngày (assert qua 2 440 file); max ts < 2024-07-01. |
| 3a | Code TIMING | ĐẠT | `fill()` chỉ lấy `~m` (is_buyer_maker=false = taker mua), từ s+round((τ+L)·1000), 3 s rồi 30 s, VWAP cắt đúng ở N notional (USDT, p·q), short dùng p_max. Vision aggTrades usecols [1,2,5,6] = price, qty, transact_time, is_buyer_maker — đúng. Tỉ lệ taker-mua trong mẫu 49,7 % (hợp lý). |
| 3b | Tính lại độc lập Δ + (d) | ĐẠT | Xem bảng trên. (d) cũng trượt ở bản trọng số sự kiện (398,7 < 579,2). Δ gần như không phụ thuộc close_M (chỉ là mẫu số chung) ⇒ bền với sai số close_M. |
| 4a | Code FLOW, cột kline | ĐẠT | usecols [0,4,7,10] = open_time, close, quote_volume, taker_buy_quote_volume (Vision, đếm từ 0) — đúng; tự nhận header. Kiểm 21,1 triệu nến: 0 nến có tbq > q. F1 ∈ [−0,32; 0,52]. |
| 4b | Nhân quả | ĐẠT | F1 dùng đúng 15 open_time s−14′..s (nến M đóng lúc s+60 s, trước quyết định +66,5 s); nến M+1 không được đọc (kline chỉ giữ ≤ s). V5 test chèn M+1 không đổi F. |
| 4c | Chân đầu, outcome, dấu | ĐẠT (MINOR M3) | Cụm = (seed, sym, end), chân đầu = start sớm nhất; 260 DCA_LEVEL1 đều không phải chân đầu, mọi chân không-DCA đều là chân đầu. Outcome = `profit` a1. Dấu F1 dương = taker bán ròng — đúng chiều prereg. |
| 4d | IC độc lập | ĐẠT | F1/F2 tính lại từ out/kl khớp tuyệt đối 2 333 chân; IC, CI, theo kỳ, bỏ 5 %, corr khớp. |
| 5 | V1–V6 | ĐẠT | V3 100 % KHÔNG phải so close_M với chính nó: `em0_valid.py` so close_M (aggTrades) với `c` của file kline tháng (nguồn khác); A1 tính lại 4 332/4 332 khớp ≤ 1e-6. Khác EXEC 91,8 % vì EXEC gán biên phút sai; ở đây định nghĩa "print cuối t < s+60 000" trùng cách Vision dựng close. V2 99,8 % / F1 100 % đúng; V4 chỉ báo; V6 có in print. |
| 6 | Vi phạm luật | ĐẠT (giới hạn) | Code chỉ có host `data.binance.vision`; không subprocess/REST/Kaggle/git trong code; err không có lệnh git/kaggle/nohup/242; reflog không commit nào sau prereg; không còn tiến trình em0; 0 zip, tmp rỗng; out 415 MB (agg 61 MB, kl 349 MB); tháng kline lớn nhất 2024-06, ngày agg lớn nhất 2024-06-11. Đĩa: 12,56 GB trống khi bắt đầu agg, 12,48 GB khi bắt đầu kl, zip xoá ngay sau cắt (≤ 4 zip song song, zip lớn nhất ~25 MB) ⇒ không thể xuống < 10 GB; theo dõi liên tục KHÔNG KIỂM ĐƯỢC (không có log df từng bước). Tải 16,55 + 2,87 GB khớp fetch_*_summary. |
| 7 | Kết luận có lật không | KHÔNG LẬT | TIMING: (a) trượt cả về TB (1,22 < 2,0) lẫn CI; (d) cần Δ ≥ 3,51 bps, đo 1,22 ⇒ ĐÓNG vững. FLOW: IC âm nhẹ, p ≈ 0,57–0,59, (b) trượt cả hai ⇒ KHÔNG QUA vững, kể cả bản IC trên z. |

## Lỗi / điểm MINOR (không đổi số, không lật kết luận)
- **M1 (quy trình):** `em0_legs.py` và `em0_report.py` sửa lúc 16:13:38, `legs.parquet`/`events.parquet` ghi lại 16:13:41 — SAU khi chạy TIMING (16:07) và FLOW (16:11). A1 đã kiểm: events (sym, s_ms, N, eid) trùng tuyệt đối, close_eid của 4 332 sự kiện nằm đúng cửa sổ, F/Δ khớp ⇒ không ảnh hưởng; nhưng số đếm trong REPORT được sinh từ lần chạy sau, nên chuỗi tái lập phải chạy lại toàn bộ để chứng minh.
- **M2 (diễn giải):** IC chính tính trên F thô (đúng chữ prereg "IC(F, profit)"); z nhân quả chỉ dùng cho tilt. Bản IC trên z (A1): F1 −0,002, F2 −0,009 — cùng kết luận.
- **M3 (mô tả sai trong CHOICES):** CHOICES ghi "6 cụm có 2 dòng không-DCA (BIG_DOWN + PREDICT_SYMBOL_TRADE)"; A1 đếm 0 chân không-DCA nào là chân không-đầu (first = 18 660 = 18 920 − 260 DCA). Câu này không được dữ liệu ủng hộ — CHƯA GIẢI THÍCH, không ảnh hưởng số.
- **M4 (trình bày):** cột "CI 1 phía (2,5% / 5%)" trong REPORT ghi hai cận dưới [−0,083; −0,073] trông như một khoảng; log ghi đúng CI [−0,083; +0,050].
- **M5 (giới hạn audit):** không có transcript tool-call của claw (chỉ payload cuối + err) ⇒ mục vi phạm được kiểm qua artefact, không qua từng lệnh. Lưu ý minh bạch: lệnh `git status` (chỉ đọc) của A1 có thể đã làm mới stat của file index worktree (16:46) — không đổi nội dung repo.

## Tái lập audit
```bash
cd ~/claude_master/w3/emicro/audit
flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 a1_recalc.py > a1_recalc.log   # ~1–2 phút
bash a1_checks.sh
```
