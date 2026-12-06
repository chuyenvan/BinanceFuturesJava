# PREREG SLIP_SENS_1206 — độ nhạy edge DEV với trượt giá vào kiểu live — 06/12/2026 — viết và commit TRƯỚC khi tính bất cứ số nào
Phép ĐO, không tối ưu. Không chạy sim mới, không Kaggle, không tune, không biến thể chiến lược.

## Câu hỏi
Pilot live đo trượt vào lớn hơn sim nhiều (INVEST_1206 @ 613f0885, `docs/result/pilot_m/invest_1206/INVEST_1206.md|json`):
62 fill TB +36 bps (median ≈ 0); đợt sập +64 bps; leg BIG_DOWN +127 bps; ngoài sập ~12 bps; sim giả định
`SIM_SLIPPAGE_RATE` ≈ 0,67 bps. Hệ kiếm tiền chủ yếu ở ngày sập ⇒ (1) với trượt kiểu live, edge DEV còn bao nhiêu;
(2) kill-switch C2 (≥ 3 leg trượt > 2,5 % trong 24 h ⇒ latch) bật bao nhiêu lần/năm.

## Dữ liệu (khoá)
- 8 seed {a1, s7, s13, s21, s99, s123, s777, s2024}, nền K24 + skipFull + X14 OFF SẴN CÓ = run `tsx-x14-<seed>` (printDone
  `~/kaggle_sim/out/tsx-x14-<seed>/storage/printDone.csv`) — đúng các run nền dùng làm OFF/base trong WAVE_TAPER
  (`research/wave_taper/score_wt.py --base tsx-x14`, w3 `~/claude_master/w3/wave_taper/`).
- CHỈ chân có start < 2024-07-01 00:00 +07; chân mở qua mốc C: te = C, pnl = 0 (hàm `score_wt.legs_dev`). Giá ≥ C bị lọc
  trước MTM (`score_wt.month_close_cut`). VALIDATION machine-only: không in dòng nào có ngày ≥ 2024-07-01.

## Kịch bản trượt (chỉ chi phí VÀO, mỗi leg kể cả DCA; CỘNG THÊM vào chi phí sim sẵn có)
- S0 = như sim (không cộng gì).
- S1 = +36 bps mọi leg.
- S2 = leg level BIG_DOWN +127 bps; leg khác mở trong đợt sập +64 bps; leg khác +12 bps.
- S3 = 2 × S2 (254 / 128 / 24 bps).
- Phân nhóm leg (loại trừ, theo thứ tự): (i) BIG_DOWN = cột `level` printDone == `BIG_DOWN`; (ii) "trong sập" = phút mở
  (start, +07) thuộc một đợt D15 NHÂN QUẢ ACTIVE; (iii) còn lại "ngoài sập".
- "Đợt sập" = đợt D15 nhân quả theo PREREG_SMALL_WAVE_1203_ERRATA2 §1 (d751142a) — đúng định nghĩa WAVE_TAPER dùng.
  Không tính lại bằng Python: TÁI DÙNG output của chính code `SwavePolicy` (jar WAVE_TAPER, ~/src_wt_swave) — dòng
  `SWAVE_WAVE_START id t` / `SWAVE_WAVE_END end lastHot` trong `logs/sim.out` của run `wtp-a-<seed>` (đợt là đại lượng cấp
  thị trường, không phụ thuộc vị thế), đọc qua parser cùng regex với `research/sw_sleeve_d0/d0.py::wave_info` (lọc ngày
  < 20240701 trước khi giữ). Phút t ACTIVE ⇔ t_start ≤ t < end. KIỂM (trước khi tính kịch bản): cờ `active=` của mọi dòng
  `WTAPER_LEG0` DEV trong cùng sim.out phải khớp ≥ 99 % với luật khoảng; nếu lệch chỉ do biên (t == end hoặc t == t_start)
  thì dùng biên khớp cờ và ghi rõ; lệch khác ⇒ DỪNG, báo MASTER. Kiểm thêm: tập đợt DEV giống nhau giữa 8 seed (báo số khác).

## Cách tính (bậc 1)
- Chi phí leg i = slip_i × notional_vào_i (quantity × entry printDone), trừ vào equity (tiền mặt) TẠI phút mở của leg và
  giữ vĩnh viễn; giữ nguyên đường đi lệnh (không mô phỏng lại stop/thoát/size/U).
- Equity theo phút: `research/gvz/gvz_mtm.py` với `use_fix_midnight(True)` (v2), qua bộ vá nguồn giá + DevState của
  `research/wave_taper/score_wt.py` (k2021/res1109 kl + fill kl v3, missing = 0 bắt buộc). Equity_S(m) = Equity_S0(m) −
  Σ_{leg: m0 ≤ m} chi phí_i (tuyến tính, đúng với bậc 1).
- Chốt ngày như score_p1/score_wt: equity phút cuối mỗi ngày UTC (ngày cuối = phút cuối < C), đỉnh từ CAP0 = 35 000.
  CAGR trên [2021-07-01, C); maxDD = DD MTM theo ngày; Calmar = CAGR / |maxDD|. Calmar kỳ 2021H2/2022/2023/2024H1 đúng
  định nghĩa `score_wt.DevState.devres` (mốc kỳ +07).

## Báo cho từng kịch bản
- CAGR, maxDD, Calmar: trung vị 8 seed + min/max; Calmar theo kỳ (trung vị 8 seed).
- Tỉ lệ lãi đến từ ngày sập = Σ_{ngày UTC có ≥ 1 phút ACTIVE} (E_ngày − E_ngày trước) / (E_cuối − CAP0); trung vị 8 seed.
- Kiểm sanity: S0 phải tái lập Calmar/CAGR/maxDD nền (và Calmar kỳ) trong `docs/result/wave_taper/WT_SCORE.json`
  (rows *_base), sai số tương đối ≤ 1e-3; không khớp ⇒ DỪNG, không báo số kịch bản.

## Tần suất C2 (proxy)
- Live: latch khi ≥ 3 leg có trượt > 2,5 % (250 bps) trong 24 h.
- "Ngày C2 bật" = ngày lịch +07 mà tại thời điểm mở một leg nào đó, số leg có trượt giả định > 250 bps trong (t − 24 h, t]
  ≥ 3. Báo số ngày/năm (năm = độ dài DEV [2021-07-01, C) / 365,25) và số cửa sổ (sự kiện bật, gom các lần bật cách nhau
  < 24 h thành 1). Tính cho S2 và S3 (hằng số theo nhóm).
- Proxy phân phối: gán trượt từng leg DEV bằng bootstrap (rút có hoàn lại, độc lập từng leg) từ phân phối thực nghiệm 62
  fill live (`INVEST_1206_fills.csv`, cột `slip_bps`) chia 3 nhóm tương ứng: BIG_DOWN = `level` == BIG_DOWN (8 fill);
  trong sập = fill khác có t ∈ [2026-12-05 05:26, 06:09) +07 (đợt 05:26–06:08 của INVEST §a); ngoài sập = còn lại.
  1 000 lần (seed RNG 20261206); mỗi lần × mỗi seed đếm ngày C2/năm; báo trung vị + p90 (gộp 8 000 giá trị) và trung vị
  từng seed. Chi phí trung bình của kịch bản bootstrap cũng được báo (mô tả, không phải cửa).

## Quy tắc kết luận (khoá trước, không điều chỉnh sau khi thấy số)
- "EDGE CÒN" nếu trung vị Calmar S2 ≥ 0,75 × trung vị Calmar S0 VÀ CAGR S3 > 0 ở ≥ 7/8 seed (brief: "S3 CAGR trung vị > 0 ở ≥ 7/8 seed"; 7/8 seed > 0 kéo theo trung vị > 0).
- Ngược lại "EDGE NGUY CƠ" (đề xuất ưu tiên giảm độ trễ đặt lệnh trước khi mở lại latch).

## Giới hạn đã biết (ghi trước)
- Bậc 1: bỏ qua phản hồi của chi phí lên size (size theo equity), U, stop/time-stop, DCA lưới theo giá khớp; bỏ qua trượt
  thoát. Trượt live đo từ 62 fill / 2 ngày (n nhỏ) — phân nhóm DEV dùng đợt D15 còn nhóm live dùng cửa sổ thời gian INVEST.

## Thực thi
Script `research/slip_sens_1206/` (Python, logging, không print). Kết quả `docs/result/slip_sens_1206/SLIP_SENS.md|json`.
