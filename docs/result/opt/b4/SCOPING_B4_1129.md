# SCOPING B4 (29/11/2026) - xac nhan T15G2 / D10 bang sim Java toan he

Agent scoping CHI DOC. Nguon: worktree vz_e1_wt (HEAD 6dba36bc, nhanh research/vz-e1). Code sim doc bang
`git show a8690d46:<path>` vi HEAD khac a8690d46 o 62 file src (co SimulatorMarketLevelTicker1MStopLoss.java,
Configs.java, Cfg.java) - moi dong so duoi day la theo a8690d46. Viet tat: SIM = research/SimulatorMarketLevelTicker1MStopLoss.java,
CFG = tradecore/Configs.java, TU = tradecore/TradeUtils.java, DU = tradecore/DcaUtils.java, DP = tradecore/DcaProcessor.java,
PROF = profiles/r4_kg0_k16_f015_g155.properties, DRV = research/r1_s1/f2b_driver.py, KS = tools/kaggle_sim.py (HEAD).

## TOM TAT RUI RO (doc truoc)
1. T15G2: CAU HINH DUOC 100 %, khong can jar moi. Chi can driver moi (ban sao f2b_driver, ~40-60 dong doi).
2. D10: CAU HINH DUOC ve hinh thuc (DCA_GRID_LEVELS / WEIGHTS / SCALE), NHUNG sim Java chi xet DCA o tick co tin hieu
   thi truong (levelChange != null hoac isDcaAlt: rateDown15MAvg < -3,157 % ...), khop tai CLOSE nen tin hieu.
   Engine Python D_.1_open xet MOI nen (CLOSE <= first x 0,9) va khop OPEN nen ke. => D10 trong Java la MOT BIEN THE KHAC
   (DCA -10 % co cong thi truong). Ket qua Java co the lech manh so voi muc cum; khong uoc luong duoc tan suat tu day.
   Muon dung nghia Python => sua Java + jar moi (phuong an B).
3. Kich co leg: Java = equity_luc_DCA x F_BASE x (1 - U/U_MAX) x SCALE x w/sum(w), bi chan khi U >= U_MAX; Python = dung
   USDT leg dau. Giu 2,25 % / leg voi 5 trong so can DCA_GRID_SCALE 6 -> 7,5 (gia dinh FIX_B2 bat - can xac nhan o smoke).
4. Agent duoc day kernel MOI (khong --repush). Khong can owner build jar cho phuong an A.

## Q1. Arm / gap / lam tron
- Cong arm: SIM:1096 `float armRate = Configs.RATE_PROFIT_STOP_MARKET;` SIM:1103 `peakPrice(ticker) >= priceEntry*(1+armRate)`
  (peakPrice = HIGH khi TS_PEAK_CLOSE tat, TU:30-32). priceEntry = VWAP cum sau mergeOrder (SIM:1209 entry = margin/quantity).
- RATE_PROFIT_STOP_MARKET: hang mac dinh 0.03f (CFG:181), override qua key profile `SIM_RATE_PROFIT_STOP_MARKET` (CFG:936).
  PROF:40 `SIM_RATE_PROFIT_STOP_MARKET=0.07` => day la nguon cua "1,07".
- Gap: TU:52-58 trailFromCap: gap = min(peak x TS_GIVEBACK_RATIO, cap); r = peak - gap; r = round(r/0.005)*0.005 (buoc 0.005
  HANG SO CUNG trong code - khong can doi). cap = TS_MAX_GAP hoac TS_MAX_GAP_WEAK (TU:40-45 theo pNoPump; nhanh rank TU:~95).
  Hang mac dinh 0.08 / 0.03 (CFG:140-141), override `SIM_TS_MAX_GAP`, `SIM_TS_MAX_GAP_WEAK` (CFG:912-913).
- Overrides r1-a3 (out/r1-a3-a1/result.json): SIM_TS_MAX_GAP=0.03, SIM_TS_MAX_GAP_WEAK=0.03, TS_GIVEBACK_RATIO=1.0
  (=> gap = min(peak, 0.03), khop mo ta). Cfg.get (Cfg.java:129-136): co TRADING_PROFILE thi CHI doc profile;
  KS:314-326 ghi overrides de len ban copy profile (prof_run.properties) => override thay duoc ca key co san trong PROF.
- KET LUAN: T15G2 = SIM_RATE_PROFIT_STOP_MARKET=0.15 + SIM_TS_MAX_GAP=0.02 + SIM_TS_MAX_GAP_WEAK=0.02. KHONG can jar moi.
  Luu y: RATE_PROFIT_STOP_MARKET dung chung live qua TU:110-121 (LiveProfileC3.armRate), nhung override chi o profile
  kernel => khong cham live.

## Q2. DCA
- Grid bat: PROF:57 DCA_GRID_ENABLED=true; PROF:58 DCA_GRID_WEIGHTS=1,1,1,1; PROF:48 DCA_GRID_SCALE=6.0; PROF:54 SIM_F_BASE=0.015.
- Muc: CFG:208-209 `DCA_GRID_LEVELS` (mac dinh "-0.50,-0.75,-0.90", PROF khong khai). So leg = do dai LEVELS khi
  DCA_GRID_SCALAR=false (CFG:241,251-253). Trong so CFG:210-211 `DCA_GRID_WEIGHTS`, w[0] = leg dau (CFG:273-274).
- Kiem muc: DU:32-43 shouldDcaGrid(firstEntry, lastPrice, legCount): level = LEVELS[legCount-1]; drop = last/first - 1 <= level.
  Goi tu DP:40-43 (firstEntryPrice bat bien qua DCA).
- Kich co: TU:125-143 managerBudget = equity x F_BASE x throttle / sum(w), throttle = 1 - U/U_MAX, U >= U_MAX => null (chan leg);
  DU:~57-59 gridLegWeightRatio = w x SCALE neu FIX_B2, nguoc lai (w/sum) x SCALE. Baseline: 0.015 x 6 / 4 = 2,25 % x throttle.
- "DCA nong" bang cau hinh: DCA_GRID_LEVELS=-0.10,-0.50,-0.75,-0.90 ; DCA_GRID_WEIGHTS=1,1,1,1,1 ; DCA_GRID_SCALE=7.5
  (0.015 x 7.5 / 5 = 2,25 %, giu nguyen leg cu; neu FIX_B2 TAT thi can 9.375 - XAC NHAN bang log SIZE_PROBE/size o smoke).
  CONC_CAP_PERCOIN 15 % (PROF:89-90): 5 x 2,25 = 11,25 % < 15 % - khong chan ve nguyen tac.
- KHAC BIET CHINH (rui ro so 1): DCA chi duoc xet o 2 cho trong vong tick:
  (a) SIM:338-367 trong `if (levelChange != null)` (getMarketStatus1M tra su kien thi truong);
  (b) SIM:397-405 `isDcaAlt(...)` (MarketBigChangeDetector:197-201: rateDown15MAvg < MS_DOWN_BIG_AVG_DCA (-0.03157, CFG:482)
      hoac rateDownAvg < nguong/3). Khop tai `entry = ticker.priceClose` (SIM:1427) cua nen tin hieu.
  Engine Python (exit_engine_b.py:52-54, 200-207) xet CLOSE moi nen va khop OPEN nen ke; chinh engine ghi chu
  "sim chi xet DCA o tick co tin hieu" (exit_engine_b.py:25). => D10 Java chi kich khi coin <= -10 % DUNG luc thi truong
  co tin hieu; ve sau khi gia -10 % xay ra ngoai tick tin hieu, leg bi tre (va khop sau hon) hoac khong bao gio co.
- Python "cung USDT leg dau" vs Java: Java tinh lai theo equity va U tai thoi diem DCA (throttle), floor stepSize
  (Utils.calQuantityTest, SIM:~1525); co the bi chan khi U >= U_MAX. Python khong co rang buoc von.

## Q3. Neu muon D10 dung nghia Python (phuong an B) - phai sua Java
- Sua toi thieu: them 1 duong "hot DCA" xet moi tick (ngoai 2 khoi tren) cho cum legCount==1 va drop <= SIM_DCA_HOT_LEVEL,
  khop OPEN nen ke (can co pending-flag tung symbol) - SIM (~40-70 dong) + CFG (~6 dong key moi, mac dinh tat =>
  byte-identical) + test JUnit (~60 dong). Khop OPEN nen ke la co che moi trong sim (hien khop CLOSE) => rui ro thu tu su kien.
- Anh huong live: SIM la lop research; DP/DU/CFG dung chung (DP:156 getDCAProduction cho live). Neu chi them nhanh trong
  SIM + key moi mac dinh tat => live khong doi, nhung van phai qua cong parity "tat = byte-identical" (md5 printDone r1-a3).
- Build: agent bi cam mvn package (yeu cau session; build-env.md:7-9 la lenh mvn). Jar sim-jar-tsx (cc0f9d11) la dataset
  Kaggle duoc dung lai tu PREREG_NUP:103 / FAMILY2B, KHONG tim thay trong repo quy trinh agent tu build. => OWNER phai
  build jar tren may dev + upload dataset Kaggle moi (ten moi), roi driver doi JAR_DS / JAR_SHA_PREFIX + parity lai.
  ERRATA1 PROGRAM_OPT dong 12 da du bao dieu nay cho co che moi.

## Q4. Driver
- Cell = namedtuple (add, drop, env) (DRV:136); bang CELLS sinh co dinh (DRV:145-164), assert 25 o (DRV:165), whitelist
  WL_ADD (DRV:67) = {SIM_PRE_ARM_SL, SIM_TAKE_PROFIT_RATE, SIM_TAKE_PROFIT_ONLY, DCA_GRID_WEIGHTS, SIM_F_BASE}; WL_ENV
  {WFO_DISABLE_DCA}; FORBIDDEN DCA_GRID_ENABLED. build_f2b (DRV:264-297): OV = OV r1-a3 tru drop; key add trung OV r1-a3 =>
  loi (DRV:269-271). check_f2b (DRV:308-375): (a) OV tru drop == tsx-x14/r1-a3, (b) key them trong WL_ADD va KHONG doi gia
  tri key r1-a3, (c) env, (d) jar sim-jar-tsx, (e) end 20251231, (f) phan con lai = r1-a3, (g) overlay snapshot ghim sha.
- Doi gap 0.03 -> 0.02 dung co che san co: drop {SIM_TS_MAX_GAP, SIM_TS_MAX_GAP_WEAK} + add lai gia tri moi (check (a)
  so phan tru drop; drop phai ton tai trong run tham chieu - co).
- Can sua (khuyen file moi b4_driver.py = ban sao + diff, ~40-60 dong + test ~30 dong):
  PREREG pointer (DRV:57); WL_ADD them SIM_RATE_PROFIT_STOP_MARKET, SIM_TS_MAX_GAP, SIM_TS_MAX_GAP_WEAK, DCA_GRID_LEVELS,
  DCA_GRID_SCALE (DCA_GRID_WEIGHTS da co); bang CELLS moi + assert so o; tag prefix "b4-"; STATE_DIR rieng
  (DRV:70); GUARD_FILES (DRV:458). O de xuat:
    T15G2 : drop TS_MAX_GAP x2; add SIM_RATE_PROFIT_STOP_MARKET=0.15, SIM_TS_MAX_GAP=0.02, SIM_TS_MAX_GAP_WEAK=0.02
    D10   : add DCA_GRID_LEVELS=-0.10,-0.50,-0.75,-0.90, DCA_GRID_WEIGHTS=1,1,1,1,1, DCA_GRID_SCALE=7.5
    T15G2D10 : hop hai bo
    NEN   : r1-a3 nguyen (parity)
- Parity gate (DRV:478-553): kernel NEN phai cho printDone md5 == r1-a3-<seed> (8986d332 / 083e3de0 theo prereg F2B
  dong 98), jar_sha256 == r1-a3, va result.json co ho5_mapper / ho5_funding sha == ghim. Push o luoi bi chan neu chua
  PARITY_OK (DRV:681-689). Baseline "chay lai" = chinh kernel parity NEN (b4-nen-<seed>).
- Thoi gian (out/f2b-*/result.json "secs"): 1308-2368 s, phan lon 1850-2100 s (~31-35 phut)/kernel; 5 slot dong thoi
  (KS:90-100 free_slots). B4: 3 o x 2 seed = 6 + parity 2 + smoke 1 = 9 kernel => ~2 dot => ~1,5-2,5 h wall, ~5 gio CPU
  Kaggle. Quota CPU Kaggle: KHONG xac dinh (khong goi API).
  Ghi chu: moi result f2b co java_rc = 1 nhung ok = True (FAMILY2B da chap nhan) - giu nguyen cach doc.
- Dataset phai con (kaggle-metadata f2b-nen-a1 / s7 tren dia): sim-x1-2021-bundle; wfo-ticker-2021, -2022, -2023,
  -2024h1, -2024h2, -2025h1, -2025h2; sim-jar-tsx; s3-moc-2021bins; r1-a3-bins; ho5-a3-mapper-snap; ho5-a3-funding-snap;
  them gate-abl-seed7 cho seed S7.

## Q5. Khac biet sim Java vs engine muc cum
1. Cong DCA theo tin hieu thi truong + khop CLOSE (Q2) - lon nhat cho D10.
2. Von / K / U: SELECTOR_RANK_TOPK=24 (override), U_MAX throttle (TU:136-142): arm 15 % giu cum TB 101 h vs 51 h
   (MASTER_NOTE_OPT_1129 muc 3) => U cao hon => leg moi nho hon / bi chan => co hoi bi mat; D10 tang von TB/cum 32 %.
   Hieu ung muc cum +1,64 / +1,10 diem % / cum co the bi an bot hoac dao dau o muc he.
3. Vao lai cung coin: cum dang mo khoa symbol (SIM:341 symbolLocked) => giu lau hon = it lan vao lai.
4. Time-stop 168 h + X14 336 h (override SIM_LOSER_TS_EXT_*; SIM:1037-1060): giong engine (exit_engine_b.py:8-9) nhung
   36 % cum cham time-stop (vs 15 %) => ngay X14 trong danh sach co dinh (tinh tu r1-a3) chiem ty trong lon hon.
5. mergeOrder (SIM:1199-1212) reset priceSL=null, VWAP moi; arm do tren VWAP => leg -10 % keo VWAP xuong, arm 15 % de dat hon
   - engine mo phong giong (exit_engine_b.py:20-21) nhung leg sau (-50 % ...) trong engine la ledger cu (khong tu quyet).
6. stepSize floor (calQuantityTest), phi + funding (SIM_RATE_FEE profile, funding snapshot) - engine dung phi xap xi.
7. Thu tu trong nen: Java cap nhat SL/thoat truoc, DCA sau trong vong tick; engine khop leg them TRUOC moi kiem cua nen
   ke (exit_engine_b.py:200) - nguoc thu tu voi khop CLOSE cua Java.

## Q6. De xuat khung tieu chi B4 (MASTER chot)
- Theo PREREG_FAMILY2B muc 5 (dong 64-69): o DAT <=> o CA 2 seed A1, S7: Calmar > NEN cung seed VA maxDD (MTM cuoi ngay)
  khong sau hon NEN VA CAGR >= 0,5 x NEN VA >= 3/4 nam 2022-2025 PnL duong.
- De xuat cho B4 (thay doi nho, hop voi muc tieu "xac nhan cai tien" chu khong phai "giam rui ro"):
  (1) Chinh: Calmar > NEN o CA 2 seed VA CAGR >= NEN o CA 2 seed; (2) Rao: maxDD khong sau hon NEN qua 2 diem %
  (hoac giu nguyen luat F2B "khong sau hon" neu MASTER muon chat); (3) theo nam: so nam 2022-2025 co CAGR_o > CAGR_NEN
  >= 3/4 o CA 2 seed; (4) Mo ta bat buoc (khong cham): U TB/max, so cum, % time-stop, ty le leg -10 % kich duoc so voi
  so cum co drop <= -10 % (do dung bien the Java), funding, phan phoi ly do thoat.
  So phep thu = 3 o x 2 seed; ket hop T15G2D10 chi doc khi ca hai o don deu dat (tranh chon sau).
- Bao cao D10 phai ghi ro "bien the Java (cong tin hieu, khop CLOSE)", khong goi la xac nhan cua D_.1_open.

## PHUONG AN
A. Chi cau hinh (khuyen): b4_driver.py moi + prereg B4 + A1 audit driver -> smoke 1 kernel (log JAR cc0f9d11, mapper >= 800,
   kiem log arm 0.15 / gap 0.02 / LEVELS 4 muc / leg size 2,25 %) -> parity NEN 2 seed -> 6 kernel. Cong suc: DEV ~1-2 h,
   Kaggle ~2 h wall. Rui ro: D10 khac nghia muc cum (Q2) - T15G2 thi tin cay.
B. Them Java "hot DCA" khop OPEN nen ke: sua SIM+CFG ~50-80 dong + test, OWNER build jar + upload dataset, parity
   byte-identical khi tat, roi chay nhu A. Cong suc: 1-2 ngay + owner. Chi dang lam neu A cho thay D10-Java khong kich
   (ty le kich thap) hoac MASTER coi D_.1_open la gia thuyet chinh.
   Co the tach: T15G2 chay A ngay; D10 chay A nhu bien the, quyet B sau.

## VIEC OWNER
- Phuong an A: khong co viec bat buoc (agent day kernel moi duoc; khong --repush).
- Phuong an B: build jar (mvn package tren may dev) + tao dataset Kaggle jar moi + bao sha256.

## KHONG XAC DINH DUOC
- Tan suat tick co tin hieu khi coin <= -10 % (=> bao nhieu cum D10-Java thuc su co leg -10 %).
- FIX_B2 dang bat hay tat trong jar cc0f9d11 (quyet dinh SCALE 7.5 hay 9.375) - doc tu log smoke.
- U_MAX hieu luc (mac dinh/override khong doc duoc tu profile da in); quota CPU Kaggle con lai; slot dang ban.
- Code a8690d46 vs nguon thuc cua jar cc0f9d11: da tin theo brief + prereg, khong doi chieu jar.
