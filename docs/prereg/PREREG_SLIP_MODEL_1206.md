# PREREG SLIP_MODEL_1206 — công thức trượt vào theo biến động tương đối tại phút vào lệnh, áp từng leg DEV — 06/12/2026
Viết và commit TRƯỚC khi fit/tính bất cứ số nào. Phép ĐO, không tối ưu: không chạy sim, không Kaggle, không tune, không
biến thể chiến lược. Branch `research/vz-e1`, repo `~/claude_master/vz_e1_wt`.

## Câu hỏi + quan hệ với SLIP_SENS_1206
SLIP_SENS_1206 (prereg 03359303, kết quả 92477dd0, A1 cfce7db8) gán trượt theo NHÓM THÔ (BIG_DOWN +127 / trong sập +64 /
ngoài +12 bps). Owner yêu cầu thay bằng CÔNG THỨC theo chỉ số tương đối tại đúng phút vào, áp cho TỪNG leg. Cơ chế đã biết
(INVEST_1206 @ 613f0885): lệnh khớp ~8 s sau đóng nến 1m; trượt chủ yếu là drift trong 8 s đó (median drift +218 bps ở đợt
sập), impact sổ ~12 bps; coin mỏng nặng hơn. Phép đo này THAY cách gán trượt của SLIP_SENS theo yêu cầu owner; báo CẢ HAI
(SLIP_SENS S2 và kịch bản C/U ở đây), không chọn cái đẹp hơn.

## Dữ liệu hiệu chuẩn (62 fill pilot)
- Bảng `docs/result/pilot_m/invest_1206/INVEST_1206_fills.csv` (sinh bởi `research/pilot_invest_1206/invest_1206.py`, chỉ cục
  bộ Oracle): 62 fill 03/12 + 05/12/2026. Biến phụ thuộc `slip_bps` = (avg / ref − 1) × 1e4, ref = giá quyết định (close nến)
  trong dòng `[C3-LIVE-FILL]` — đúng định nghĩa INVEST_1206 (dương = bất lợi, lệnh BUY). Không lọc, không bỏ ngoại lai.
- Nến quyết định của fill = nến 1m có open_time = `barmin` (phút epoch UTC) — nến vừa đóng ngay trước quyết định.
- Nguồn nến 2026: Binance Vision DAILY `data/futures/um/daily/klines/<SYM>/1m/<SYM>-1m-<YYYY-MM-DD>.zip` (ngày UTC của barmin):
  dùng bản cục bộ `~/claude_master/parity_v11w/vision/klines_1m/<ngày>/<SYM>.zip` nếu có, nếu không tải về BỘ NHỚ (không ghi
  zip ra đĩa). Fallback nếu Vision không có: `~/collect/liq/kline1m/<ngày>.csv.gz` (collector WS: có O/H/L/C/volume, KHÔNG có
  quote_volume ⇒ quote_volume ≈ volume × close, đánh dấu). Fill không lấy được nến ⇒ loại khỏi fit, báo số + lý do.
- Kiểm căn nến (trước khi fit, cửa dữ liệu): |ref / close_nến − 1| ≤ 1 bps ở ≥ 90 % fill; không đạt ⇒ DỪNG, báo MASTER.
- Quản trị: dữ liệu thị trường 2026 chỉ dùng cho đúng các nến của 62 fill (hiệu chuẩn chi phí khớp), KHÔNG đánh giá chiến
  lược trên 2026.

## Biến giải thích (tính giống nhau ở live và DEV, chỉ dùng thông tin tới lúc đóng nến quyết định)
- `vol_rel` = (high − low) / open của nến 1m vừa đóng của chính coin đó, đơn vị bps — biến chính.
- `part` = notional_vào / quote_volume của nến đó (tỉ lệ tham gia) — biến phụ. Live: notional = cột `notional` của fill.
  DEV: notional = quantity × entry (printDone, như SLIP_SENS). quote_volume ≤ 0 hoặc part > 1 ⇒ part kẹp về 1,0 (ghi số lần).

## Mô hình (khoá)
- M1: slip = a + b·vol_rel. M2: slip = a + b·vol_rel + c·part.
- Fit bằng quantile regression (statsmodels `QuantReg`, mặc định) ở q = 0,5 (central) và q = 0,8 (upper) trên toàn bộ fill có nến.
- Chọn M2 CHỈ KHI MAE leave-one-out của mô hình trung vị M2 ≤ 0,90 × MAE LOO của M1; ngược lại dùng M1. Dạng được chọn dùng
  cho CẢ central và upper.
- Báo kèm: OLS (hệ số, R²) cho M1 và M2; pseudo-R² QR; Spearman(vol_rel, slip), Spearman(part, slip); MAE LOO (q0,5) M1/M2;
  hiệu chuẩn: dự báo central (in-sample và LOO) vs thực tế theo 3 nhóm trên 62 fill (BIG_DOWN = `level` == BIG_DOWN; trong sập
  = fill khác có t ∈ [2026-12-05 05:26, 06:09) +07; ngoài sập = còn lại — đúng phân nhóm SLIP_SENS): n, mean/median thực tế,
  mean/median dự báo; tỉ lệ fill nằm dưới dự báo upper (kỳ vọng ≈ 0,8).

## Áp DEV
- 8 seed nền OFF `tsx-x14-{a1,s7,s13,s21,s99,s123,s777,s2024}` (cùng tập SLIP_SENS), chỉ leg start < 2024-07-01 00:00 +07
  (`score_wt.legs_dev`; mở qua C: te = C, pnl = 0). Mọi leg kể cả DCA_LEVEL1.
- Nến của leg: nến 1m vừa đóng tại thời điểm vào. Căn nến (cửa dữ liệu, kiểm TRƯỚC khi tính kịch bản): với ứng viên open_time
  ∈ {start − 1′, start} (start = cột `start` printDone, +07), chọn ứng viên mà |entry / close − 1| ≤ 2 bps ở tỉ lệ leg cao hơn,
  yêu cầu tỉ lệ đó ≥ 90 % (gộp 8 seed); không ứng viên nào đạt ⇒ DỪNG, báo MASTER. Ghi rõ ứng viên được chọn.
- Nguồn nến DEV: sim (Java, Kaggle) đọc `wfo-ticker-*` (dataset Kaggle; Oracle KHÔNG còn bản ticker cục bộ — infra_ops), còn
  MTM/chấm điểm DEV dùng Vision kline1m (lake `vz-kline1m-YYYY` = data.binance.vision; cục bộ chỉ còn `~/claude_master/gvz/k2021`
  đủ OHLCV và `~/claude_master/res1109/r1_s1/kl` chỉ có close). ⇒ Lấy O/H/L/quote_volume từ Binance Vision MONTHLY
  `data/futures/um/monthly/klines/<SYM>USDT/1m/<SYM>USDT-1m-<YYYY-MM>.zip` (tháng UTC của nến), tải vào BỘ NHỚ, chỉ giữ đúng
  các nến cần (ts < 2024-06-30 17:00 UTC = C, assert), lưu bảng nhỏ `~/claude_master/w3/slip_model_1206/dev_bars.parquet`.
  Không có monthly ⇒ thử daily của đúng ngày cần. Kiểm cùng nguồn: close Vision vs `k2021` (2021, so cả O/H/L/C/quote_volume)
  và vs `res1109 kl` close (2022+) trên mọi nến ghép được: báo tỉ lệ khớp tuyệt đối (rel ≤ 1e-9).
- Leg thiếu nến: vol_rel/part = trung vị của nhóm (BIG_DOWN / trong sập / ngoài) cùng seed; báo số. Thiếu > 2 % leg ở bất kỳ
  seed nào ⇒ DỪNG, báo MASTER.
- slip_leg = max(0, mô hình). Kịch bản C = central (q0,5), U = upper (q0,8). S0 = như sim.
- Chi phí bậc 1 như SLIP_SENS: cost_i = slip_i / 1e4 × quantity_i × entry_i trừ vào equity tại phút mở (m0 ≤ m), giữ vĩnh
  viễn; equity phút S0 = `research/gvz/gvz_mtm.py` `use_fix_midnight(True)` qua nguồn giá + DevState của
  `research/wave_taper/score_wt.py` (tái dùng nguyên các hàm `research/slip_sens_1206/slip_sens.py`: ArrState, metrics,
  waves_of, active_array, crash_share). Nhóm "trong sập" DEV = đợt D15 nhân quả output SwavePolicy `wtp-a-<seed>`, luật
  [start, end) — như SLIP_SENS (chỉ dùng để báo phân phối, không dùng trong công thức).
- Sanity (cửa): S0 tái lập SLIP_SENS S0 từng seed (`docs/result/slip_sens_1206/SLIP_SENS.json` rows.<seed>.S0: Calmar,
  CAGR, maxDD; trung vị 2,2242 / 38,20 / −17,17) sai số tương đối ≤ 1e-3; không đạt ⇒ DỪNG, không báo số kịch bản.

## Báo
- Hệ số + chẩn đoán fit (mục Mô hình), mô hình chọn.
- S0 / SLIP_SENS-S2 / C / U: Calmar, CAGR, maxDD trung vị 8 seed + min/max; Calmar theo kỳ 2021H2/2022/2023/2024H1 (trung vị);
  tổng chi phí thêm (trung vị); tỉ lệ lãi đến từ ngày sập (như SLIP_SENS).
- Phân phối slip dự báo trên DEV (C và U): median / p90 / p99 theo 3 nhóm (gộp 8 seed) + vol_rel, part tương ứng.
- C2 proxy: mỗi leg DEV slip_sim = dự báo central (chưa kẹp 0) + residual rút có hoàn lại từ residual in-sample của mô hình
  central trên các fill đã fit; 1 000 lần × 8 seed (RNG 20261206). "Ngày C2 bật" (đúng chữ, rút kinh nghiệm m1 của A1
  SLIP_SENS) = ngày lịch +07 của thời điểm MỞ BẤT KỲ leg nào t mà số leg có slip_sim > 250 bps trong (t − 24 h, t] ≥ 3. Báo
  ngày/năm (năm = [2021-07-01, C) / 365,25): trung vị + p90 (gộp 8 000 giá trị) + trung vị từng seed; số sự kiện (gom lần bật
  cách < 24 h). Chỉ để tham khảo thêm: biến thể "chỉ xét lúc mở leg > 250 bps" (luật cũ SLIP_SENS) và C2 tất định của C/U.

## Quy tắc kết luận (giữ nguyên SLIP_SENS, khoá trước)
- "EDGE CÒN" nếu Calmar trung vị C ≥ 0,75 × Calmar trung vị S0 VÀ CAGR U > 0 ở ≥ 7/8 seed (⇒ trung vị > 0).
- Ngược lại "EDGE NGUY CƠ".

## Giới hạn đã biết (ghi trước)
- n = 62 fill / 2 ngày / 1 cú sập; cỡ lệnh live ~20–110 USD còn DEV lớn hơn ⇒ `part` DEV ngoại suy ngoài miền fit (nếu M2
  được chọn). Bậc 1: bỏ phản hồi chi phí lên size/U/stop/DCA, bỏ trượt thoát. Drift 8 s phụ thuộc độ trễ live hiện tại.

## Thực thi
Script `research/slip_model_1206/` (Python, logging, cấm print). Kết quả `docs/result/slip_model_1206/SLIP_MODEL.md|json`.
