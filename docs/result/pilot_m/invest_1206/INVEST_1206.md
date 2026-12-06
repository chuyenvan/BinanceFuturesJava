# INVEST_1206 — Điều tra CHỈ-ĐỌC pilot 5.000 trước quyết định mở KILLSW latch (C2, 05/12 06:08)

- Ngày: 06/12/2026. Người làm: agent Opus (MASTER giao). Phạm vi: chỉ đọc dữ liệu đã kéo về Oracle; không kết nối 242, không sửa code, không build/deploy, không chạy sim, không reset latch. Không dùng PnL để kết luận.
- Jar live: md5 55fe7e20 (HOTFIX-NET1) = worktree `~/claude_master/w3/c3_net1` @ `ac508dcf` (ghim trong `deploy/gates/A1_APPROVED_OPS.commit`, A1_NET1 vòng JAR PASS). Mọi dẫn chứng code bên dưới là `src/main/java/com/binance/chuyennd/...` của worktree này.
- Log: `pull242/2026-12-05/logs/full.log@1796520180_147354530.gz` (md5 f94558cf; log CỘNG DỒN 16/11 09:21 → 06/12 08:23). "L<n>" = số dòng sau `zcat` file này. Giờ +07.
- Script: `research/pilot_invest_1206/invest_1206.py` (logging, không print). Số liệu: `INVEST_1206.json`; bảng fill `INVEST_1206_fills.csv` chỉ để cục bộ trên Oracle (`.gitignore` chặn *.csv, không commit; tái tạo bằng script).
- Đối chiếu: số trượt của script khớp PILOT-M D_20261203/04 (median −8,48 / +24,00 bps, max 193,3 / 526,0 bps; n 30/32).

## ⚠ Đính chính bối cảnh
Brief/status ghi "32 SUBMIT dồn vào 05:48–06:08, trước đó 0 lệnh từ 04/12 07:00". Thực tế: 32 SUBMIT nằm trong **05:26:06 → 06:08:07** (42′): 13 lệnh PREDICT ở tick selector 05:26 (L759419), 4 lệnh 05:42–05:47, 15 lệnh 05:48–06:08. Cửa sổ 20′ dày nhất = **16 lệnh** (05:46–06:06). Trước đó 0 SUBMIT suốt **34,2 h** (lệnh trước: 03/12 19:11). Không đổi kết luận PILOT-M, chỉ đổi mô tả.

---
## (a) Đợt dồn lệnh 05/12 05:26–06:08

**Thị trường (dòng `Check level market` mỗi phút; DownAvg15M = TB drawdown 15′ của ~100 coin giảm mạnh nhất, `MarketBigChangeDetector`):**

| bar | DownAvg1′ % | DownAvg15M % | BTC 1′ % | BTC 15′ % | level |
|---|---|---|---|---|---|
| 05:25 | −0,76 | −2,18 | +0,07 | −0,90 | – |
| 05:40 | −2,38 | −3,84 | −0,72 | −1,91 | – |
| 05:45 | −1,81 | −4,92 | −1,62 | −3,49 | – |
| 05:46 | −4,66 | −8,79 | −0,94 | −4,38 | BIG_DOWN |
| 05:47 | −6,45 | −13,41 | −0,20 | −4,50 | BIG_DOWN |
| 05:48 | −5,07 | **−16,07** | −2,17 | −6,59 | BIG_DOWN (L761071) |
| 05:49 | −1,21 | −15,35 | +1,82 | −4,75 | – |
| 06:07 | −5,68 | −9,73 | −2,52 | −6,58 | BIG_DOWN |
| 06:08 | −0,10 | −7,45 | −0,74 | **−7,31** | – |
| 06:09 | −6,39 | −12,60 | +0,44 | −6,90 | BIG_DOWN (sau latch) |

- BTC xấp xỉ **−12 %** từ đỉnh 05:00–05:30 tới đáy 06:08 (cộng dồn chuỗi btcRate 1′). Cả 4 chỉ số (DownAvg1′, DownAvg15M, BTC1′, BTC15′) ở phút cực trị đều là **phút tệ nhất trong toàn bộ 28 467 phút live từ 16/11** (hạng 0/28 467). BIG_DOWN kích hoạt 5 phút (05:46, 05:47, 05:48, 06:07, 06:09) — **lần đầu tiên từ khi pilot bật**; 4 phút đầu → 8 leg BIG_DOWN (2 leg/phút = NUMBER_ENTRY_EACH_SIGNAL), phút 06:09 bị latch chặn.
- q_t gate = 0,009967 (05:01 và 06:01, không đổi). Tick 05:20–05:25: n_cand 13, **n_pass 0**; tick 05:26: n_cand 13, **n_pass 13** (L759566, thr 0,0179–0,0231). Gate so p15 dự báo 15′ CẤP THỊ TRƯỜNG (chung mọi coin) với ngưỡng từng coin ⇒ khi p15 bật lên sau cú giảm, cả rổ ứng viên qua cùng lúc. Đây là cơ chế "vào theo mẻ" của thiết kế (sim cũng vậy: printDone DEV có nhiều phút mở 24 leg cùng phút).

**Bot có đúng thiết kế không:** CÓ (tin cậy cao).
- K24: tối đa 13 leg PREDICT/tick selector (≤ 24). U_before 0,252 → 0,470 (< 0,6; KILLSW HOURLY 05:00 open 18 U 0,252 → 06:00 open 35 U 0,422 → 07:00 open 42 U 0,457).
- Budget leg0: b / [0,0225·C·(1−U/0,6)] = 1,00 (21 leg), 0,97–0,99 (10 leg; C lấy eq giờ gần nhất nên lệch làm tròn) ⇒ tier 1, đúng công thức; b/C max 1,30 % (< trần 4,5 %). DCA leg (HUSDT) tỉ số 0,97.
- BIG_DOWN bỏ gate p15 đúng thiết kế (`DetectEntrySignal2TradeNormal.java:1303-1313`).

**So DEV (sim nền K24+skipFull+X14, 8 seed `tsx-x14-*`, chỉ leg start < 2024-07-01, 2 305–2 458 leg/seed, 1 088 ngày):**

| chỉ số | live 05/12 | DEV gộp 8 seed |
|---|---|---|
| max số leg trong 1 cửa sổ 20′ của ngày | 16 | p50 0 · p90 1,7 · p95 19 · p99 31 · max 48 ⇒ live ở **phân vị ~94,2–94,5**; 5,8 % số ngày ≥ 16 (≈ **21 ngày/năm**, từng seed 20,1–22,2) |
| cỡ "đợt" (leg cách nhau ≤ 30′) | 32 | p90 26 · p99 51 ⇒ live ở **phân vị ~92,7–92,9** (7–8 % số đợt ≥ 32) |
| đợt có ≥ 12 h nghỉ trước | 32 (nghỉ 34,2 h) | live ở **phân vị ~90,4–90,9** (910 đợt) |

**Kết luận (a):** đợt 32 lệnh là phản ứng ĐÚNG THIẾT KẾ với cú sập mạnh nhất từ khi live (BTC −6,6 %/15′, alt top-100 −16 %/15′). Theo DEV đây là sự kiện đuôi nhưng **bình thường của hệ** (~1 ngày / 17 ngày giao dịch có mật độ tương tự; DEV có đợt tới 48 leg/20′). Rủi ro thật là tập trung vốn (U 0,25 → 0,47 trong 40′, cùng một cú sập) — đúng chỗ hướng "giới hạn chân/đợt" (VB) đang chờ owner. **Tin cậy: cao** (cơ chế, giới hạn); **trung bình** cho phép so phân vị (sim vốn 35 000 vs live 5 000, sizing theo tỉ lệ nên số leg so được; sim không có trượt/độ trễ).

---
## (b) Trượt giá vào (mọi FILL pilot 03/12 07:00 → 06/12 07:00)

Định nghĩa: slip = avg/ref − 1 (BUY), ref = giá quyết định (close nến) trong dòng `[C3-LIVE-FILL] ... ref=`; trùng 6/6 với `adverse` của C2_WARN. Đặc trưng thanh khoản lấy từ `[EXEC-PROBE]` (snapshot sổ lệnh ~1 s sau quyết định, `ops/ExecProbe.java:71-73`): spread, `side_ntl` (notional 20 mức phía ask), `slip_x025` (vwap đi sổ cho 0,25× notional sổ giấy ≈ cỡ lệnh live), tách `drift` (mid lúc snapshot so ref) và `impact`. 61/62 fill ghép được probe. Không có quote volume 24 h trong pull242 (psym là map dự báo, feat_dump chỉ có dòng cấp thị trường) ⇒ dùng sổ lệnh thay.

| nhóm | n | median bps | mean | p90 | max | > c2Warn 170 | > c2Slip 250 |
|---|---|---|---|---|---|---|---|
| D=03/12 | 30 | −8,5 | +7,1 | 88,6 | 193,3 | 1 | 0 |
| D=04/12 (đợt 05:26–06:08) | 32 | +24,0 | +63,6 | 226,1 | 526,0 | 5 | 3 |
| BIG_DOWN | 8 | +42,8 | +127,0 | 417,3 | 526,0 | 3 | 2 |
| PREDICT | 53 | −0,0 | +22,4 | 98,2 | 370,5 | 3 | 1 |
| Tất cả 62 | 62 | +0,0 | **+36,3** | 153,9 | 526,0 | 6 | 3 |

**6 leg > c2Warn:**

| sym | level | slip | spread | side_ntl $ | drift | impact | bar_ret | ghi chú |
|---|---|---|---|---|---|---|---|---|
| LABUSDT 05:48 | BIG_DOWN | 526 | **115** | 14 188 | **+263** | 57 | **−22 % (C4)** | L760836 |
| BEATUSDT 06:08 | BIG_DOWN | 371 | 19 | **969** | **+589** | 10 | −10 % (C4) | leg gây latch |
| VELVETUSDT 06:05 | PREDICT | 371 | 23 | **768** | **+238** | 14 | −1 % | |
| JCTUSDT 06:01 | PREDICT | 231 | 9 | 13 175 | **+198** | 5 | +1,8 % | |
| AGTUSDT 03/12 16:56 | PREDICT | 193 | 4 | 23 574 | −16 | 8 | −0,1 % | snapshot sạch; trượt phát sinh sau snapshot (chưa giải thích) |
| XANUSDT 05:49 | BIG_DOWN | 178 | **105** | 6 331 | −545 | **171** | +0,3 % | |

- Đặc điểm chung: 5/6 nằm trong đợt sập 05:48–06:08; median nhóm này drift **+218 bps** (phần còn lại −3), impact 12 bps (còn lại 6), spread 21 vs 6 bps. Spearman với slip: `slip_x025` ρ = 0,72; spread ρ = 0,35; độ sâu `side_ntl` ρ = −0,13; độ trễ không tách được (ρ âm, gây nhiễu bởi thứ tự lệnh trong mẻ).
- Độ trễ: quyết định ở **+8,4 s** sau đóng nến (median `lat_dec_ms`, p90 12,3 s), lệnh trong một mẻ gửi tuần tự ~0,5 s/lệnh (13 lệnh 05:26:06,8 → 05:26:14,3). Ở phút sập-bật (BTC 1′ −2,2 % rồi +1,8 %) alt chạy hàng trăm bps trong vài giây ⇒ **thành phần chính là drift giữa giá đóng nến và lúc khớp**, không phải độ sâu sổ (cỡ lệnh live 20–90 USD nhỏ so với sổ, trừ BEAT/VELVET sổ < 1 000 USD và LAB/XAN spread > 100 bps).
- **Giả định sim** (`config tsx-x14-*`): `SIM_SLIPPAGE_RATE=0.000067` (0,67 bps mỗi chân; `research/OrderTargetInfoTest.java:293-294` trừ ×2 cho vào+ra), `SIM_RATE_FEE=0.000982` trừ MỘT lần trên notional vào (`OrderTargetInfoTest.java:283-286`, ≈ phí taker 0,05 %×2 — khớp phí live, ví dụ EVAA 0,0316 USDT/63,4 USDT). `SIM_ENTRY_COST_MODE` (bucket NC/C1/C2/C4, `tradecore/EntryCost.java`) **không bật** trong nền. ⇒ Lệch: trượt vào live TB **+36 bps/leg** (đợt sập +64, BIG_DOWN +127) so với sim 0,67 bps; median gần 0 (ngày thường có trượt âm). Phía thoát không đo ở đây.

**Phương án vận hành (chỉ mô tả, chưa tune, cần prereg + DEV trước khi dùng):**

| phương án | tác dụng trên 6 leg | rủi ro tương đương sim↔live |
|---|---|---|
| Lọc thanh khoản tối thiểu (spread ≤ X bps và/hoặc độ sâu 20 mức ≥ Y USD lúc quyết định) | bắt LAB, XAN (spread > 100) và BEAT, VELVET (sổ < 1 000); không bắt JCT, AGT | sim không có lịch sử sổ lệnh ⇒ phải dùng proxy (khối lượng nến/24 h, biên độ nến); đổi tập coin được chọn (slot K24 dồn coin kế) ⇒ cần backtest DEV + VALIDATION; mô tả thăm dò: spread ≤ 20 bps giữ 87 % leg, bỏ 3/6 leg > c2Warn |
| Limit/IOC có trần (ref×(1+cap)) thay MARKET | chặn đuôi trượt | không khớp đúng lúc giá bật lên ⇒ chọn lọc ngược (khớp leg tiếp tục rơi, lỡ leg bật); sim giả định khớp chắc tại close ⇒ cần mô hình khớp trong sim |
| Giảm độ trễ quyết định / gửi lệnh song song | giảm drift (thành phần chính) | không đổi logic chọn lệnh ⇒ ít rủi ro parity nhất; là sửa jar ⇒ A1 + deploy; quyết định sớm hơn trên nến chưa chốt là rủi ro dữ liệu (đã có guard MINUTE-FIN) |
| Tách lệnh (TWAP vài giây) | impact đã nhỏ (median 6 bps) | thêm độ trễ ⇒ có thể tăng drift; không khuyến nghị |
| Bỏ/giảm leg BIG_DOWN trên nến sập C4 hoặc giới hạn chân/đợt | 2 leg C4 (LAB, BEAT) là 2 trượt lớn nhất | đổi chiến lược ⇒ phải prereg DEV (EntryCost bucket đã có trong sim để định giá) |
| Nâng ngưỡng c2Slip / cửa sổ C2 | không giảm trượt, chỉ giảm latch | che vấn đề thực thi; chỉ owner quyết |

**Kết luận (b):** trượt lớn tập trung ở phút sập-bật, do **drift trong ~7–8 s từ đóng nến tới khớp** cộng sổ mỏng/spread rộng ở coin nhỏ; ngày thường trượt quanh 0. Chi phí thực > giả định sim ~35 bps/leg vào khi có sập. **Tin cậy: trung bình–cao** (n = 62, chỉ 2 ngày có lệnh; AGT chưa giải thích).

---
## (c) D1 HUSDT — DCA_LEVEL1 05/12 05:50:06, cid c3-HUSDT-29940409-1

**Chuỗi sự kiện (log):** leg0 cụm hiện tại 03/12 16:56:06 fill avg **0,00688** (ref 0,0069; L695747). 05:41–05:49 mỗi phút: `AI PASS [HUSDT] ... symbolPred: 0,12–0,20` rồi `Not trade because over capital or budget not enough: HUSDT DCA_LEVEL1` (sổ giấy). 05:50:06.587 `AI PASS [HUSDT] 15M(41,94%) symbolPred 0,118` (L761368) → 05:50:06.588 `[C3-LIVE] SUBMIT HUSDT DCA_LEVEL1 ... legIdx=1 U_before=0,4176` (L761371), ref **0,003434**. Không có dòng `[LIVE-DCA-GRID]` nào trong 04:50–05:51 (cả log chỉ có 15 dòng loại này, đều là RIVERUSDT).

**Code đường DCA live (jar 55fe7e20):**
1. Nhánh LEGACY: trong cùng 2 điểm gọi của sim (levelChange ≠ null: `DetectEntrySignal2TradeNormal.java:472-491`; isDcaAlt: `:498-512`, dòng "DCA big loss"), bot lấy danh sách từ `DcaProcessor.getDCAProduction(...)` (`tradecore/DcaProcessor.java:156-179`) trên `BudgetManager.symbol2Pos` = **vị thế TÀI KHOẢN CHÍNH** (HUSDT là vị thế legacy tk chính, có trong "DCA big loss") và gọi `createOrderBuyRequest(DCA_LEVEL1, symbolPred = getSymbolPred(...))` ⇒ đó là lý do symbolPred ≠ null.
2. `createOrderBuyRequest0` gọi `C3LiveHook.onLeg(...)` (`:1371-1373`) **TRƯỚC** chốt LEGACY của sổ giấy (`:1390`). Phía c3 có chốt LEGACY riêng (`C3LiveEntry.java:228`, vị từ `LegacySymbols.blocksC3` — `C3LiveRuntime.java:417`); HUSDT dù nằm trong `[LEGACY] managed 43` (vị thế tk chính) vẫn qua chốt này (lệnh đã SUBMIT) ⇒ `blocksC3(HUSDT)=false`, nhất quán với chế độ tài khoản con (`LegacySymbols.java:102+`: chỉ chặn khi `excludeLegacyHeld`).
3. `C3LiveEntry.decide` (`c3live/entry/C3LiveEntry.java:231-243`) áp cho MỌI leg DCA bất kể nguồn: phải đang giữ cụm, không có leg treo, và `gridDue(firstEntryPrice, refPx, legCount)` = `DcaUtils.shouldDcaGrid` (`c3live/runtime/C3LiveRuntime.java:420`; `tradecore/DcaUtils.java:32-43`). firstEntryPrice = giá khớp leg đầu (`c3live/book/LiveBookC3.java:364-369`).
4. Tại 05:50: 0,003434 / 0,00688 − 1 = **−50,09 % ≤ −50 %** ⇒ ĐẾN BẬC 1 đúng ở nến 05:49. 05:41–05:49 `onLeg` vẫn được gọi nhưng trả `DCA_NOT_DUE` (log mức DEBUG — không thấy), nhánh live-only của lưới (`paperDcaGrid` → `C3LiveHook.dcaDue`, `:1222-1253`) cũng không ra dòng nào ⇒ nhất quán: giá chỉ chạm −50 % ở nến 05:49. Sau khi leg 1 đã đặt, cùng tick lưới thấy legCount=2 (bậc −75 %) nên không in `[LIVE-DCA-GRID]`.
5. Gate: với DCA, `AIRejectFilter.entryGate` đặt `sp = predictSymbolTrade ? symbolPred : null` (`ai_ml/onnx/entry/AIRejectFilter.java:96`) ⇒ symbolPred ≠ null **không đổi ngưỡng** (vẫn base như sim).

**Sim:** DCA lưới qua `DcaProcessor.getDCA` nhánh `DCA_GRID_ENABLED` (`DcaProcessor.java:40-43`) tại đúng 2 điểm gọi (`research/SimulatorMarketLevelTicker1MStopLoss.java:383-404`, `:413-422`), `createOrderBUY(..., DCA_LEVEL1, ..., null)`. ⇒ Với **sổ thật** hành vi tương đương: cùng tick, cùng điều kiện bậc, cùng gate; chỉ khác đường gọi và log.

**Kiểm toàn bộ:** mọi leg DCA live từ khi pilot (1 leg) đều đạt bậc lưới. Sau latch, 1 882 lần leg DCA (gần như toàn bộ từ nhánh legacy) gọi vào c3 bị `KS_BLOCKED latch` (L763539…) — xác nhận nhánh này thường xuyên đi vào `C3LiveEntry`.

**Phát hiện phụ — SỔ GIẤY (ShadowBookC3) lệch sim:** cũng nhánh legacy nhồi leg DCA vào sổ giấy **không kiểm bậc** (`DetectEntrySignal2TradeNormal.java:1396-1400` chỉ kiểm `isHolding`): 34/35 lần `[SHADOW] add-leg` có drop > −50 % (median −1,5 %), 32 lần kể từ pilot; ví dụ HUSDT leg 2–4 ngày 03/12 19:10–19:12 ở −3,8 %…−5,4 % (L699982). Không ảnh hưởng tiền thật (sizing live dùng LiveBookC3), nhưng **sổ giấy không còn là bản sao sim** cho DCA ⇒ mọi so sánh parity dựa trên sổ giấy/EXEC-PROBE DCA cần loại các leg này.

**Kết luận (c):** **hành vi thiết kế, không phải bug lưới giá** ở sổ thật; DCA live **không thể** mở khi chưa tới −50 % (chốt tại `C3LiveEntry.java:238`, áp mọi nguồn). Vướng mắc là **PILOT-M D1 báo sai** (dựa vào dòng `[LIVE-DCA-GRID]` + symbolPred=null) và **bug parity sổ giấy**. Lệch nhỏ còn lại: live tính bậc trên giá KHỚP leg0 (có trượt) còn sim trên giá vào sim ⇒ live có thể DCA sớm hơn sim một khoảng bằng trượt vào leg0 (vd +50 bps ⇒ bậc cao hơn 0,25 %). **Tin cậy: cao.**

---
## (d) oi_feat STALE 05/12

**Pipeline:** `websocket/OpenInterestIngestor2AerospikeNew.java:75-99` — luồng `startOiFeatComputeLoop` CHẠY TRONG `BinanceDataIngestor` (process live #1 trên 242, không phải cron Oracle), chu kỳ 60′, mỗi lượt gọi `research/oibackfill/ComputeOiFeat2Live242.runOnce` (đọc lịch sử đủ từ Aerospike Oracle 161.118.212.3:3222 ∪ dữ liệu tươi 242, ghi `oi_feat_*` lên 242; ~29′/lượt theo comment). Bot đọc qua `LiveOiFeatProvider` (refresh ~:35 mỗi giờ) và guard `[OI-GUARD-2]` (`DetectEntrySignal2TradeNormal.java:1038-1047`; tuổi = lastKey OI_Z của BTC/ETH trên 242, `LiveOiFeatProvider.java:366-376`; ngưỡng `MERGE_TOL` 120′).

**Diễn biến 05/12:** refresh 07:35 fresh 07:10 (tuổi 26′) → **08:35 fresh 07:20 (tuổi 76′, L772235)** → guard 09:22 tuổi 121′ (L773778) … 09:35 tuổi 134′ (L774009; 16 WARN, 14 ERROR `[S1] skip tick`) → refresh **09:36:02 fresh 09:10** (L774021) ⇒ tự hồi trước tick 09:36. Tức là lượt tính ~08:3x **không ra dữ liệu mới**, lượt ~09:3x bù lại.

**Vì sao dừng:** **chưa xác định nguyên nhân gốc** — log ingestor 242 không có trong pull242. Đã loại trừ phía Oracle: container `aerospike-wfo` chạy liên tục 7 tuần; bộ đếm kết nối proto tăng đúng nhịp mỗi giờ (:32 và :35/:36 UTC) ở 05/12 y hệt 04/12 (kể cả 01:32 và 02:32 UTC = 08:32, 09:32 +07) ⇒ Oracle vẫn được 242 kết nối hằng giờ. Ứng viên còn lại: lượt 08:3x lỗi/không có OI thô mới (REST OI Binance hoặc bước ghi 242).

**Lặp lại?** Quét toàn bộ log 16/11 → 06/12: `[OI-GUARD-2]` và `[S1] skip tick` CHỈ xuất hiện ngày 05/12. Tuổi lúc refresh bình thường ~26′ (median từ 23/11, p95 26,3′); lần gần nhất có lỡ nhịp: 01/12 (50′), 22/11 (36′). **Điểm yếu cấu trúc:** tuổi chạm ~86′ ngay trước mỗi lượt mới ⇒ **lỡ MỘT lượt hằng giờ là vượt 120′** (~15–25′ guard).

**Nếu mở latch mà oi_feat stale:** fail-closed cho LỆNH MỚI: `predictAllCandidates` trả rỗng (`:1043-1046`) ⇒ không PREDICT; `selPnp` rỗng (xoá `:998`, chỉ nạp sau guard `:1146`) ⇒ `buildS1Pool` null ⇒ `bigDownSelectS1` "CHUA co S1 → 0 leg" (`:750-758`) ⇒ không BIG_DOWN. **DCA và thoát lệnh vẫn chạy** (nhánh DCA dùng dự báo cấp thị trường `aiBrain.predictAll`, không qua guard OI) — DCA vẫn bị chốt bậc lưới ở `C3LiveEntry`. ERROR `[S1] skip tick` là hệ quả mong đợi (làm K6 đỏ giả).

**Kết luận (d):** cơ chế rõ, an toàn (fail-closed lệnh mới); nguyên nhân gốc chưa rõ; mới xảy ra 1 lần/20 ngày. **Tin cậy: cao** (hành vi), **thấp** (nguyên nhân).

---
## Điều kiện để mở latch

| vấn đề | đã hiểu? | rủi ro nếu mở ngay | biện pháp tối thiểu |
|---|---|---|---|
| (a) Đợt 32 lệnh / 42′ | **Có** — đúng thiết kế (K24, U < 0,6, budget đúng công thức), do cú sập mạnh nhất từ khi live; DEV ~phân vị 94 (≈ 21 ngày/năm) | Thị trường còn biến động ⇒ có thể lặp đợt dồn U tới ~0,5 trong < 1 h; đây là rủi ro của chiến lược, không phải lỗi | Owner chấp nhận như hành vi hệ (hoặc chọn mở khi thị trường lắng); nếu muốn giảm ⇒ hướng "giới hạn chân/đợt" qua prereg + DEV, không chỉnh tay trên live |
| (b) Trượt vào lớn | **Phần lớn** — drift ~7–8 s ở phút sập-bật + sổ mỏng/spread > 100 bps; AGT chưa giải thích | **C2 gần như chắc sẽ latch lại** ở đợt sập kế (3 leg > 2,5 % trong 24 h); chi phí thực > sim ~35 bps/leg khi sập | Chấp nhận C2 có thể bắn lại (latch là cơ chế an toàn hoạt động đúng); ghi nhận lệch chi phí sim↔live; mọi bộ lọc/limit/giảm trễ phải prereg + DEV (+ A1 nếu sửa jar) |
| (c) D1 HUSDT | **Có** — không phải bug lưới giá; nhánh legacy tk chính đi vào C3LiveEntry, bậc lưới vẫn được chốt | Thấp với tiền thật | ERRATA PILOT-M D1: chấm theo drop so giá khớp leg0 ≤ bậc, không đòi dòng `[LIVE-DCA-GRID]`/symbolPred=null; ghi bug sổ giấy (DCA không kiểm bậc) vào hàng việc parity — không chặn mở latch |
| (d) oi_feat STALE | **Cơ chế có, nguyên nhân gốc chưa** | Thấp: fail-closed lệnh mới (mất cơ hội, không mất tiền); DCA/thoát vẫn chạy; K6 có thể đỏ giả | Không chặn mở latch; xin owner kéo log BinanceDataIngestor 242 khung 05/12 07:20–09:40 để tìm nguyên nhân; theo dõi tuổi OI hằng ngày (cảnh báo khi > 90′) |

**Tóm lại:** không còn ẩn số nào cho thấy jar làm SAI với tiền thật. Quyết định mở latch là chấp nhận rủi ro thị trường (đợt dồn khi sập) và việc C2 khả năng cao sẽ bắn lại khi có sập; cả hai đều là hành vi đã thiết kế. Việc owner cần quyết: mở ngay hay chờ thị trường lắng; có chấp nhận chi phí trượt khi sập cao hơn sim hay không.
