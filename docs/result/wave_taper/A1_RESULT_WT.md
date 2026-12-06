# A1_RESULT — WAVE_TAPER (chấm DEV) — auditor độc lập, 06/12/2026

**Kết luận A1: PASS-WITH-MINOR cho verdict "không biến thể nào đạt ⇒ ĐÓNG".** Số log `score_wt.py` lệch ở TA/TB do một lỗi MTM (chân kết thúc đúng 00:00 UTC), đã định vị và chứng minh; verdict không đổi. Số đúng: `WT_SCORE.md` / `WT_SCORE.json` (bản A1). Bản gốc của score_wt: `WT_SCORE_scorewt_raw.json`.

## Phạm vi và cách làm
- Đọc prereg d3267296 + ERRATA1 be9ef6fd. Tự viết `a1_recompute.py` (logging, không print, không import code chấm): đọc printDone 32 run (`~/kaggle_sim/out/{tsx-x14,wtp-a,wtp-b,wtp-c}-<seed>`), lọc start < 2024-07-01 +07 trước khi giữ dòng, chân qua C: te = C, pnl = 0; equity = 35 000 + Σpnl(te ≤ m) + Σ q·(close1m − entry) chân mở (start ≤ m < te); giá k2021/res1109 kl + fill_kl v3, lọc ts < C trước MTM (ts lớn nhất dùng 2024-06-30 16:59 UTC).
- Chỉ đọc code chấm SAU khi tự tính xong, để tìm nguyên nhân lệch.
- Neo độc lập: ret_mtm quý của nền tái lập `quarterly_x14_by_seed.csv` 96/96 quý, lệch tối đa 1,25e-5 pp.

## Kết quả (quy ước score_p1: cuối ngày UTC)
| | TA | TB | TC |
|---|---|---|---|
| (a) n_pos / CI90 / p / Holm | 6/8 · [+0,105; +0,335] · 0,0005 · đạt ⇒ **TRƯỢT** (n_pos) | 6/8 · [−0,040; +0,090] · 0,226 · trượt ⇒ **TRƯỢT** | 2/8 · [−0,106; +0,053] · 0,738 · trượt ⇒ **TRƯỢT** |
| (b) ΔmaxDD trung vị | +2,824 pp ĐẠT | +1,861 pp ĐẠT | +0,404 pp ĐẠT |
| (c) gc_med_seed_ratio | 0,903 ĐẠT | 0,897 ĐẠT | 0,939 ĐẠT |
| (d) kỳ dương | 1/4 TRƯỢT | 1/4 TRƯỢT | 1/4 TRƯỢT |
| PASS | KHÔNG | KHÔNG | KHÔNG |

TA ΔCalmar kỳ (trung vị; số seed > 0): 2021H2 −0,662 (0/8) · **2022 +0,556 (8/8)** · 2023 −3,644 (0/8) · 2024H1 −1,099 (3/8) — lãi dồn vào 2022.

## Kiểm tra theo brief
1. **Cửa (c):** ERRATA1 binding = trung vị tỉ số ghép cặp. `score_wt.py` tính cờ `gc` bằng **tỉ số các trung vị** (`med_cv ≥ 0,75·med_cb`, dòng log "34.68/38.20") — lệch chữ ERRATA1 (MINOR). JSON có `gc_med_seed_ratio` đúng (0,9031/0,8971/0,9388 = A1). Cả hai cách đều ĐẠT ⇒ không đổi verdict.
2. **4 kỳ:** 2021H2/2022/2023/2024H1 theo mốc năm +07, đúng prereg. Định nghĩa Calmar_kỳ không có trong prereg; A1 dùng CAGR_kỳ năm hoá theo số ngày / |maxDD ngày trong kỳ, đỉnh từ equity đầu kỳ (trùng cách score_wt). Dấu trung vị các kỳ không đổi giữa log, A1 (UTC) và A1 (+07).
3. **Không dùng dữ liệu ≥ 2024-07-01:** chân lọc start < C; 8/6/5/6/6/6/5/5 chân qua C mỗi seed cắt te = C, pnl = 0 (khớp log 32/32 run); giá lọc ts < C (max 2024-06-30 16:59 UTC). score_wt làm tương tự (đọc code: `legs_dev`, `month_close_cut`).
4. **24/24 ô:** result.ok, equity_start 35 000, date_first 20210701, jar_sha256 da1bc1e7… (= jar md5 79b4bd1881c724774e76a65b1e2a14b9 theo `state/jar_ds.json`; file `ds_sim-jar-wave-taper/sim.jar` md5 79b4bd18… đo lại), pushed `jar_md5` 79b4bd18 + `jar_ok` true, cờ SIM_WAVE_TAPER đúng A/B/C, mọi override khác trùng nền cùng seed, smoke=false. Parity OFF: printDone `wtp-off-a1` = `tsx-x14-a1` md5 dc62609b (đo lại).

## Bất thường
- **[MAJOR-thước, không đổi verdict] Lỗi MTM 00:00 UTC** trong `gvz_mtm._work_vision` (và `reset_rule_score._work` gốc): chân có te đúng 00:00 UTC bị loại khỏi equity cả ngày D (`sub` lọc `m1 > base`, prefix lọc `te_day < D`). 72–82 chân DEV/run. Mô phỏng lỗi trong code A1 tái lập WT_SCORE gốc tới ≤ 7,6e-5. Ảnh hưởng: maxDD ngày toàn kỳ `wtp-a-s99` (−13,699 vs −13,317), maxDD kỳ 2023/2024H1 nhiều ô, CI90/p TA/TB. Thước này dùng chung (score_p1, …) ⇒ đề nghị MASTER đánh giá phạm vi cho kết quả cũ dựa trên maxDD MTM ngày.
- **[MINOR] Cửa (c) in sẵn dùng tỉ số trung vị** thay vì gc_med_seed_ratio (ERRATA1) — xem trên.
- **[Mô tả] Cửa (a) của TA nhạy giờ chốt ngày:** chốt 23:59 +07 ⇒ TA 8/8, CI90 [+0,152; +0,505] (đạt (a)); chốt cuối ngày UTC (binding) ⇒ 6/8. Không đổi verdict vì (d) 1/4 ở mọi cách.
- **[Mô tả] java_rc = 1** ở mọi run (cả nền), result.ok = true — quy ước sẵn có, không xử lý.
- **[Mô tả] Giá phút tại start vs entry:** 672/77 099 chân (0,9 %) lệch > 5 % — không ảnh hưởng MTM (unrealized tính theo entry; ret quý nền khớp neo).
- **[Governance — A1 tự báo]** Lần dò định dạng đầu tiên, bộ lọc của A1 bắt ngày dạng `YYYY-MM-DD` nhưng sót dạng `YYYYMMDD` của cột `end` ⇒ đã hiện 4 dòng printDone `wtp-a-a1` (start 2024-06-18, end 2024-07-09: sym/entry/giá thoát/pnl của 4 chân đóng trong VALIDATION). Không dùng vào tính toán; sau đó chỉ đọc qua bộ lọc start < C. Ngoài ra khi in `result.json` đã hiện danh sách cấu hình `SIM_LOSER_TS_EXT_DAYS` (ngày cờ X14 tới 2025, là input cấu hình, không phải kết quả).

## Tệp
- Script: `research/wave_taper/a1/a1_recompute.py` (tính lại), `a1_bugemu.py` (mô phỏng lỗi), `a1_write.py` (sinh WT_SCORE.json/bảng).
- Kết quả: `docs/result/wave_taper/WT_SCORE.md`, `WT_SCORE.json` (A1), `WT_SCORE_scorewt_raw.json` (score_wt gốc), file này.
- Không tune, không đề xuất biến thể, không chạy sim, không push Kaggle, không đụng 242.
