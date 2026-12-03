# A1_SW0 — audit độc lập SMALL_WAVE SW0 (03/12/2026, ~18:40 +07)

Auditor: A1 (Claude, chỉ đọc; chỉ ghi trong `~/claude_master/w3/swave/audit/`). Prereg `PREREG_SMALL_WAVE_1203.md` sha256 6a61d39d… (khớp).
Đối tượng: REPORT_SW0.md / CHOICES_SW0.md / out/* của claw (UNIDEEP). Script kiểm + output: `audit/a1_*.py|json|parquet`, sha256 ở `audit/SHA256SUMS_A1.txt`.

## VERDICT TỔNG: **PASS-WITH-MINOR** (về thực thi) — nhưng **P1_GO chỉ đứng theo câu chữ, KHÔNG bền**

Số của claw tái lập được gần như chính xác (engine wrapper độc lập trả ROI trùng 300/300 chân, |Δ|=0; target t* trùng 4 258/4 266 chân).
Có 3 lỗi nhỏ (6 đợt phân loại sai, V2 và P0.4 dùng ledger của run KHÁC `r1-a3-a1`), không lật chữ ký nào theo câu chữ prereg.
Nhưng S-b chỉ qua nhờ t* EX-POST: vào ở phút ĐẦU đợt (nhân quả) thì tỉ số 0,436 ⇒ S-b TRƯỢT; bỏ 10 đợt lãi nhất thì 0,477 ⇒ TRƯỢT.
S-c 3/4 chỉ nhờ kỳ "2021H2" = 9 đợt tháng 12/2021 (CI90 chứa 0, ngưỡng q chỉ có 7–30 ngày lịch sử, không có P0.3 đối chứng).

## Bảng mục 1–8

| # | mục | kết luận | bằng chứng chính |
|---|---|---|---|
| 1 | V1 / độ tin "0 PASS" | **LỖI nhỏ (không lật)** | printDone tsx-x14-a1 (PST, s_ms ∈ [đầu−15′, cuối+60′]): bảng nhầm lẫn claw 0PASS/pd 0PASS = 900; claw 0PASS/pd có PASS = **6** (2022-01-22 ×2, 01-27 ×2, 05-13, 06-13); claw PASS/pd 0 = 0; PASS/PASS = 177. Phút PASS gate vs printDone khớp 100 % từ 2022Q3; lệch 2021Q4 (gate 45 / thật 30), 2022Q1 (16/21), 2022Q2 (113/105). S-a: claw 89,86 % → **89,40 %** (pd) / 89,25 % (tính cả BIG_DOWN). P0.2 hiệu chỉnh 865 đợt **+1,571 %** CI90 [+1,153; +1,980]; P0.3 hiệu chỉnh 183 đợt **+3,061 %** [+2,175; +3,897]; tỉ số **0,513** (CI90 tỉ số [0,34; 0,78], P(≥0,5)=0,54). S-a/S-b KHÔNG lật theo câu chữ. Ghi thêm: printDone có 152 lệnh `BIG_DOWN` (76 phút, đường vào khác gate p15, 149/152 là cụm mới) — 13 đợt "0 PASS" thật ra có lệnh BIG_DOWN; prereg định nghĩa PASS = gate nên chỉ ghi NGHI về diễn giải "sót". |
| 2 | Thiên lệch t* EX-POST (NGOÀI prereg, chỉ mô tả) | **ĐÁNG KỂ — lật S-b** | Cùng 865 đợt, top-5 S1, cùng engine/bucket: **F = phút đầu đợt** +1,334 % [+0,889; +1,786], tỉ số **0,436** [0,26; 0,69], P(≥0,5)=0,32 ⇒ S-b TRƯỢT. Chênh cặp t*−F = **+0,236 pp** [+0,070; +0,406] (≈15 % TB P0.2); t*=F ở 50,4 % đợt; trên 426 đợt t*≠F: t* +1,416 % vs F +0,936 %. **R = phút đầu max r/q_t ≥ 0,5**: chỉ 294 đợt (599 đợt không bao giờ chạm 0,5), +2,348 % [+1,554; +3,145], tỉ số **0,767** [0,47; 1,22]; t* trên cùng 294 đợt +2,519 % (chênh cặp +0,171 pp, CI chứa 0). Nghĩa: phần lớn "giá trị" P0.2 đến từ CHỌN ĐỢT (đợt chạm r/q cao), thiên lệch timing trong đợt ~0,2 pp. Phủ dữ liệu: F 4 181/4 266 chân, R 1 419/1 432 (thiếu OHLC trong cache claw, không tải thêm). |
| 3 | Code P0.2/P0.3 | **ĐẠT** (+1 NGHI về V2) | sp THẤP=TỐT: symbolPred printDone == SP15 tại phút vào 2 222/2 222; sort asc ✓. Bỏ coin đang giữ: lock tự dựng từ printDone tái lập 4 258/4 266 chân t* ✓. Giá vào = close nến t* (ts = ĐẦU nến) × (1+bucket) ✓; entry printDone == close res1109 tại s_ms 1 683/1 707 (98,6 %; ±1′ chỉ 20/23) ⇒ quy ước vào ở close nến tín hiệu đúng như X14; engine xử lý từ nến SAU phút vào (không look-ahead nội nến) ✓. Phí 0,000982 + 1 slip + funding ✓ (58 chân không có file funding ⇒ funding 0). ROI cụm = TB đều các chân, P0.2 và P0.3 cùng định nghĩa ✓. **V2**: so engine với ledger `clusters_r1a3_a1` = run `~/kaggle_sim/out/r1-a3-a1` (khác tsx-x14-a1: WFO_FUNDING_PRED_DIR khác, printDone md5 khác; chung 1 647/2 222 cụm) — KHÔNG phải printDone tsx như prereg ghi. Kiểm bắc cầu: trên 1 630 cụm 1-chân chung, ROI printDone tsx (pnl/margin) == ret r1a3 ≤1e-4 ở 100 %, giờ thoát trùng 100 % ⇒ V2 vẫn có giá trị kiểm engine. |
| 4 | D15 + đợt | **ĐẠT (2 ghi chú)** | Nhân quả: ngưỡng giờ h dùng [h−90d, h) ✓, khởi động 7 ngày ✓, sàn −1 % ✓. ts res1109 = ĐẦU nến UTC: 3 ví dụ (1000XEC 20220513-0700, ACH 20230310-0700, 1000BONK 20240109-1900) close res1109 == close Aerospike cùng phút ✓. Loại index/stable ✓ (claw loại thêm USTC — hợp lý). Ghi chú: (a) "khoảng lặng ≤15′" claw cài là chênh chỉ số ≤15 (lặng ≤14′); đúng chữ (lặng ≤15′) cho 1 068–1 070 đợt thay vì ~1 080 — không đáng kể; (b) "2021H2" = chỉ 12/2021, ngưỡng q chỉ dựa 7–30 ngày lịch sử. |
| 5 | Tính lại độc lập | **ĐẠT** | Số đợt (code riêng, không import claw): **1 079** (q lower) / 1 081 (linear) vs claw 1 083; trùng chính xác start/end 1 067. D15 vs claw: max|Δ| 1,3e-3 (khác tập loại trừ + float32). TB P0.3 tính lại (từ chân): **+2,949 %** ✓ (claw +2,949 %); TB P0.2 **+1,594 %** ✓; engine độc lập trên mẫu 300 chân trùng 100 %. P0.4 từ printDone tsx THẬT: phút 1 **+4,67 %** [+3,53; +5,60] (1 070 chân/82 ngày); 2–5 **+0,28 %** [−3,45; +3,45] (891/50); 6+ +4,58 % [+3,04; +5,51] (95/10). Claw (ledger r1a3): +4,36 / +0,27 / +3,51 — **LỖI nhỏ nguồn** (ghép lệnh run r1a3 vào phút PASS tsx), kết luận định tính giữ nguyên. |
| 6 | Theo kỳ + top-10 | **S-c mong manh** | P0.2 t* hiệu chỉnh: 2021H2 +2,18 % (n=9, CI90 [−0,21; +4,45]); 2022 **−0,34 %** (283) [−1,35; +0,68]; 2023 +2,42 % (373); 2024H1 +2,67 % (200). P0.3: 2021H2 n=0; 2022 +2,61 % (92); 2023 +4,47 % (51); 2024H1 +2,29 % (40). Tỉ số theo kỳ: 2022 −0,13; 2023 0,54; 2024H1 1,16. S-c 3/4 đạt NHỜ 2021H2 (9 đợt, CI chứa 0). F: 2022 −0,73 %; R: 2022 −0,41 %, 2021H2 n=1. Top-10 đợt lãi nhất = 8,2 % tổng; bỏ top-10: P0.2 +1,459 %, tỉ số **0,477** ⇒ S-b TRƯỢT (F bỏ top-10: 0,398). |
| 7 | Vi phạm luật | **ĐẠT (giới hạn kiểm)** | Code claw: không lệnh ghi Aerospike (chỉ `client.get`), không http/git/kaggle/subprocess; res1109 chỉ mở ≤2024-06; OHLC/funding cắt `< CUT`; printDone/pred đọc cả file rồi lọc ngay (chấp nhận như WG0). `logs/sw0_t1.err` (log agent) không có git/curl/wget/ssh/103.157. tmp/ohlc 1,5 GB (từng file ~42 MB < 1 GB; thư mục < 4 GB) — đĩa còn 11 GB, nên dọn sau audit. KHÔNG KIỂM ĐƯỢC phía server Aerospike (không có audit log ghi). |
| 8 | Kết luận | xem dưới | |

## Số tính lại vs claw

| đại lượng | claw | A1 |
|---|---:|---:|
| số đợt D15 | 1 083 | 1 079 (độc lập) |
| đợt 0 PASS a1 | 906 | 900 (printDone) |
| S-a Q2–Q4 | 89,9 % | 89,4 % |
| TB P0.2 (t*) | +1,594 % [1,167; 2,020] | +1,571 % [1,153; 1,980] (hiệu chỉnh pd) |
| TB P0.3 | +2,949 % [1,984; 3,816] | +3,061 % [2,175; 3,897] (+6 đợt) |
| tỉ số S-b | 0,541 | 0,513 (P≥0,5 = 0,54) |
| tỉ số nếu vào phút đầu đợt (F) | — | **0,436** (S-b TRƯỢT) |
| tỉ số bỏ top-10 | — | 0,477 (TRƯỢT) |
| tỉ số R (φ=0,5, 294 đợt) | — | 0,767, CI dưới TB +1,55 % |
| S-c | 3/4 | 3/4 (nhờ 2021H2 n=9) |
| S-d | 342/năm | 340/năm (F), 116/năm (R) |
| P0.4 phút 1 / 2–5 | +4,36 / +0,27 % | +4,67 / +0,28 % (printDone tsx) |

## Kết luận và khuyến nghị cho MASTER

- Theo câu chữ prereg (t* EX-POST, đúng như MASTER viết) sau hiệu chỉnh V1: S-a ĐẠT 89,4 %, S-b ĐẠT sát (0,513), S-c ĐẠT 3/4, S-d ĐẠT ⇒ P1_GO **về thủ tục**.
- Về nội dung: S-b không bền — lật khi vào nhân quả ở phút đầu đợt (0,436) hoặc bỏ 10 đợt (0,477); S-c dựa vào 9 đợt tháng 12/2021; 2022 âm ở mọi biến thể (thị trường gấu: vào đợt 0 PASS lỗ trong khi P0.3 vẫn +2,6 %). Lỗi thiết kế t* EX-POST thuộc prereg (MASTER), không phải claw.
- Khuyến nghị: **KHÔNG coi là GO mạnh**. Nếu đi P1, ERRATA chỉ nên giữ biến thể NHÂN QUẢ kiểu ngưỡng φ·q_t (R φ=0,5 là ứng viên duy nhất còn tỉ số ≥0,5 khi nhân quả; phải chốt φ TRƯỚC, không quét), loại bỏ "vào phút đầu đợt"; và thêm vào cửa P1 điều kiện riêng cho 2022 (không năm nào âm thêm đã có) + đo chen lệnh nền vì R vẫn ~116 đợt/năm × 5 chân. Nếu muốn bằng chứng trước khi tốn Java: một P0.5 pre-reg chỉ trên R (φ cố định 0,5) với bootstrap cụm NGÀY (đợt cùng ngày tương quan) và tách 2022 — chi phí thấp, dùng lại engine/cache hiện có.
- Dọn: `~/claude_master/w3/swave/tmp/ohlc` (1,5 GB) khi MASTER không cần chạy lại.

## Tái lập
```
cd ~/claude_master/w3/swave/audit
python3 a1_v1.py          # muc 1,3(V2 bac cau),5(P0.4),6 -> a1_v1.json, a1_wave_class.parquet, a1_p04_pd.parquet
python3 a1_targets.py     # target doc lap TSTAR/F/R/P03X -> a1_targets.parquet/json
flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 python3 a1_engine.py   # -> a1_engine_legs.parquet
python3 a1_agg.py; python3 a1_period_ci.py   # -> a1_agg.json, a1_period_ci.json
python3 a1_d15.py         # D15/dot doc lap + quy uoc ts -> a1_d15.json (RSS dinh ~8 GB do pivot categorical)
```
