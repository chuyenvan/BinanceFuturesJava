# CHOICES_A2 - dac ta cu the A2 (he long / short BTC) de A1 doi chieu code (DEV-A2 vong 1, 29/11/2026)
Code: code/a2lib.py (engine, WFO, dich vong, tieu chi), code/run_a2.py (driver, he sinh doi, ETH), code/fakegen.py
(ket qua GIA), code/summarize.py, test/test_engine.py. Khuon goc PROGRAM_OPT_1128 muc A2 + bo sung MASTER B1-B5.
[MO] = DEV de xuat, MASTER chua chot. Chua co lan chay --real nao.

## 1. He va du lieu
1.1 4 he (B1): don BTC_f17_dvol_chg24, BTC_f01_dvol, BTC_f06_skew_m; TO HOP = {f17, f01, f06} (BAC-1) + f08_vrp30 (BAC-2
    ho chinh: f08 h4/h24, f01 h72) - moi dac trung MOT lan => 4 dac trung. BH q 0,05 tren 4 p dich vong.
1.2 Dac trung: z90 / z90c doc tu feat_hourly.parquet (dong ts = k chi dung thong tin <= k) qua scanlib.Feat (khong sua).
1.3 Luoi quyet dinh: 00 / 08 / 16 UTC, 2021-04-01 00:00 .. 2025-12-31 16:00 (5 205 moc). Dac trung tai moc t = dong ts = t.
1.4 Gia (real, khoa): vao / ra = close nen 1 phut DAU TIEN co open ts >= t va volume > 0 (F8); SL kiem tren nen 1 gio
    (ts = dau nen, F7); funding = last_funding_rate Binance, calc_time lam tron ve gio (sai so < 1 phut, assert).
1.5 B5: lenh chi hop le neu t + H <= 2025-12-31 16:00 (moc quyet dinh cuoi) => khong lenh nao dong sau 2026-01-01; nen 1 gio
    cuoi dung la 2025-12-31 23:00 (dong 23:59:59).

## 2. Diem, chieu, nguong
2.1 Don: diem s = z90 x sign_train; sign_train = dau IC Spearman(z90 tai t, ln(P[t+H]/P[t])) tren moc t cua fold co
    t + H <= 01-01 cua nam kiem (nhan khong vuot nam kiem); IC = 0 / NaN -> +1. Can >= 30 cap.
2.2 To hop: s = (1/4) x tong_f sign_train_f x z90c_f (NaN -> 0; s = NaN khi ca 4 NaN). Chieu = dau(s) (dau da nam trong
    trong so; KHONG nhan them dau IC cua diem to hop) [MO].
2.3 Vao khi |s_t| > Q_q(|s|) cua 1 095 moc TRUOC t (365 ngay, khong gom t, can >= 270 moc khong NaN = 90 ngay; noi suy
    tuyen tinh). Don: nguong khong phu thuoc dau. To hop: tinh lai cho tung (nam kiem, H) vi dau thay doi.
2.4 Vi the = dau(s) neu vuot nguong, 0 neu khong; khong chong lenh: chi xet moc moi khi lenh truoc da dong (moc ke tiep >=
    thoi diem dong). Lenh dong dung moc t + H thi moc do duoc vao lenh moi.

## 3. Lenh
3.1 1x, von = 1 don vi / lenh, lai kep qua chuoi lenh (log cong don). Phi 0,07 %/chieu + TRUOT 0,02 %/chieu [MO]
    => khu hoi 0,18 % (tinh nhu chi phi ty le, khong doi gia).
3.2 Ra theo thoi gian: gia vao tai moc t + H.
3.3 SL (5 % / 10 %, tinh tu gia vao): kiem MOI nen 1 gio t .. t+H-1, GOM ca nen chua phut vao (bao thu: phan dau nen truoc
    phut vao cung tinh). Long: cham khi low <= E(1 - sl); khop = min(open nen, muc SL) (gap -> open); nen dau khop dung muc.
    Short doi xung (high, max). Khong co TP nen khong co xung dot thu tu; SL thang thoi gian khi cung nen. Ra SL bi tinh
    them 1 lan phi + truot nhu ra thuong [MO: co the them truot SL rieng, vd 0,05 %].
3.4 Funding: lenh mo qua moc funding tau voi t < tau <= thoi diem ra (SL tai nen bat dau t+jb: tinh tau <= t+jb, bao thu)
    tra d x rate x P(tau)/E (P(tau) = close nen ket thuc tai tau). Long tra khi rate > 0.
3.5 Loi suat ngay: danh gia lai (MTM) theo close 1 gio tai 00:00 UTC; dong gop log tung ngay; tong dong gop = ln(1+R)
    (test). Ngay khong co lenh = 0. Sharpe = mean / std ngay x sqrt(365) tren MOI ngay cua cua so (ke ca ngay 0).
    maxDD tren exp(cumsum) ngay.

## 4. WFO
4.1 Luoi 27 cau hinh q {0,80; 0,90; 0,95} x H {24, 72, 168} x SL {0; 5; 10 %}. Nam kiem Y = 2022..2025.
4.2 Train fold Y = moi ngay 2021-04-01 .. 31/12/(Y-1) (mo rong); dau, nguong tinh nhu muc 2 voi dau cua fold Y; lenh vao
    truoc Y, MTM sau Y khong tinh vao train.
4.3 "Hang xom >= 60 % duong" [MO dien giai]: hang xom = cau hinh lech DUNG 1 bac o DUNG 1 truc (2-6 cau hinh, khong gom
    chinh no). Cau hinh du dieu kien khi: tong log train > 0, >= 60 % hang xom co tong log train > 0, >= 10 lenh train.
4.4 Chon: Sharpe ngay train lon nhat trong cac cau hinh du dieu kien. Khong cau hinh nao du => DUNG NGOAI (flat) ca nam Y
    [MO]. OOS ghep: mot lan di bo duy nhat 2022-2025, moc thuoc nam Y dung tin hieu + H + SL cua cau hinh nam Y (khong
    chong lenh qua ranh gioi nam).

## 5. Suy dien va tieu chi (tren OOS ghep 2022-01-01 .. 2025-12-31, 1 461 ngay)
5.1 Dich vong CA quy trinh: dich chuoi DAC TRUNG (moi dac trung cua he, cung do lech) bang scanlib.Shifter tren luoi gio
    2021-04-01 .. 2025-12-31 23:00, do lech nguyen deu [720, M - 720] gio, seed 20261202 [MO], co dinh qua cac he / lan
    chay. Gia / loi suat / funding GIU nguyen. Moi luot lam lai: dau train, nguong, 27 cau hinh x 4 fold, chon, OOS.
    Thong ke T = Sharpe ngay OOS; p MOT phia = (1 + #{T* >= T}) / (B + 1) [MO: mot phia vi chi quan tam he co loi].
    B: that 2 000 [MO]; test gia 200. He sinh doi KHONG dich (chi dung cho hoi quy).
5.2 BH q 0,05 tren 4 p (B1).
5.3 DAT = tat ca: (a) tong log ngay cua nam lich > 0 o >= 3/4 nam; (b) Sharpe OOS >= 0,7; (c) maxDD <= 25 %;
    (d) >= 60 lenh OOS; (e) p_BH <= 0,05; (f) bo ceil(5 %) lenh co ln(1+R) thap nhat, tong con lai > 0;
    (g) |rho(ngay he, ngay mua-va-giu)| <= 0,5 HOAC alpha OLS(ngay he ~ 1 + ngay BTC) > 0 voi p bootstrap khoi tuan
    (7 ngay lien tiep, 1 000 luot, p = (1 + #{a* <= 0}) / (nb + 1)) <= 0,05 [MO].
5.4 He sinh doi (B3): P1 = RV7(t) - RV7(t-24h), P2 = RV30, P3 = -(ln C_t - ln C_{t-24h}); RV = std ln loi suat 1 gio cua nen
    da dong <= t, nam hoa; z90 nhu R2 (2 160 gio, >= 720, shift 1); z90c cat +-5. Cap: f17 <-> P1, f01 <-> P2,
    f06 <-> P3; to hop sinh doi = {P1, P2, P3} (khong co ban gia cho f08) [MO]. Cung khuon WFO, B = 0.
    "Options them thong tin" = he options DAT (5.3) VA alpha OLS(ngay he options ~ 1 + ngay he sinh doi) > 0, p <= 0,05
    (bootstrap khoi tuan nhu 5.3g).
5.5 ETH (B4, mo ta): cau hinh tung nam + DAU train cua BTC ap cho ETHUSDT voi dac trung ETH tuong ung; nguong tinh tren
    |diem ETH| [MO: dau lay tu BTC, khong hoc lai tren ETH]. Bao Sharpe, lai tung nam, so lenh, maxDD.
5.6 Bao kem: mua-va-giu BTC (Sharpe, maxDD, lai) cung cua so; he long hien tai (mo ta) - CHUA lam (vong 2).

## 6. Ket qua GIA (fakegen.py) - de do dung co / cong suat
6.1 Luoi gio 2020-01..2025-12; r = sigma_t x eps_t + drift + bu crash + crash; sigma_t = DVOL THAT(t)/100/sqrt(8760) x 0,9
    x exp(0,2 u_t - 0,02), u AR(1) 0,995; eps t(4) chuan hoa; ETH: eps = 0,8 eps_BTC + 0,6 doc lap, sigma tu DVOL ETH.
    Ngay sap: xac suat 1/200 / ngay, giam 8-20 % trong 6 gio (ETH x 1,2), bu bang drift duong de ky vong = 0.
    Funding gia 0,01 % moi 8 gio (long tra). High / low = max/min(open, close) x exp(+-|N| x 0,6 sigma).
6.2 Kich ban null: N1 khong drift; N2 drift +0,5 log/nam; N3 AR(1) 0,05 tren eps gio; N4 drift theo nam giong BTC
    (2020 +1,0; 2021 +0,5; 2022 -0,9; 2023 +0,9; 2024 +0,8; 2025 -0,1).
6.3 Co hieu ung: N2 + beta x sigma_t x z90c(BTC_f17)(t) cong vao loi suat gio t -> t+1; beta hieu chinh (4 seed) cho IC
    h24 ~0,05 (beta 0,0132) va ~0,08 (beta 0,0285); IC thuc tung lan ghi trong ic24_full.

## 7. Danh sach [MO] can MASTER chot (de xuat)
M1 Truot 0,02 %/chieu them phi (de xuat giu); SL khong them truot rieng.
M2 Chieu to hop = dau(diem) (khong nhan dau IC to hop).
M3 Hang xom: 1 bac 1 truc, khong gom chinh no; them dieu kien tong train > 0 va >= 10 lenh train.
M4 Chi so chon = Sharpe ngay train; khong du dieu kien -> dung ngoai ca nam.
M5 Dich vong = dich DAC TRUNG (giu gia), p MOT phia tren Sharpe OOS, seed 20261202, B that 2 000.
M6 Alpha: OLS + bootstrap khoi 7 ngay, p mot phia; tieu chi (g) chi chay khi |rho| > 0,5.
M7 He sinh doi to hop = P1-P3 (f08 khong co sinh doi).
M8 ETH dung dau + cau hinh BTC, nguong tu diem ETH.
M9 Nam OOS tinh theo nam lich cua NGAY (MTM), khong theo nam vao lenh.
M10 Moc dau: z90 DVOL co tu 2021-04-23 => nguong co tu ~2021-07-22; train fold 2022 chi ~5 thang (it lenh, H 168 co the
    < 10 lenh => bi loai boi M3).

## [MASTER CHOT 29/11] (vong 2)
M1-M9 DONG Y nguyen de xuat. Bo sung:
- M4: nam DUNG NGOAI = loi suat 0 va KHONG tinh la nam duong (tieu chi (a) dung "> 0" tren tong log ngay => 0 khong dem).
- M10: GIU nam kiem 2022 nhu khuon goc; ghi han che trong bao cao (report_a2 co dong nhan). Phan vi truot dung cua so hien
  co: 1 095 moc truoc t, toi thieu QMIN = 270 moc (90 ngay) khong NaN.
- To hop = {f17, f01, f06} + f08_vrp30 - DONG Y.
- Tieu chi (f) DOI THEO MASTER: bo ceil(5 %) lenh TOT NHAT (ln(1+R) cao nhat), tong con lai van > 0 (vong 1 code bo lenh
  te nhat - da sua; 41 lan N2 + 39 lan N4 chay truoc khi sua co pass_all = 0, ma bo lenh tot nhat chat hon => khong doi).
- Tieu chi (g): rho + alpha voi mua-va-giu luon tinh de BAO; chi dung xep DAT khi |rho| > 0,5.
LUAT DUNG CO (MASTER dinh truoc): moi kich ban null N1-N5: (i) ti le lan chay co >= 1 he DAT toan bo <= 5 %;
(ii) ti le lan chay co >= 1 he p_BH <= 0,05 <= 7 %. Vi pham => thu DUNG MOT bien the; DEV de xuat bien the DU PHONG
(da co code, CHUA dung): `--shift year` = xoay vong dac trung TRONG TUNG nam lich (2021-04..12, 2022, ..., 2025), moi
khoi do lech rieng deu [720, M_khoi - 720], cung do lech cho moi dac trung (giong P3 cua B1). Van vi pham -> bao MASTER.
N5 (moi): drift theo che do bien dong cua thanh phan bien dong an u (KHONG co trong DVOL / dac trung options, nhin thay
qua bien dong thuc gia): u < 0 => +1,0 log/nam, u > 0 => -1,0 log/nam. La null cho options; he sinh doi (RV) co the co
thong tin that => cung la phep thu cho tuyen bo "options them thong tin".
Toi uu toc do (CHINH XAC, test hoi quy seed 1000 N2: sharpe / p / choice / so lenh trung 0 sai so): nguong to hop tinh
moi (hang, mau dau) mot lan, cat tai cuoi nam kiem. Chay theo khoi hang (CHUNK 201) de RAM < 4 GB khi B = 2 000.
