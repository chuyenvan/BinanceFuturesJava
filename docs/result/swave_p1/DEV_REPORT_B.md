# DEV_REPORT_B — SMALL_WAVE P1: sửa V-B theo ERRATA3 §1 (blocked_held) + trạng thái 8 run VA — 04/12/2026 06:25 +07

Đặc tả: `docs/prereg/PREREG_SMALL_WAVE_1203_ERRATA3.md` (94cebdb3). Không đọc/in PnL; mọi số dưới đây là số đếm.

## 1. Code (jar B)
- `~/src_wt_swave` branch `research/swave-p1`: 265458b6 (jar A, ô VA) → **3b7e9e07** (jar B, ô VB/VAB); `git status` sạch.
- Diff `265458b6..3b7e9e07`: 3 file, +160/−3.
  | file | dòng | nội dung |
  |---|---|---|
  | `research/swave/SwavePolicy.java` | +22/−2 | tập `blockedHeld`; `blockPassLeg(..., sym)` thêm coin bị chặn khi khoá; xoá rỗng khi mở khoá; `isBlockedHeld`, đếm `blockedHeldSkips`; dòng `[SWAVE]` thêm `blockedHeldSkips` |
  | `SimulatorMarketLevelTicker1MStopLoss.java` | +7/−1 | vòng selector: coin `blockedHeld` bị bỏ qua (không gọi gate ⇒ không nạp r, không là ứng viên V-A), như coin đang giữ; truyền `symbolId` vào `blockPassLeg` |
  | `SwaveBlockedHeldTest.java` (mới) | +131 | 3 test |
- **Đường V-A không đổi**: `blockedHeld` chỉ được thêm khi V-B khoá (`firstOnlyOn`), nên khi V-B tắt tập luôn rỗng và nhánh mới không chạy. Khác biệt duy nhất ngoài V-B: dòng log tổng kết `[SWAVE]` có thêm `blockedHeldSkips=0`. BIG_DOWN / DCA không bị ảnh hưởng (vẫn theo `symbolLocked` = coin thật sự đang giữ).

## 2. Test — 56/56 PASS (`mvn -o test`, 10 lớp)
- `SwaveBlockedHeldTest` (mới, 3 test):
  - Coin PASS bị khoá ra khỏi pool, buffer r đứng yên ở các phút sau; hết khoá thì tập xoá rỗng, coin quay lại pool và lại nạp r.
  - Chỉ chân PREDICT bị chặn mới vào tập (không có BIG_DOWN / DCA / DCA-signal / SMALLWAVE / bản 3 tham số).
  - Khi V-B tắt, tập luôn rỗng.
- 53 test cũ vẫn xanh.

## 3. Jar B
- md5 **2bd5364941120288d554056066b6bbd3**, sha256 467d9086…c60c4.
- `jar_sec_check` ok=true (`state/jar_sec_check_b.json`); regex token Telegram 0 lớp; không có config.properties trong jar.
- Dataset RIÊNG, PRIVATE: `chuyendinh/sim-jar-swave-p1b` (`state/jar_ds_b.json`). Jar A `sim-jar-swave-p1` không bị đụng.

## 4. PARITY OFF a1 (jar B) — ĐẠT
`swp1b-off-a1` md5 **dc62609b6d7169093c001f2ce0d198ed**, 3 532 dòng == `tsx-x14-a1` (`state/PARITY_OK_A1_B.json`).

## 5. SMOKE VB a1 (jar B, `swp1b-smk-vb-a1`) — ĐẠT (chỉ đếm)
| chỉ số | jar B (ERRATA3) | jar A (ERRATA2) | nền tsx-x14-a1 |
|---|---|---|---|
| gate PASS (ứng viên) toàn run, `[GATE-RATIO]` | **3 490** | 8 086 | 3 220 |
| quý có PASS = 0 trong khi nền > 0 | **không có** | 2022Q1, 2025Q2 | — |
| phút PASS (`[SWAVE]` passMinutes, toàn run) | 616 | 768 | — |
| số lần khoá DEV / toàn run | 159 / 221 | 34 / 57 | — |
| phút PASS bị khoá DEV / toàn run | 263 / 395 | 451 / 711 | — |
| lượt ứng viên PASS bị chặn DEV | 1 308 | 5 817 | — |
| blockedHeldSkips (toàn run) | 172 916 | — | — |
| chân SMALLWAVE | 0 | 0 | — |
| exception bị nuốt | 0 | 0 | — |
- Gate PASS theo quý, jar B / nền: 2021Q3 381/383 · 2021Q4 200/182 · 2022Q1 117/103 · 2022Q2 337/261 · 2022Q3 62/71 · 2022Q4 221/112 · 2023Q1 143/159 · 2023Q2 176/179 · 2023Q3 104/106 · 2023Q4 294/262 · 2024Q1 247/228 · 2024Q2 185/176 · 2024Q3 128/123 · 2024Q4 239/234 · 2025Q1 224/234 · 2025Q2 32/36 · 2025Q3 74/74 · 2025Q4 326/297.
- Kết luận: q_t không còn bị đẩy lên. Tổng PASS gấp 1,08 lần nền (jar A gấp 2,5 lần); quý lệch nhiều nhất là 2022Q4 (221/112) và 2022Q2 (337/261). Theo ERRATA3 §1, đây là động học hợp lệ, vì khoá làm ít chân mở hơn, nên ít coin bị giữ hơn và pool rộng hơn.
- `state/SMOKE_swp1b-smk-vb-a1.json`.

## 6. Ô VA (8 run, jar A 480c9ea0) — XONG kỹ thuật, CHƯA chấm
| tag | ok | dòng printDone | mapper | jar_ok | x14fund md5 | date_last |
|---|---|---|---|---|---|---|
| swp1-va-a1 | true | 8 629 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s7 | true | 8 393 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s13 | true | 8 421 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s21 | true | 8 333 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s99 | true | 8 305 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s123 | true | 8 317 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s777 | true | 8 251 | 863 | true | 8e57d900 | 20251230 |
| swp1-va-s2024 | true | 8 413 | 863 | true | 8e57d900 | 20251230 |
- Cả 8 run: overlay ho5 đủ, có dòng SMALLWAVE, có sim.out. java_rc = 1 (bình thường: sim tự gọi `System.exit(1)`). Output đã lọc nằm ở `~/kaggle_sim/out/swp1-va-*`.

## 7. Script chấm (score_p1.py d19d8852) — sẵn sàng, CHƯA chạy trên biến thể
- Calmar chính = MTM theo NGÀY; DD theo phút chỉ báo phụ.
- M7 tái lập nền 2024Q1/Q2 (dd_q, ret_mtm, Calmar quý) và ret 2024H1: khớp `quarterly_x14_by_seed.csv` ở 8/8 seed, lệch = 0. Selftest nền vs nền: Δ = 0.

## 8. Chưa làm (chờ MASTER)
- Ô VB/VAB (jar B) **bị chặn**: cần `state/A1_CODE_PASS*.json` có `cells` chứa VB/VAB và `jar_md5` = 2bd53649…
- Cần A1 kiểm diff 3b7e9e07.
- Chưa chạy `score_p1.py` trên biến thể.
