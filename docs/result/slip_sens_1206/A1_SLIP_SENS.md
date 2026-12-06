# A1 SLIP_SENS_1206 — audit độc lập — 06/12/2026

- Đối tượng: `docs/result/slip_sens_1206/SLIP_SENS.md|json` + `research/slip_sens_1206/slip_sens.py` @ 92477dd0; prereg `docs/prereg/PREREG_SLIP_SENS_1206.md` @ 03359303 (sha256 7d122ed0… — đã kiểm khớp).
- Cách làm: viết code riêng `research/slip_sens_1206/a1/a1_slip.py` TRƯỚC khi đọc `slip_sens.py` (chỉ dùng thư viện được phép: `score_wt` nguồn giá/DevState/legs_dev + `gvz_mtm` `use_fix_midnight(True)`); tự phân nhóm leg, tự parse đợt D15 từ sim.out `wtp-a-<seed>`, tự tính equity ngày, CAGR/maxDD/Calmar, Calmar kỳ, tỉ lệ lãi ngày sập, C2 hằng số + bootstrap (seed RNG **771206**, khác 20261206). Sau đó `a1_compare.py` đối chiếu 401 cặp số. Kết quả máy: `docs/result/slip_sens_1206/A1_SLIP_SENS.json`.
- VALIDATION: chỉ leg start < 2024-07-01 +07 (`legs_dev`), dòng sim.out lọc `< 20240701` trước khi giữ, giá ≥ C cắt trước MTM; không in dòng dữ liệu nào, chỉ số tổng hợp.

## Verdict A1: **PASS-WITH-MINOR** — kết luận "EDGE CÒN" ĐỨNG

## Bảng số A1 vs tác giả (trung vị 8 seed)
| chỉ số | A1 | tác giả | khớp |
|---|---|---|---|
| Calmar S0 / S1 / S2 / S3 | 2,2242 / 1,9563 / 1,7824 / 1,3617 | 2,224 / 1,956 / 1,782 / 1,362 | ✔ (rel ≤ 1,6e-14 từng seed) |
| CAGR % S0 / S1 / S2 / S3 | 38,20 / 35,14 / 32,78 / 26,87 | 38,2 / 35,1 / 32,8 / 26,9 | ✔ |
| maxDD % S0 / S1 / S2 / S3 | −17,17 / −17,95 / −18,37 / −19,67 | −17,2 / −18,0 / −18,4 / −19,7 | ✔ |
| S2/S0 (ngưỡng 0,75; ngưỡng tuyệt đối 1,6682) | 0,8014 | 0,80 (1,668) | ✔ ⇒ (1) ĐẠT |
| seed S3 CAGR > 0 | 8/8 (min 24,58 %) | 8/8 | ✔ ⇒ (2) ĐẠT |
| leg BIG_DOWN / trong sập / ngoài sập (med) | 152 / 1 837 / 427,5 | 152 / 1 837 / 428 | ✔ (428 = làm tròn 427,5; từng seed khớp đúng) |
| số đợt D15 DEV | 1 309, giống hệt 8 seed, 0 đợt thiếu END, 0 chồng lấn | 1 309 | ✔ |
| cờ `active=` WTAPER_LEG0 vs luật [start,end) | 1,0000 cả 8 seed ([s,e] 0,992–0,994; (s,e] 0,93–0,95) | 1,0000 | ✔ |
| Calmar kỳ S0 2021H2/2022/2023/2024H1 | 6,105 / 0,654 / 22,325 / 6,033 | như A1 | ✔ |
| tỉ lệ lãi ngày sập S0/S1/S2/S3 | 0,677 / 0,638 / 0,603 / 0,486 | như A1 | ✔ |
| chi phí thêm (med, USD) S1/S2/S3 | 5 995 / 10 453 / 20 905 | như A1 | ✔ |
| C2 S2 hằng số | 0 ngày/năm | 0 | ✔ |
| C2 S3 hằng số — luật "chỉ xét lúc mở leg > 250 bps" | 15 ngày = 5,00/năm, 15 cửa sổ (8 seed) | 5,00/năm | ✔ |
| C2 S3 hằng số — luật NGUYÊN VĂN prereg ("mở một leg nào đó") | 18–19 ngày = **6,00/năm** (med), 14 cửa sổ | — | ✘ xem m1 |
| bootstrap C2 (8 000 giá trị) luật tác giả | med 5,33 · p90 6,67 | med 5,33 · p90 6,67 | ✔ (trong ±1) |
| bootstrap C2 luật nguyên văn | med 6,00 · p90 7,67 | — | lệch +0,67 / +0,97 (vẫn trong ±1) |

Sanity S0 vs `WT_SCORE.json` (variants.TA.seeds *_base: Calmar/CAGR/maxDD): rel max **5,5e-7** (≤ 1e-3) ⇒ ĐẠT; md5 printDone 8 seed = md5 trong `WT_SCORE_scorewt_raw.json` runs.

## Kiểm theo brief
- Đúng 8 seed nền OFF `tsx-x14-{a1,s7,s13,s21,s99,s123,s777,s2024}` (= base WAVE_TAPER, md5 khớp). ✔
- Chỉ leg start < 2024-07-01 +07 (2 305–2 458 leg/seed; mở qua C: te = C, pnl = 0). ✔
- notional_vào = `quantity × entry` printDone (median notional/margin = 1,000; không phải cột `volume`). ✔
- Chi phí trừ MỘT lần mỗi dòng printDone (0 dòng trùng sym/start/entry/quantity; DCA_LEVEL1 22–37 leg/seed là dòng riêng, tính đúng 1 lần như prereg "mỗi leg kể cả DCA"); trừ tại phút mở (m0 ≤ m), giữ vĩnh viễn. ✔
- Đợt D15 = output SwavePolicy (ERRATA2), luật [start, end) khớp cờ 100 %. ✔

## Bất thường / MINOR
- **m1 (C2 — không ảnh hưởng verdict, C2 chỉ mô tả):** `slip_sens.py::c2_count` chỉ xét tại thời điểm mở leg có trượt > 250 bps (`T = m0[slip > C2_BPS]`), còn prereg viết "tại thời điểm mở **một leg nào đó**". Luật nguyên văn thêm các ngày mà leg thường mở trong 24 h sau 3 leg xấu ⇒ S3 6,0 ngày/năm (thay 5,0), bootstrap med 6,0 / p90 7,7 (thay 5,3 / 6,7). Luật tác giả sát với thời điểm latch thực sự bật hơn; đề nghị ghi ERRATA/ghi chú, báo cả hai con số.
- **m2 (đã công bố trong SLIP_SENS.md):** `WT_SCORE.json` không lưu Calmar kỳ nền ⇒ tác giả đổi nguồn đối chiếu kỳ sang `~/claude_master/w3/mtm_fix_1206/rs_wt_v2.json`. A1 xác nhận độc lập: Calmar kỳ S0 của A1 = tác giả; so với `WT_SCORE_scorewt_raw.json` (thước v1) lệch tới 18 % ở kỳ 2023/2024H1 đúng như tác giả giải thích (lỗi chân 00:00 UTC), Calmar toàn kỳ v1 = v2.

## Lưu ý rủi ro (mô tả, không phải cửa)
- Biên quy tắc (1) mỏng: S2/S0 = 0,80 so với ngưỡng 0,75. Nội suy tuyến tính S2 (×1) → S3 (×2, tỉ số 0,61) cho điểm hoà ≈ **×1,27 trượt S2**: trượt live thực chỉ cần xấu hơn ~27 % so với 62 fill đo được là quy tắc (1) trượt.
- Trung bình BIG_DOWN 127 bps do đuôi kéo (median 43, 2/8 fill > 250); n = 62 fill / 2 ngày, 1 cú sập.
- Bậc 1 bỏ trượt phía thoát (chưa đo live) và phản hồi lên size/stop/DCA (giới hạn đã ghi trong prereg).

## Tái lập
`cd ~/claude_master/vz_e1_wt && python3 -W ignore research/slip_sens_1206/a1/a1_slip.py --workers 3` (~70 s) rồi `python3 research/slip_sens_1206/a1/a1_compare.py`.
