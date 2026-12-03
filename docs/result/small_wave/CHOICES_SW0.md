# CHOICES_SW0 — SMALL_WAVE SW0 (03/12/2026)

Mọi lựa chọn dưới đây chốt TRƯỚC khi xem kết quả ROI P0.2/P0.3 (trừ ghi chú thời điểm).
Quy ước chung: ts int64 ms; mốc DEV `CUT = 1719792000000` (2024-07-01 00:00 UTC); entry ≤ 2024-06-16 23:59 +07
(`ENTRY_CUT = 1718557140000`). Mọi script assert `ts < CUT` khi đọc.

## [MO-SW0-1] pred.bin 7 seed đã bị xoá — dùng archive dots WG0
`~/claude_master/1004/...` (pred.bin của S7,S13,S21,S99,S123,S777,S2024) không còn trên đĩa (bị dọn sau WG0 02/12);
chỉ a1 còn (`~/wfo_ds_x1_2021/pred.bin`, md5 5dd6bb…). WG0 đã lưu `~/claude_master/w3/wave/tmp/dots_<ARM>.npz`
(pass_any, pass_n, m, qm, full, best_r) sinh từ đúng các pred đó. SW0 dùng các archive này cho 7 seed; dựng lại
`n_cand`, `n_held_top24` từ `SP15/SY15` + lock mask printDone của từng seed, giả định p15 hữu hạn ở mọi phút
(a1 log "khong p15 0"). Kiểm chứng: gate A1 tự dựng lại khớp dots A1 từng phút (pass_n, pass_any, full).
`gate_min.parquet` ghi cột `src` = `recompute` (A1) / `wg0_dots+lock` (7 seed).

## [MO-SW0-2] D15 chỉ có từ 2021-12
res1109 `kline1m-*.parquet` bắt đầu 2021-12 (không có 2021-07..11). Vì vậy D15 bắt đầu 2021-12-01; kỳ "2021H2"
chỉ gồm tháng 12/2021. Warm-up 90 ngày dùng dữ liệu sẵn có (bắt đầu đủ sau 2022-03); warm-up tối thiểu 7 ngày
trước phút nóng đầu tiên (2021-12-08).

## [MO-SW0-3] Loại index/stable cho D15
Base = symbol bỏ hậu tố USDT. Loại STABLE = {USDT,USDC,BUSD,TUSD,DAI,USDP,FDUSD,USTC,USDD,GUSD};
INDEX = {BTCDOM, DEFI}. Các cặp còn lại (kể cả 1000SHIB, LUNA2, ...) được tính.

## [MO-SW0-4] Cách chia ngũ phân vị độ sâu
Depth liên tục, không có ties. Chọn chia theo HẠNG: sắp xếp depth tăng dần (sâu nhất trước, tie theo id),
chia đúng 20 % mỗi bậc; 20 % sâu nhất = Q5, 20 % nông nhất = Q1. Kết quả Q1..Q5 = 215/215/218/218/217 đợt.
Đối chiếu np.quantile literal: 217/216/217/216/217, lệch tối đa 2 đợt/bậc và 2 đợt ở biên; S-a = 89,83 % thay vì
89,86 % — không đổi kết luận. Bậc chỉ dùng mô tả/S-a, không dùng cho ROI.

## [MO-SW0-5] "Chi phí bucket như sim"
Prof_run X14 (`tsx-x14-*`) KHÔNG có `SIM_ENTRY_COST_MODE` ⇒ sim là bucket OFF. Prereg lại yêu cầu
"giá vào = close nến t* × (1 + chi phí bucket như sim)". Chọn bảng bucket THỰC của EXEC_RESULT §6(a):
NC 0.0007 (bar_ret > −1 %), C1 0.0018 (−2 % < ret ≤ −1 %), C2 0.0019 (−4 % < ret ≤ −2 %), C4 0.0032 (≤ −4 %),
với `bar_ret = (close−open)/open` của nến t* (Aerospike). PnL theo đúng ngữ nghĩa bucket của Java:
phí 0.000982 + MỘT slip phía ra 0.000067 (phí vào đã nằm trong giá entry) + funding engine.
P0.3 đối chiếu ledger dùng engine baseline nguyên bản trên legs ledger (phí + 2 slip, không bucket) để kiểm engine.

## [MO-SW0-6] Cửa sổ engine 22 ngày
Time-stop tối đa của X14 = 168 h + 336 h = 504 h = 21 ngày; engine cần thêm 1 nến để đóng. Dùng
`t1 = min(t*+22d, CUT)`. PARITY_B có `n_open_at_window_end=0` trên cửa sổ 45 ngày nên 22 ngày là đủ cho mọi cụm parity.

## [MO-SW0-7] Funding
Đọc `test.funding_data` (Aerospike 127.0.0.1:3222, chỉ `get`), key = `<BASE>USDT`, bin `f_data` = Snappy(JSON
{ts_ms: rate}); lọc `ts < CUT`; mã không có funding ⇒ engine chạy funding=None (0). Không ghi set nào.

## [MO-SW0-8] ROI cụm P0.2/P0.3
Mỗi chân 1 USDT (lev 1), qty = 1/entry. ROI cụm = trung bình ROI các chân có bar vào hợp lệ (mua đều top-5);
đợt không có chân nào vào được bị loại khỏi trung bình và khỏi S-d. Ghi rõ số chân/đợt trong output.

## [MO-SW0-9] Đếm PASS và cửa sổ P0.1
Cửa sổ `[start−15′, end+60′]`. "PASS" báo cả hai: số chân PASS (`n_pass`) và số phút có PASS (`n_pass_min`).
S-a dùng "0 PASS" = không có chân PASS nào trong cửa sổ (tương đương 0 phút PASS).

## [MO-SW0-10] Định nghĩa "dùng được" cho S-d
Đợt 0 PASS a1 có ≥1 chân vào được (bar t* tồn tại) và engine trả `ok`. Số năm DEV = (ENTRY_CUT − 2021-12-01)/365,25
= 2,54 năm.

## [MO-SW0-11] P0.4 "ROI chân X14 thật"
`printDone.csv` chỉ có 1 dòng/cụm; legs đầy đủ nằm trong `clusters_r1a3_a1.parquet` (dựng từ ledger, PARITY_B đã
kiểm khớp engine 100 % phút/giá/status). Dùng `ret = pnl/capital` của cụm ledger. Thứ tự "phút PASS" = thứ hạng
của các phút PASS phân biệt trong cửa sổ đợt; cụm có `t_first` đúng phút đó được gán vào nhóm 1 / 2–5 / 6+.

## Ghi chú dữ liệu
- res1109 ts = ĐẦU nến (UTC ms); kiểm 3 ví dụ với Aerospike key +07: 1638316800000 ↔ `20211201-0700` close BTC
  56874.73; 1638316860000 ↔ `20211201-0701` close 56773.78; 1640995140000 ↔ `20220101-0659` (2022-01-01 06:59 +07) close BTC 46210.56.
- Aerospike namespace `test` (không phải `ticker`), set `kline_1m_opt`, bin `data`.
- Không đọc dữ liệu ≥ 2024-07-01; các file res1109 tháng 2024-07..2025-12 không mở.

## [MO-SW0-12] Mẫu V2
200 cụm a1 lấy từ `clusters_r1a3_a1.parquet` với `t_first_utc <= ENTRY_CUT`, `np.random.default_rng(20261203).choice`
không hoàn lại; cùng cửa sổ 22 ngày. Lý do: V2 là kiểm engine trên DEV, và mẫu phải nằm trong vùng entry của study.
