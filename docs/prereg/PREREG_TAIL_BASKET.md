# PREREG_TAIL_BASKET (02/12/2026) - bat "duoi phai" cua top selector/S1 bang ro coin + thoat theo ROI tong - MASTER

Viet TRUOC moi so. Khong dong vao live.

## 0. Y owner va bang chung co san
- Owner 02/12: "trong top cua selector va S1 thinh thoang co coin tang 3-4x, co con tang 20x sau vai ngay => theo tu duy nay chon diem vao
  va chon danh muc coin giu ca sau x time neu no co coin tang manh ma tong ROI duoc x% thi thoat roi cho vong moi => nghien cuu ki".
- Bang chung cu phai doc kem: (a) edge he hien tai = THOI DIEM (mua luc sap); S1 xep hang tot TRONG cac phut gate mo (selector_edge);
  (b) REX: S1 IC 0,11 nhung top-k long-only KHONG ra tien khi khong co thoi diem; alt EW 2022-25 ~0 %/ngay, thua BTC;
  (c) HOLDTODIE (tat time-stop) CAGR 34 -> 2 %; TS_AFTER giu lau vo dieu kien am; TSX: bien the giu lau phai cham bang sim Java (replay sai);
  (d) T2-MOM (momentum alt) NO-GO. => Rui ro chinh: "coin tang 20x" la su kien hiem + nho dai (hindsight); tan suat co the chi do VOL cao, khong do S1.

## 1. Luat chung
- CHI DEV (DATA_GOVERNANCE_PROTOCOL): du lieu ts < 2024-07-01 00:00 UTC; su kien phai co cua so toi (<= 14 ngay) ket thuc truoc moc.
  VALIDATION 2024-07-15..2025-12-31 chi may (PASS/FAIL); HOLDOUT 2026 mot lan, owner duyet.
- Nhan qua: tai phut quyet dinh t chi dung du lieu cua phut < t; gia vao = close phut t (nhu he: nen quyet dinh = gia vao);
  mang close 1m x[i] la close phut i => dieu kien tai phut i chi dung x[i-1].
- Gia: close 1m res1109 (2021-12..) + gvz/k2021 (2021-01..11); vu tru gom ca coin da delist; loai index/stable (symbol_lineage_v2).
- Phi: taker 0,05 %/chieu (bao thu), funding that (~/vz/out/funding) neu co, khong thi -0,01 %/moc 8h.

## 2. Pha T0 - MO TA (claw, offline, DEV)
Nhom su kien:
- E_sys: lenh that cua goi live K24+skipFull+X14 (printDone run tsx-x14-*, 8 seed; bang chinh = seed A1/s42, 7 seed con lai do do ben).
- E_s1g: tai moi phut gate PASS cua nen (seed A1), ca 24 ung vien top S1 (K24) cua phut do (ke ca coin khong duoc vao).
- E_s1n: top-24 S1 tai 12:00 UTC moi ngay KHONG co gate PASS trong +-6h (S1 khong co thoi diem).
- C_vol: doi chung - voi moi su kien E_s1g / E_s1n, 1 coin ngau nhien cung phut, cung ngu phan vi vol 24h (vol khop), seed 20261202.
Do toi (H = 1, 3, 7, 14 ngay): ret_H, MFE_H = max(close)/gia vao - 1, MAE truoc MFE, thoi gian toi MFE; co duoi MFE >= +50/+100/+200/+1000 %.
Ro: ro deu top-N S1 (N 5/10/20) tai su kien gate: phan bo max MTM ro trong H va ret ro tai H (mo ta, chua co luat thoat).
E_sys: ROI thuc (printDone) vs MFE_14 tu luc vao; lenh "cat som": MFE_14 >= +50 % ma ROI thuc < +15 %.
Chu ky dat truoc:
- T-A: P(MFE_14 >= +100 %) cua E_s1g >= 1,5 x C_vol, can duoi CI90 (bootstrap cum ngay, 2 000) cua ti so > 1,0.
- T-B: >= 3 % lenh E_sys la "cat som" VA tong (MFE_14 - ROI) x size cua nhom do >= 10 % tong PnL E_sys DEV.
- Di T1 neu T-A HOAC T-B (T-B mo nhanh "runner" tren he dang co; T-A mo nhanh ro rieng). Ca hai FALSE => DONG.

## 3. Pha T1 - chien luoc tren DEV (chi khi T0 dat; luoi CO DINH)
- F1 ro theo ROI tong (y owner): vao tai su kien gate (phut PASS dau tien cua dot, cach dot truoc >= 6h), mua deu top-N S1;
  thoat TOAN ro khi MTM ro >= TP; hoac het T ngay; tuy chon cat lo ro SL. Chi 1 ro mot luc (cho vong moi).
  Luoi: N {5;10;20} x TP {5;10;20 %} x T {3;7;14 ngay} x SL {khong; -25 %} = 54 cau hinh.
- F2 runner tren he hien tai (chi khi T-B dung): giu 25 % moi chan sau luc X14 thoat, trailing tu dinh {20;30;40 %}, tran 14 ngay = 3 cau hinh;
  replay chi de sang loc - dat thi BAT BUOC cham lai bang sim Java (bai hoc TSX).
- Placebo: cung luat voi ro ngau nhien vol khop (200 lan); doi chung BTC giu cung cua so.
- Cua T1 (moi cau hinh, Holm tren so cau hinh): TB loi nhuan / ro sau phi > 0 voi can duoi CI90 > 0 o MOI ky DEV (2022, 2023, 2024H1);
  vuot placebo p <= 0,05; maxDD chuoi ro <= 30 %; vuot BTC giu cung cua so. Dat -> cong thuc dong bang -> VALIDATION (may) -> HOLDOUT 2026.
