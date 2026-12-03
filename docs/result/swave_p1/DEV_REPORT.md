# DEV_REPORT — SMALL_WAVE P1 (Java SIM_SW_ADMIT / SIM_SW_FIRST_ONLY) — 03/12/2026 ~20:40 +07

Đặc tả: `docs/prereg/PREREG_SMALL_WAVE_1203_ERRATA2.md` (vz_e1_wt d751142a) §1–3; lựa chọn + chỗ mơ hồ: `CHOICES_DEV.md` (cùng thư mục).
Không đọc/in PnL biến thể; mọi số smoke chỉ là số đếm trong DEV (< 2024-07-01).

## 1. Code
- Commit nền: `a8690d46` (`feat/ts-mkt-ext`, = jar `sim-jar-tsx` cc0f9d11 của run nền `tsx-x14-*`).
- Worktree `~/src_wt_swave`, branch `research/swave-p1`; HEAD `265458b6`; `git status` sạch (config.properties STUB bằng skip-worktree, PrivateConfig STUB gitignored).
  - `fa01d65b` feat(sim): SMALL_WAVE P1 — 2 cờ, mặc định TẮT.
  - `265458b6` chore(sec): token Telegram hardcode → env (xem §6).
- Diff `a8690d46..HEAD`: 14 file, +1 155 / −4.
  | file | dòng | nội dung |
  |---|---|---|
  | `research/swave/SwaveD15.java` (mới) | +103 | D15 = trung vị close[t]/close[t−15]−1, loại STABLE/INDEX theo P0 |
  | `research/swave/SwaveWaveState.java` (mới) | +174 | ngưỡng q0,005/90d theo giờ (lower, ≥100 mẫu, warm-up 7d), sàn −1 %, đợt 15′, TAIL 60′ |
  | `research/swave/SwavePolicy.java` (mới) | +150 | V-A (1 lần/đợt, cửa PASS [đầu−15′, t], φ 0,5, top-5, sổ đầy không đánh dấu) + V-B (khoá/mở khoá) |
  | `SimulatorMarketLevelTicker1MStopLoss.java` | +166/−1 | khởi tạo khi có cờ; đầu phút cập nhật D15/đợt/mở khoá; ghi ứng viên + phút PASS tại gate; chặn PASS sau gate khi khoá; admit V-A cuối phút (overload `createOrder(..., swAdmit)` bỏ gate); log SLF4J `SWAVE_*` + `[SWAVE]` tổng kết |
  | `Configs.java` | +8 | `SIM_SW_ADMIT`, `SIM_SW_FIRST_ONLY` (đọc qua `Cfg.get`, cùng chỗ `SIM_LOSER_TS_EXT_*`) |
  | `GateRollingRatio.java` | +12 | `ratioOf()` / `currentQ()` chỉ đọc (không nạp buffer) |
  | `OrderTargetInfoTest.java` | +2 | field `swAdmitLeg` |
  | `TraceOrderDone.java` | +2/−1 | cột level in `SMALLWAVE` cho chân V-A (còn lại `append(Object)` y cũ) |
  | `Utils.java`, `P2PTelegramNotifier.java` | +2/−2 | token → env |
  | 4 file test | +536 | xem §2 |
- Cờ TẮT ⇒ `swPol == null` ⇒ không nhánh SWAVE nào chạy (chứng minh bằng PARITY §4).

## 2. Unit test (`mvn -o test`, 53/53 PASS, 0 fail; `state/unit_tests.txt`)
- `SwaveD15Test` (5): luật loại STABLE/INDEX; trung vị lẻ/chẵn; cần close t−15; phút trống làm gãy lag; **nhân quả**: close tương lai ×0,3 không đổi D15 tại mọi t ≤ tc.
- `SwaveWaveStateTest` (6): không hot khi chưa đủ 7 ngày; sàn −1 %; gom đợt (lặng 14′ cùng đợt, 15′ kết thúc, E = hot cuối + 15′), TAIL 60′; tick thiếu tính theo đồng hồ; **nhân quả**: chèn cực trị ±0,9 vào tương lai ⇒ hot/active/waveId/ngưỡng trước tc không đổi; pipeline D15+đợt nhân quả.
- `SwavePolicyTest` (8): V-A 1 lần/đợt; PASS tại đầu−15′ chặn, đầu−16′ không chặn, PASS trong đợt chặn; sổ đầy không đánh dấu (thử lại), 0 chân lý do khác đánh dấu; V-B khoá 60′ ngoài đợt, mở khoá đúng t0+60′, khoá lại ở phút PASS mở chân; khoá giữ qua đợt + TAIL (mở đúng E+60′); **BIG_DOWN / DCA_LEVEL1 / DCA-signal / leg SMALLWAVE không bị chặn**; cờ tắt không chặn/không admit.
- `SwaveLockBufferTest` (3): **phút PASS bị khoá vẫn nạp r** (buffer +3/phút, pass đếm đủ) theo đúng thứ tự simulator (gate trước, chặn sau); `ratioOf/currentQ` không đổi buffer và r/q ≥ 1 ⇔ PASS (20 000 mẫu); cờ mặc định false.
- 31 test cũ cùng gói gate (GateRollingRatio, GateQuotaSkipFull, EntryGate, GateRatioPersist, LiveGateRollingRatio) vẫn PASS.

## 3. Jar
- `~/src_wt_swave/target/binance-java-sdk-1.2.4.jar` build từ HEAD sạch 265458b6 (PrivateConfig STUB, chuỗi rỗng): **md5 `480c9ea0c9c3c1c58ea33ec1e9cbf8b9`**, sha256 `4aa1f8ad838e49fc34c60c8eafc55dee8b08424d43efa590f8900eeec014d5f9`.
- `research/nup3/jar_sec_check.py`: **ok=true** (PrivateConfig 0 chuỗi lạ, 0 lớp com/binance có run 64 alnum). Regex Telegram `\d{8,10}:[A-Za-z0-9_-]{35}`: **0 lớp** (jar cũ cc0f9d11 có 2 — xem §6). Không có config.properties trong jar. (`state/jar_sec_check.json`, `state/jar_extra_check.json`)
- Dataset Kaggle `chuyendinh/sim-jar-swave-p1` **PRIVATE** (sim.jar + prof_r4_kg0_k16_f015_g155.properties md5 0e0caef0 = bản tsx), `state/jar_ds.json`.

## 4. PARITY (OFF, seed a1) — **ĐẠT**
- Kernel `swp1-off-a1` = run.py gốc `tsx-x14-a1` + overlay ho5 (snapshot mapper/funding, cổng 3222 đóng) + jar mới + X14FUND (bundle rút gọn 11-27 thiếu funding.bin ⇒ dựng lại trong kernel, md5 8e57d900 == manifest).
- printDone `swp1-off-a1` md5 **dc62609b6d7169093c001f2ce0d198ed**, 3 532 dòng == `tsx-x14-a1` md5 **dc62609b6d7169093c001f2ce0d198ed**, 3 532 dòng (byte-identical). mapper 863, jar sha đúng, overlay sha đúng. `state/PARITY_OK_A1.json`.
- ⇒ dùng lại 8 run nền `tsx-x14-*`, không cần chạy lại nền.

## 5. SMOKE (seed a1, chỉ số đếm DEV) — **ĐẠT cả 2**
| | VA (`swp1-smk-va-a1`) | VB (`swp1-smk-vb-a1`) |
|---|---|---|
| log `[SWAVE] BAT` + dòng tổng kết | có | có |
| đợt D15 bắt đầu (DEV) | 1 309 | 1 309 |
| sự kiện admit / đợt được đánh dấu | 703 / 703 (mỗi đợt 1 lần; 499 ngay phút đầu đợt) | 0 |
| chân `level=SMALLWAVE` (printDone, DEV) | **3 275** | 0 |
| số lần khoá / mở khoá (DEV) | 0 | 34 / 34 (33 khoá có t0 trong đợt; thời lượng trung vị 110′, max 702′) |
| **phút PASS bị khoá** (DEV) | 0 | **451** (5 817 lượt ứng viên PASS bị chặn) |
| exception bị nuốt | 0 | 0 |
`state/SMOKE_swp1-smk-{va,vb}-a1.json`. Thời gian sim/kernel ≈ 2 070–2 120 s (+~35 s dựng funding).

## 6. Bảo mật — cần owner xử lý
Token bot Telegram THẬT-dạng nằm hardcode trong source nền a8690d46 (`utils/Utils.java:125`, `client/P2PTelegramNotifier.java:30`), trong lịch sử git và trong jar sim cũ đã upload (ít nhất `sim-jar-tsx` cc0f9d11, private). Đã gỡ khỏi jar mới (commit 265458b6, env `TELEGRAM_BOT_TOKEN`); không in token. **Khuyến nghị owner thu hồi/đổi token qua BotFather.** Ngoài ra 6 lớp probe/test có chuỗi host 103.157 hardcode (không phải secret, có từ trước).

## 7. Lưới 24 run (VA/VB/VAB × 8 seed) — SẴN SÀNG, CHƯA CHẠY (chờ A1)
```bash
export PATH=$HOME/.local/bin:$PATH; cd ~/claude_master/w3/swave_p1
D=~/claude_master/vz_e1_wt/research/swave_p1/swave_driver.py
# MASTER ghi sau khi A1 PASS code:  echo '{"by":"MASTER","audit":"<file A1>"}' > state/A1_CODE_PASS.json
python3 $D grid            # in kế hoạch / trạng thái 24 ô
python3 $D grid --go       # tải ô COMPLETE + push tới khi 3 kernel swp1 đang chạy; gọi lại mỗi ~45′ tới 24/24 fetched
python3 score_p1.py --var VA=swp1-va VB=swp1-vb VAB=swp1-vab     # chấm DEV (CHỈ khi MASTER cho phép)
```
- Driver chặn push lưới nếu thiếu `state/PARITY_OK_A1.json` hoặc `state/A1_CODE_PASS.json`, nếu driver/score chưa commit, hoặc đã có 3 kernel swp1 đang chạy. Fetch chọn lọc (không funding.bin/x14_ds).
- Ước lượng Kaggle: ~45′/kernel (2 100 s sim + dựng funding + hàng đợi) × 24 / 3 song song ≈ **8 đợt ≈ 6–6,5 giờ**. (Tuỳ chọn tiết kiệm 2 run: ô VA/VB a1 trùng cấu hình smoke — driver hiện KHÔNG tái dùng, chạy đủ 24 cho sạch.)

## 8. Script chấm `~/claude_master/w3/swave_p1/score_p1.py` (symlink → vz_e1_wt `research/swave_p1/score_p1.py`)
- Theo ERRATA2 §4 + ERRATA1 §4: cắt DEV start < 2024-07-01 +07 (chân mở qua C: te = C, pnl = 0; giá ≥ C lọc trước MTM), gvz_mtm `missing = 0` (assert), Calmar MTM, 4 cửa, bootstrap 2 000 seed 20261203 trên 8 hiệu ghép cặp, Holm 3 (0,033/0,05/0,10), báo chân SMALLWAVE / phút khoá / chân nền mất-thêm / vốn dùng / admit gặp sổ đầy.
- `~/vz_e1/raw` (kline Vision của gvz_mtm) đã bị xoá ⇒ nguồn giá đổi sang `gvz/k2021` + `res1109/r1_s1/kl`; kiểm: dd_year 2021/2022/2023 của 8 run nền **trùng tuyệt đối** `tsx/mtm_vision.json` (max |Δ| = 0).
- **Selftest nền vs chính nó (8 seed): Δ = 0 mọi chỉ số, 0 chân nền mất/thêm, cửa = KHÔNG PASS như kỳ vọng** (`score_selftest/SCORE_P1.json`). Chưa chạy trên biến thể.

## 9. [MO] (chi tiết `CHOICES_DEV.md`)
1. V-B theo chữ ERRATA2 áp cả phút PASS ngoài đợt (60′ khoá) — ERRATA1 chỉ nói trong đợt; smoke a1: 33/34 khoá nằm trong đợt. **MASTER xác nhận.**
2. TAIL = [E, E+60′) với E = hot cuối + 15′ (đọc chữ "60 phút sau khi đợt kết thúc").
3. Warm-up 7 ngày tính từ phút đầu sim; vũ trụ D15 = ticker của sim; phân vị kiểu lower như P0.
4. Admit đánh dấu khi ≥ 1 chân; toàn sổ đầy ⇒ không đánh dấu; 0 chân lý do khác ⇒ đánh dấu (bảo thủ).
5. Chân SMALLWAVE giữ PREDICT_SYMBOL_TRADE bên trong (thoát/DCA/sizing y PASS), chỉ đổi nhãn printDone.
6. Quan sát: V-A 703 đợt DEV (~234/năm) vs "R" A1_SW0 294 đợt — khác biệt có giải thích (07–11/2021, nhân quả không loại đợt có PASS về sau) nhưng A1 nên đối chiếu.

## 10. Đường dẫn
- Code: `~/src_wt_swave` (research/swave-p1 @ 265458b6); driver/score: `~/claude_master/vz_e1_wt/research/swave_p1/` (commit 7ac3e2d8, a4be5906).
- Trạng thái: `~/claude_master/w3/swave_p1/state/` (jar_ds, PARITY_OK_A1, SMOKE_*, pushed/, unit_tests, jar checks); kernel: `kern/`; output: `~/kaggle_sim/out/swp1-*`.
