# PREREG_PILOT_M_ERRATA5 - D1 cho leg DCA nhanh LEGACY + ghi nhan bug so giay ShadowBookC3 + tham chieu thuoc truot SLIP_MODEL
Viet 2026-12-07 ~19:30 +0700 (agent Opus, MASTER giao), commit TRUOC lan cham chinh thuc ke tiep (D = 2026-12-07, cham sau 08/12 07:10).
Ap cho PREREG_PILOT_M 2a21fe35 + ERRATA1 c0f35f3c + ERRATA2 efc4f9c1 + ERRATA3 230efcef + ERRATA4 9af4f068, moi ngay cham tu D = 2026-12-07.
Bao cao ngay ghi 'prereg=2a21fe35+E1+E2+E3+E4+E5'.
Ket qua chinh thuc da commit KHONG ghi de (prereg muc 0): D = 2026-12-04 giu bac DO (83962fa2 / D_20261204.md). Cham lai THONG TIN
(khong --official) bang cong cu moi: docs/result/pilot_m/info/D_20261204_errata5_check.md|json.

Can cu: CHI co che code da xac minh (jar live md5 55fe7e20 = worktree ~/claude_master/w3/c3_net1 @ ac508dcf, ghim trong
deploy/gates/A1_APPROVED_OPS.commit) + dieu tra chi-doc INVEST_1206 (613f0885) muc (c). KHONG dua tren so dep / xau: errata nay
khong doi nguong nao, chi doi cach nhan dien NGUON leg DCA va cach doc 2 dieu kien (c)(e) theo dung duong code. Duong dan code duoi day
la src/main/java/com/binance/chuyennd/... cua c3_net1 @ ac508dcf.

## G1 - M-D D1: leg DCA di nhanh LEGACY (thay cach ap D1(c)(e) cua prereg muc 4)
Co che (da doc code):
1. Hai nguon goi leg DCA live, ca hai qua createOrderBuyRequest0 -> C3LiveHook.onLeg (trading/DetectEntrySignal2TradeNormal.java:1372,
   TRUOC phan so giay):
   - nhanh LUOI: paperDcaGrid (:1222-1253) in "[LIVE-DCA-GRID] site=<s> due=[..]" hoac "... live-only due=<SYM>" (:1231, :1245) roi goi
     voi symbolPred = null;
   - nhanh LEGACY: DcaProcessor.getDCAProduction tren BudgetManager.symbol2Pos (vi the tai khoan chinh) tai 2 diem goi cua sim
     (:473-491 levelChange != null; :499-513 isDcaAlt, dong "DCA big loss"), goi createOrderBuyRequest(.., DCA_LEVEL1, ..,
     getSymbolPred(..)) => KHONG in dong [LIVE-DCA-GRID]; dong "AI PASS [<SYM>] Reason: PERFECT: 15M(x%) symbolPred: <so>" (:1338).
2. C3LiveHook.onLeg dat in.dca = (level == DCA_LEVEL1) (c3live/runtime/C3LiveHook.java:112-113), refPx = close nen quyet dinh.
3. C3LiveEntry.decide (c3live/entry/C3LiveEntry.java:231-243) ap cho MOI leg in.dca, bat ke nguon: dang giu cum, khong leg treo, va
   gridDue(firstEntryPrice, refPx, legCount) (:238; = DcaUtils.shouldDcaGrid, C3LiveRuntime.java:420); khong den bac => DCA_NOT_DUE,
   chi log DEBUG (:299-301, khong co trong log INFO). legIdx = legCount (:242). refSink luu refPx (:284) -> truong ref= cua dong
   FILL/xac nhan stream; firstEntryPrice = gia khop leg 0 (c3live/book/LiveBookC3.java:364-369).
4. Gate p15 cua leg DCA bo symbolPred: AIRejectFilter.entryGate dat sp = predictSymbolTrade ? symbolPred : null
   (ai_ml/onnx/entry/AIRejectFilter.java:96) => nguong giong nhau du dong AI PASS in symbolPred so hay null.
=> Dong log CHUNG MINH buoc chot bac cua C3LiveEntry: KHONG co dong INFO rieng khi qua bac. Bang chung = dong
   "[C3-LIVE] SUBMIT <SYM> DCA_LEVEL1 SUBMITTED cid=c3-<SYM>-<barMin>-<k> ... legIdx=<k>" (C3LiveEntry.java:295, chi in khi decide tra
   SUBMITTED, tuc sau khi :238 dung) KET HOP D1(a) tinh lai DUNG dau vao gridDue tu log: ref= cua leg DCA (= refPx) / avg leg 0
   (= firstEntryPrice; PX_CORRECTED neu co) - 1 <= level[k-1] + 1e-6, voi k = legIdx = so leg da xac nhan khop (D1(b)).
   Dong [LIVE-DCA-GRID] chi la vet cua nhanh luoi so giay (paperDcaGrid), KHONG phai buoc chot bac cua so that.

Dinh nghia moi (thay D1(c)(e) cho nhanh LEGACY; nhanh LUOI giu nguyen prereg + E8):
- Nhanh cua moi SUBMIT DCA_LEVEL1: LUOI neu co dong [LIVE-DCA-GRID] (due=[..] chua SYM hoac live-only due=SYM) trong [dts+60 s ; t_SUBMIT];
  khong co => LEGACY. (Moi duong toi SUBMIT DCA deu qua C3LiveEntry:238 nen xep "khong ro nguon" vao LEGACY van bi (a) rang buoc.)
- LUOI: (a)-(e) nhu prereg muc 4 + ERRATA1 E8 (khong doi).
- LEGACY: (a), (b), (d) GIU NGUYEN; (c) KHONG ap dung; (e') = co dong "AI PASS [<SYM>] Reason: PERFECT: 15M(x%) symbolPred: <bat ky>"
  trong [dts+60 s ; t_SUBMIT] (ghi x nhu cu). Leg LEGACY ket thuc khong khop (khong co ref => khong tinh lai duoc (a), khong co dong
  log nao khac chung minh buoc :238) => D1 cua leg do = KCD_CAU_TRUC (KHONG VI_PHAM, KHONG DAT; khong sinh bac). Leg LEGACY khop ma
  thieu dong xac nhan => KHONG_CHAM_DUOC nhu cu.
- Trang thai gop D1 giu thu tu muc 0: VI_PHAM > KHONG_CHAM_DUOC > KCD_CAU_TRUC > KHONG_CO_SU_KIEN > DAT. Bac: D1 VI_PHAM van = DO.
- Bao cao ghi them mo_ta.nhanh_leg_DCA (nhanh, ref/avg0-1, symbolPred cua dong AI PASS) cho moi leg DCA.
Ly do khong giu VI_PHAM: (c) va "symbolPred: null" la dau vet cua RIENG nhanh luoi so giay; nhanh legacy di vao CUNG buoc chot bac
(:238) va CUNG nguong gate (:96) => doi (c)/(e-null) cho nhanh nay la doi mot dong log ma code khong bao gio in, khong phai kiem hanh vi.

## G2 - bug so giay ShadowBookC3 (ngoai pham vi cham tien that)
DetectEntrySignal2TradeNormal.java:1396-1400: nhanh legacy nhoi leg DCA vao SO GIAY ShadowBookC3 chi kiem isHolding, KHONG kiem bac
luoi (INVEST_1206: 34/35 "[SHADOW] add-leg" co drop > -50 %). Sizing / vao / thoat tien that dung LiveBookC3 (G1 muc 3), khong doc so giay.
=> PILOT-M (cham dong [C3-LIVE*] cua so that) KHONG cham va KHONG sinh bac tu bug nay. Ghi vao hang viec parity: moi so sanh dua
tren so giay / [SHADOW] add-leg DCA phai loai cac leg nay. Sua code = viec rieng (A1 + deploy owner), khong thuoc errata nay.

## G3 - tham chieu thuoc truot SLIP_MODEL_1206 (mo ta, khong cham)
Prereg KHONG co muc nao cham truot gia theo tham chieu sim: M-X dung nguong kill-switch cua code (c2Warn 0,017 / c2Slip 0,025) va
median luy ke > 30 bps (L-P ADD24); M-G chi so live <-> rig. => KHONG doi nguong / muc nao. Bo sung MO TA: bao cao tong ket
(PILOT-M-R1 va cac ban sau) so phan phoi truot vao live voi thuoc SLIP_MODEL_1206 (571b87c6, A1 PASS-WITH-MINOR):
M1 C slip = max(0, -14,38 + 0,1502 * vol_rel) bps; U (q0,8) = max(0, -2,71 + 0,3267 * vol_rel) bps (vol_rel tai phut vao, can nen
Vision => phan so tung leg = KCD_CAU_TRUC cho toi cong cu Vision). Khong sinh bac, khong dung de chot dat / truot.

## Cong cu (v7)
- tools/pilot_m/pilot_m_daily.py v7: chk_D1 theo G1 (+ Item ghi su kien KCD_CAU_TRUC rieng), PREREG_SHA = 2a21fe35+E1+E2+E3+E4+E5.
  sha256 a53e3a85540821655912d5a56c96d140c6bd78131fad4715ef78c6f765aad24e (v6 ca3bcd73930c...). Ap dung tu D = 2026-12-07.
- tools/pilot_m/test/pm_tests.py: them 7 ca tiem ERRATA5 (legacy DAT symbolPred so / null; legacy (a) sai bac => VI_PHAM DO; legacy
  thieu AI PASS => VI_PHAM; legacy khong khop => KCD_CAU_TRUC bac XANH; legacy legIdx sai => VI_PHAM; LUOI co symbolPred so => van
  VI_PHAM) + kiem nhanh ghi trong mo_ta. Sua fixture: dong TOM TAT tong hop lay jar = P.JAR (ERRATA4 doi hang JAR 01cfbb43 -> 55fe7e20
  nhung fixture van in jar=01cfbb43 => v6 chi dat 345/417 do 72 ca K2 sai fixture, khong phai loi cong cu); regex dong dau md theo
  PREREG_SHA moi.
- tools/pilot_m/test/run_mutants.py: them 3 mutant ERRATA5 (E5a nhanh legacy xu nhu luoi; E5b legacy khong khop thanh DAT; E5c legacy
  bo kiem AI PASS).
- Ket qua (Oracle 07/12 19:2x): bo test day du 451/451 PASS (417 ca cu + 34 kiem moi); v6 tren fixture cu chi 345/417 (72 ca K2 do fixture
  jar). Mutant: 42/42 bi giet (39 cu + 3 ERRATA5).
- Cham lai thong tin D = 2026-12-04 (khong --official): D1 = DAT (HUSDT DCA_LEVEL1 05/12 05:50:06.588, nhanh LEGACY, ref/avg0 - 1 =
  -0,500872 <= -0,5, k = 1 = so leg da khop, AI PASS 15M(41,94 %) symbolPred 0,118); moi muc khac trung trang thai ban chinh thuc;
  bac thong tin VANG (K2, K6, M-X) thay vi DO. Ban chinh thuc giu DO.
