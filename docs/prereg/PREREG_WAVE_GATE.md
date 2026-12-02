# PREREG_WAVE_GATE (02/12/2026) - nguong gate theo DOT GIAM ("nhip") thay vi theo phut - MASTER

Viet TRUOC moi so cua huong nay. Chua thay doi gi tren live. Ung vien som nhat cho jar sau pilot.

## 0. Y owner (02/12, dien giai) va bang chung co san
- Owner: "rolling dang lam theo don vi phut co the chua toi uu bang rolling theo nhip cua song xuong: 1 chu ki 30 phut xuong du sau
  co the ca 30 phut do nam trong top trong khi dung ra no chi la 1 dot giam => rolling theo dot giam co khi hieu qua hon" + "can phan cap
  ... tranh bat nhip nhung vao som qua, hoac lai tao ra nhieu nhip chat luong te".
- Co che hien tai (GateRatioBuffer + gate_offline.py): moi phut, toi da K=24 ung vien (top theo selector, bo coin dang giu) nap r vao bo dem;
  q_t = phan vi 0,999950829 cua r trong 90 ngay, tinh lai moi gio; PASS khi r >= q_t. Mot dot sap 30' x 24 ung vien = 720 gia tri
  r cao trong khi "duoi" xac dinh q_t chi khoang 150 gia tri / 90 ngay => MOT dot co the chiem gan het duoi, day q_t len 90 ngay.
- Bang chung mot phan da co: GATE_QUOTA_DIAG (15d3e2d5) - dot 05/2022 nap r cuc tri, q_t day len, T6-T9/2022 doi lenh (corr -0,92);
  skipFull (dang live) chi va truong hop so day. GATE_SMART (dong 11-10): S5 "lenh sau burst xau hon" FALSE, near-miss khong tot hon
  pass - tuc la VAN DE (neu co) la DOI LENH / SAI THOI DIEM, khong phai lenh sau burst xau. BURST_COOLDOWN (R1) NO-GO - khong lap lai.
- Rui ro biet truoc: suc thong ke mong (MDE 1,4-3,3 pp CAGR); loi ich co the chi do 1-2 su kien (nhu skipFull); doi gate = rui ro parity live.

## 1. Luat chung
- Governance (docs/data/DATA_GOVERNANCE_PROTOCOL.md): kham pha CHI tren DEV 2021-01-01..2024-06-30 (bo dem can 90 ngay am may tu 2021);
  VALIDATION 2024-07-15..2025-12-31 chi may chay, nguoi chi nhan PASS/FAIL + DSR; HOLDOUT 2026 mot lan, owner duyet.
- Nhan qua: moi dai luong tai phut t chi dung r / gia cua phut < t va dot da KET THUC truoc t (dot dang chay chi dung phan da qua).
  Chi so mang 1m: x[i] = close phut i (ket thuc SAU phut i bat dau) => tai phut quyet dinh i chi dung x[i-1] (bai hoc D1b-B4).
- Nen so sanh = goi live hien tai K24 + skipFull + X14 (8 seed), khong phai B0.

## 2. Dinh nghia
- Diem phut: m(t) = max r(sym,t) tren ung vien hop le cua phut t (dung y cach gate_offline.build tinh r).
- Phut "nong": m(t) >= a(t), a(t) = phan vi 0,999 cua m tren cac phut trong [t-90d, t) (tinh lai moi gio, am may 7 ngay nhu nen).
- DOT (nhip): chuoi phut nong lien tiep cho phep khoang lang <= G = 15 phut; dot ket thuc sau 15 phut lang lien tiep.
  Thuoc tinh dot tai t (nhan qua): tuoi (phut tu luc bat dau), S(t) = max m tu dau dot toi t, so phut nong, do sau EW alt tu dau dot.
- Diem dot hoan tat S_w = max m cua ca dot. Bo dem CAP DOT: chi chua S_w cua cac dot da ket thuc trong [t-90d, t).

## 3. Bien the (luoi CO DINH, P0 chi do offline)
- Nguong cap dot Q_N(t) = gia tri S_w lon thu N trong bo dem cap dot (dot "trong top N cua 90 ngay"); N in {4; 8; 12; 16}.
  Dot dang chay DU DIEU KIEN khi S(t) >= Q_N(t). N gioi han truc tiep so dot duoc giao dich (chong "nhieu nhip chat luong te").
- San chat luong: ngoai Q_N, ung vien phai co r(sym,t) >= phi x q_t(nen), phi in {0,5; 0,8} (khong cho dot yeu lot qua chi vi 90 ngay yen).
- Phan cap trong dot (chong "vao som qua"), 4 che do:
  E0 vao ngay khi dot du dieu kien (y owner nguyen ban);
  E1 cho tuoi dot >= 10 phut ke tu luc du dieu kien;
  E2 cho dau hieu chung: m(t-1) <= 0,8 x S(t-1) (diem da roi >= 20 % tu dinh dot) trong khi dot con nong;
  E3 bac thang: bac 1 (du dieu kien) toi da 1/3 so chan cua dot; bac 2 khi S(t) >= Q_{N/2}; bac 3 khi S(t) >= Q_{max(1,N/4)}.
  Cac rang buoc nen giu nguyen: K=24 ung vien/phut, coin dang giu bi bo, skipFull, quota/so chan cua he.
- Tong luoi offline: 4 N x 2 phi x 4 E = 32 cau hinh + nen.

## 4. P0 - do offline tren DEV (claw; Python; 0 Java / 0 sim)
- P0.0 TAI LAP BAT BUOC: gate_offline cho nen K24+skipFull+X14 khop log sim (GATE-RATIO seen/pass theo quy) lech <= 1 % moi quy DEV
  o >= 6/8 seed. Truot -> dung, bao MASTER.
- P0.1 tien de: moi gio DEV (sau am may), tap gia tri xac dinh duoi q_t (top ceil((1-pct)(m-1)) gia tri) den tu bao nhieu DOT khac nhau.
- P0.2 danh muc dot DEV: so dot / nam, tuoi, S_w, do sau EW alt; so lan PASS cua nen trong moi dot; dot sau (ngu phan vi tren theo do sau EW
  thuc te) bi 0 PASS (doi); q_t truoc / sau moi dot top-10.
- P0.3 thoi diem: loi suat toi ret = close(t+1'+H)/close(t+1') - 1 - 0,2 % (H 24h, 72h) cua cac phut PASS cua nen theo tuoi dot
  (<= 5' vs > 5') va theo vi tri so voi dinh dot; CI90 bootstrap cum NGAY (2 000, seed 20261202). Chi mo ta, khong exit / DCA.
- P0.4 32 cau hinh offline: so phut PASS / nam, so dot co PASS, Jaccard phut voi nen, phan bo tuoi dot luc PASS, ti le dot "doi" duoc phu.
  CAM tinh PnL / loi suat cho cau hinh o P0.
- Chu ky dat truoc (P0 -> P1):
  S-A tien de: >= 50 % so gio DEV co duoi q_t den tu <= 3 dot;
  S-B doi lenh: >= 15 % dot thuoc ngu phan vi sau nhat bi 0 PASS, HOAC >= 2 dot top-10 lam q_t tang >= 1,5 lan va so PASS 30 ngay sau giam >= 50 %;
  S-C vao som: ret72 cua PASS tuoi <= 5' thap hon tuoi > 5', CI90 khong chua 0.
  Di tiep P1 chi khi S-A VA (S-B hoac S-C). Nguoc lai DONG huong.

## 5. P1 - sim DEV (chi khi P0 dat)
- Chon toi da 3 cau hinh bang tieu chi CAU TRUC (khong PnL): so phut PASS trong +-20 % nen; phu nhieu dot "doi" nhat; neu S-C dung thi uu tien E1/E2/E3.
- Code Java sau co (default OFF, byte-identical khi OFF), A1 doc lap truoc khi chay; 8 seed ghep cap, Kaggle.
- Cua (moi bien the, Holm tren so bien the): Calmar MTM ngay (khong dung Calmar dong ngay - bai hoc GKF) tang, CI paired khong chua 0
  va >= 7/8 seed; maxDD khong sau hon > 2 pp; so chan / nam trong +-25 %; khong am them nam nao so voi nen; stress phi + truot giu dau.
- Dat -> cong thuc dong bang -> VALIDATION (may, PASS/FAIL) -> owner quyet HOLDOUT 2026. Truot -> dong, khong vat lai.
