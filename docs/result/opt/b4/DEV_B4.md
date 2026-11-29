# DEV_B4 (29/11/2026) - driver + test cho PREREG_B4_1129 (commit 609921f4)

Files (CHUA commit - MASTER commit; push bi chan boi git_guard cho toi khi ca hai file sach trong git):
- research/r1_s1/b4_driver.py   sha256 2a07f0e65df8d77c24197d7d32ff1e6b1fccbe3157bc31edf84fe3447e44f45c (1578 dong)
- research/r1_s1/test_b4_driver.py sha256 dc4e979a345f92c459ebf66fcd4ab69bfb01c9d2455e06ecb91b29e37cca12ac (491 dong)
- DIFF_B4_vs_F2B.txt = diff f2b_driver.py b4_driver.py (728 dong; 174 dong bo, 422 dong them).
Tao bang ban sao f2b_driver.py + patch co assert (moi chuoi thay dung 1 lan). f2b_driver.py KHONG doi.
Test: `python3 -m unittest test_b4_driver` -> 31 test OK (khong mang; Kaggle gia lap; state/out tam).

## Khoa (nguon a8690d46, doc bang git show)
| Khoa | O | Nguon |
|---|---|---|
| SIM_RATE_PROFIT_STOP_MARKET=0.15 | T15G2, T15G2D10J | Configs.java:936 (override), :181 (mac dinh 0.03); cong arm SIM:1096-1103; profile goc 0.07 (r4 profile dong 40) |
| SIM_TS_MAX_GAP=0.02, SIM_TS_MAX_GAP_WEAK=0.02 | T15G2, T15G2D10J (drop + add, r1-a3 dang 0.03) | Configs.java:912-913; trailFromCap TradeUtils.java:52-58 (buoc 0.005 cung) |
| DCA_GRID_LEVELS=-0.10,-0.50,-0.75,-0.90 | D10J, T15G2D10J | Configs.java:208-209; DcaUtils.java:32-43 |
| DCA_GRID_WEIGHTS=1,1,1,1,1 | D10J, T15G2D10J | Configs.java:210-211, :273-274 |
| DCA_GRID_SCALE=--dca-scale (7.5 / 9.375) | D10J, T15G2D10J | Configs.java:287-288; DcaUtils.java:62-63 (FIX_B2: w x SCALE, nguoc lai (w/sum) x SCALE); managerBudget TradeUtils.java:125-143 |
| (doc, khong dat) SIM_FIX_B2 | - | Configs.java:665 FIX_B2 = SIM_FIX_B2 != "false" (mac dinh true) |
| (doc, khong dat) SIM_U_MAX | - | Configs.java:168 (0.60), :915 |
WL_ADD = 6 khoa tren; WL_DROP = 2 khoa gap; WL_ENV rong; FORBIDDEN DCA_GRID_ENABLED. Khoa la -> check_f2b loi (b).
Bang chung truoc: prof_run.properties cua f2b-nen-a1 (profile hieu luc trong kernel, dataset sim-jar-tsx) co SIM_FIX_B2=true
=> du kien SCALE 7.5. Java KHONG in FIX_B2 / U_MAX ra log (git grep a8690d46) => smoke doc tu prof_run.properties.

## Thay doi so voi f2b (tom tat)
PREREG = PREREG_B4_1129.md@609921f4 + PREREG_SHA256 ghim, prereg_guard() trong git_guard (moi push) va score; bang 4 o
(T15G2, D10J, T15G2D10J, NEN); tag b4- / b4-smk-; STATE_DIR $B4_STATE_DIR (mac dinh /home/ubuntu/kaggle_sim/b4_state);
_fresh_fetch chi cho out dir b4-; --dca-scale; ScaleMissing (exit 5): o co D10J can --dca-scale khi build; push / grid
o co D10J can <STATE_DIR>/scale_decision.json trung --dca-scale (smoke khong can); smoke_check moi; score theo PREREG_B4
muc 2 + mo ta muc 3 (B4_SCORE.md/.json). Giu nguyen: overlay ho5, parity (md5 printDone NEN == r1-a3 tung seed), fetch,
cell check, grid MOT vong / lan goi, git_guard, chong push trung.

## Lenh cho RUN (cwd ~/claude_master/vz_e1_wt/research/r1_s1; moi lenh MOT dong; >= 6 giay giua cac lenh goi API)
0. (MASTER commit b4_driver.py + test_b4_driver.py truoc; kiem) `python3 -m unittest test_b4_driver && python3 b4_driver.py list`
1. Smoke push: `python3 b4_driver.py smoke T15G2D10J A1 --dca-scale 7.5`
2. Smoke fetch + kiem (sau ~35 phut; neu chua xong lenh bao loi trang thai -> goi lai sau): `python3 b4_driver.py fetch T15G2D10J A1 --smoke 2>&1 | tee -a ~/claude_master/w3/opt/b4/smoke.log`
3. MASTER doc log smoke roi ghi quyet dinh (vi du 7.5): `python3 -c "import json;json.dump({'dca_scale':'7.5','by':'MASTER','smoke_tag':'b4-smk-T15G2D10J-a1'},open('/home/ubuntu/kaggle_sim/b4_state/scale_decision.json','w'))"`
4. Parity (goi MOT lan de push, goi lai khi kernel xong de so md5): `python3 b4_driver.py parity A1` ; `python3 b4_driver.py parity S7`
5. Luoi, MOT vong moi lan goi (lap lai moi ~20-40 phut toi khi 6 o XONG): `python3 b4_driver.py grid --max-slots 5 --dca-scale 7.5`
6. Trang thai (khong push / fetch): `python3 b4_driver.py status`
7. Fetch tay 1 o (neu grid bao CHO_FETCH / can kiem lai): `python3 b4_driver.py fetch D10J S7`
8. Cham: `python3 b4_driver.py score` -> /home/ubuntu/kaggle_sim/b4_state/score/B4_SCORE.md (+ .json)
Smoke co the chay song song voi parity (buoc 4 khong can scale). Grid push T15G2 ngay khi co PARITY_OK; o D10J / T15G2D10J
chi push khi co scale_decision.json trung --dca-scale (con lai: log "cho SCALE ... bo qua").

## Cach doc log smoke (buoc 2) de quyet SCALE
- Dong `SMOKE_CFG <khoa>=<gia tri>` (regex `SMOKE_CFG (\S+)=(.*)$`): SIM_RATE_PROFIT_STOP_MARKET (phai 0.15),
  SIM_TS_MAX_GAP / _WEAK (0.02), DCA_GRID_ENABLED (true), DCA_GRID_LEVELS (4 muc), DCA_GRID_WEIGHTS (5 so 1),
  DCA_GRID_SCALE (gia tri da day), SIM_F_BASE, SIM_FIX_B2, FIX_B2_hieu_luc (True/False), SIM_U_MAX, scale_goi_y
  (7.5 neu FIX_B2 bat, 9.375 neu tat), jar (sha256 phai bat dau cc0f9d11), leg_cut, n_leg_doi_chieu, leg_ratio_min/max.
  Nguon: prof_run.properties (profile HIEU LUC ghi trong kernel) + result.json.
- Dong `SMOKE_LEG sym=.. start=.. margin=.. nen=.. ratio=..` (regex `SMOKE_LEG sym=(\S+) start=(\S+ \S+) margin=(\S+) nen=(\S+) ratio=(\S+)`):
  leg KHONG phai DCA mo truoc su kien lech equity dau tien (lenh dong / leg DCA som nhat o smoke hoac NEN r1-a3), cung
  (sym, start) => phai ratio 1 +- 0.5 % neu SCALE dung (9.375 voi FIX_B2 bat => ~1.25).
- `SMOKE_CHECKS_PASS` = moi kiem dat; `SMOKE_FAIL ...` (exit 6) liet ke ly do (vd "SCALE 7.5 khong khop FIX_B2").
- `SMOKE_CLUSTER {...}` mo ta cum (n_cum_leg2 = so cum co leg bac grid 1 = muc -10 %).
- Ket qua smoke ghi vao b4_state/pushed/b4-smk-T15G2D10J-a1.json (smoke_info, smoke_fails).
Quy tac de xuat: ghi scale_decision = scale_goi_y CHI khi SMOKE_CHECKS_PASS. Neu smoke FAIL chi vi SCALE (FIX_B2 tat) ->
MASTER quyet: smoke lai voi --dca-scale 9.375 (tag smoke trung => can --repush = owner) hoac ghi 9.375 dua tren FIX_B2.

## Thoi gian uoc (FAMILY2B: 1308-2368 s / kernel, thuong 31-35 phut; 5 slot)
smoke 1 + parity 2 song song: ~35-40 phut; doc smoke + ghi scale: MASTER; luoi 6 kernel: 1 vong (<= 5 slot) + 1 kernel
=> ~40-75 phut. Tong ~2-2,5 gio wall, ~5 gio CPU Kaggle.

## Dieu kien DUNG (bao MASTER, khong tu sua)
- smoke FAIL (exit 6); parity lech md5 (exit 3) hoac kernel loi (exit 7); bat ky o grid LOI (driver khong push lai);
- prereg sha lech / driver chua commit (exit 5) - khong sua ghim; NoSlot (exit 4) = cho, goi lai sau;
- can --repush hoac xoa kernel -> owner.

## Khong chac / gioi han
- Gom cum trong printDone theo (sym, end) (closeOrder chep timeUpdate cho moi leg) - heuristic; cum cung sym dong cung phut se gop.
- "so cum co gia <= -10 %", so lan chan vao lenh do het von / slot, tach trailing / time-stop / X14: KHONG co trong output
  (score ghi ro). Thoat: status leg dau (STOP_MARKET_DONE ~ trailing; STOP_LOSS_DONE gop time-stop / X14).
- U: proxy margin / (b+unP) cuoi ngay (sim.out khong in U), nhu F2B.
- Doi chieu leg smoke dua tren printDone NEN r1-a3-a1 tren dia (out/r1-a3-a1/storage/printDone.csv); neu truoc moc cat
  khong co leg chung => smoke FAIL "khong doi chieu duoc".
- Chua chay that tren Kaggle (theo gioi han); dry T15G2D10J S7 / test chay cuc bo deu dat.
