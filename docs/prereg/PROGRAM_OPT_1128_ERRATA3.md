# PROGRAM_OPT_1128 - ERRATA3 (29/11/2026, TRUOC moi lan chay that cua phep quet A1 / B1)

Viet boi MASTER sau khi do do dung co va cong suat tren KET QUA GIA (khung that: luoi gio dac trung, ngay co cum,
so cum moi ngay; `ret` / `pnl` la so gia sinh tu mo hinh null / co hieu ung cay vao). Tai thoi diem commit nay CHUA co
lan chay nao cua scan_a1 / scan_b1 voi `--real`, chua ai doc lien he giua dac trung va ket qua that. Bo chay phan thuc
te cf_b (kenh B2 / B3) da chay that 29/11 10:02-11:04 va da duoc kiem TOAN VEN (459 382 dong = 20 881 x 22,
n_rows_not_ok = 0); chua ai tong hop hieu qua theo bo tham so; luat phan tich B2 / B3 se nam o ERRATA4, viet truoc khi
tong hop. Errata nay thay the cac cho tuong ung cua R4, R5 (PROGRAM_OPT_1128), E3 (ERRATA1) va F5, F10 (ERRATA2).
Dac ta chi tiet de doi chieu code: `~/claude_master/w3/opt/scan/CHOICES_SCAN.md` muc "DAC TA CHOT"; sha code duoc
audit se ghi trong `docs/result/opt/scan/A1_SCAN.md` truoc khi RUN.

## H1. B1 (loc lenh he long): doi don vi va phep suy dien
Ly do (do tren ket qua gia): (a) dich vong muc CUM lam phep co hi / lo sai co (toi 26 % bao dong gia) vi cum don vao
it ngay; (b) khong phan tang thi nhieu theo thoi ky (57 % so voi 11 %); (c) hoan vi doc lap trong tang long khi ket qua
ngay tu tuong quan.
1. Don vi = NGAY UTC cua phut vao leg dau cua cum DUY NHAT (`clusters_unique`, 6 896 cum, 196 ngay). KHONG ap tap loai
   cua phan thuc te.
2. Ket qua ngay R_d = trung binh `ret` cac cum trong ngay (moi cum = trung binh qua cac seed co cum).
3. Dac trung ngay F_d = gia tri z90 (co hi / lo cho phep co) tai gio quyet dinh k cua cum SOM NHAT trong ngay
   (dong dac trung ts = k chi dung trade < k - 5 phut va nen da dong <= k).
4. IC = Spearman tren cac ngay F_d khong NaN (tinh chinh xac, khong dien 0).
5. Tang = nua nam lich (thang 1-6 / 7-12); tang < 6 ngay gop vao tang truoc.
6. Phep P3: moi luot, moi tang doc lap rut mot do lech nguyen deu trong [1, n_tang - 1] va XOAY VONG dac trung trong
   tang; ket qua giu nguyen vi tri. B = 2 000 luot, seed co dinh 20261130. p hai phia = (1 + #{|T*| >= |T|}) / (B + 1).
7. Nhat quan: dau IC tung nam 2022..2025 trung dau toan mau o >= 3/4 nam.

## H2. Chon P3 va q = 0,05 theo luat dinh truoc
Luat (MASTER dat truoc khi co bang): chon phep co ti le "lan chay null co >= 1 BAC-1 o ho chinh" TE NHAT qua 8 kich
ban null (n1-n7, n6b) nho nhat va phai <= 12 %; nhieu phep dat thi chon cong suat cao nhat tai IC ngay ~0,19 (rho 0,7),
chenh <= 3 diem thi uu tien ti le te nhat thap hon; khong phep nao dat o q 0,10 thi ha q ho chinh xuong 0,05 va do lai.
Ket qua (B = 1 000; 300-1 000 seed moi kich ban):
- q 0,10: khong phep nao dat (te nhat: P1 23,7 %, P2L3 14,7 %, P2L5 13,0 %, P3 14,3 %) => q ho chinh B1 = 0,05.
- q 0,05, ti le te nhat: P1 (hoan vi doc lap) 16,9 % => LOAI; P2L3 (khoi 3) 8,9 %; P2L5 (khoi 5) 7,7 %; P3 8,0 %.
- Cong suat BAC-1 tai IC ngay thuc 0,18, rho 0,7: P3 0,460; P2L3 0,403; P2L5 0,373 => chon P3 (chenh > 3 diem).

## H3. Ho CHINH B1 (6 phep, BH trong ho, BAC-1 = q <= 0,05 va nhat quan)
- 5 phep IC(F_d, R_d) cua dac trung BTC: f01 dvol, f17 dvol_chg24, f08 vrp30, f21 term72, f06 skew_m.
- 1 phep to hop C2r. C2 tren 41 dac trung co cong suat ~0 => chi dung 5 dac trung tren. C2 tho long o kich ban ket qua
  ngay phu thuoc so cum trong ngay (9,7-10,3 % tai muc 0,05) => theo luat dat truoc (thu DUNG MOT bien the; dat <= 7 % moi
  kich ban thi dung, khong thi ha xuong kham pha) dung C2r: ket qua ngay lay phan du Rr_d = R_d - OLS(R_d ~ 1 +
  log(1 + so cum ngay)) trong tung tang. Nam kiem Y trong {2023, 2024, 2025}; train = cac ngay truoc nam Y; trong so =
  IC_train(dac trung, Rr); diem = tong trong so x z90c (NaN -> 0); GIU ngay kiem co diem > phan vi 20 % cua diem train;
  thong ke = trung binh Rr ngay giu tru trung binh Rr moi ngay kiem (gop 3 nam); ca quy trinh lam lai trong moi luot
  P3; nhat quan = cung dau o >= 2/3 nam kiem. Ban bo 10 % va C2 tho: bao kem, khong xep bac.
- Dung co cau hinh chot (P3, q 0,05, 6 phep): ti le lan chay null co >= 1 BAC-1 = 6,7 / 5,3 / 5,5 / 7,0 / 7,3 / 6,3 /
  7,3 / 4,4 % (n1, n2, n3, n4, n5, n6, n6b, n7); C2r p <= 0,05: 3,9-5,7 %.
- FWER (bao kem, khong dung xep bac): min-p Westfall-Young mot buoc trong ho chinh (thay max-T, vi max-T long 12,5-13 %).

## H4. Ho KHAM PHA B1 (121 phep, BH RIENG q <= 0,10 + nhat quan; nhan "kham pha")
41 IC(F_d, R_d) + 41 co hi + 39 co lo (khong co lo cho f16 cua BTC va ETH, theo F4); phep co = trung binh R_d ngay
co = 1 tru ngay co = 0. Dung co do duoc (P3): 5,3-6,7 % lan chay null co >= 1 phep dat.
Phep IC(F_d, P_d) (PnL tong ngay) KHONG vao ho nao: do tren ket qua gia thay long toi 50 % o vai dac trung khi PnL
ngay phu thuoc so cum => chi bao cao mo ta, nhan "khong dung co".
Phan du (thay F10 o muc ngay): OLS z90c ~ [1, log-ret BTC 24 h truoc k, RV7 BTC tai k, so cum ngay]; IC(phan du, R_d)
voi cung cac luot P3, bao canh ho chinh. IC muc cum bang dich vong: chi la cot doi chieu.

## H5. A1 (kenh BTC / ETH): chia ho chinh / kham pha
- Bien phu thuoc: ln(C[t+h] / C[t]) nen 1 gio perp, moc 00 / 08 / 16 UTC, bo moc co nen volume 0; h trong {4, 24, 72, 168}.
- Ho CHINH (20 phep moi ma): 5 dac trung cua H3 x 4 horizon x IC Spearman tren z90 (ETH: 5 dac trung ETH tuong ung,
  ho rieng). BH trong ho; BAC-1 = q <= 0,10 va nhat quan >= 4/5 nam (2021..2025). Dung co: 9,5 % lan chay null co >= 1
  BAC-1; FWER min-p 5 %.
- Ho KHAM PHA (648 phep moi ma): giu nguyen 4 thong ke (IC, thap phan, hi, lo), BH rieng q <= 0,10 + nhat quan.
- Dich vong: do lech nguyen deu [720, M - 720] gio tren luoi 2021-04-01..2025-12-31, cung do lech cho moi dac trung;
  B = 2 000; seed 20261128 (BTC), 20261129 (ETH). Bang mo rong tu 2020-02 cho dac trung khong can DVOL: mo ta, khong FDR.

## H6. Cach doc ket qua (dat truoc)
- BAC-1 o ho CHINH = tin hieu duoc xac nhan trong mau (in-sample 2021-2025; 2026 van la holdout chua mo).
- Dat o ho KHAM PHA = gia thuyet; bao cao day du (co hieu ung + khoang tin cay 90 % bootstrap khoi tuan); KHONG tu dong
  mo buoc sau - MASTER trinh owner quyet. Tong ti le bao dong gia khi doc ca hai ho: B1 <= ~14 %, A1 <= ~20 % moi ma.
- BAC-2 dung mot minh KHONG mang thong tin (87-100 % lan chay null co >= 1 BAC-2) - chi liet ke.
- A2 (he long / short BTC) mo khi ho chinh A1 co >= 1 BAC-1. B4 (xac nhan Java) cho phan loc lenh mo khi ho chinh B1
  co >= 1 BAC-1.
- Khong them dac trung, horizon, nguong, phep kiem sau khi thay so that.

## H7. Tap loai cua phan thuc te (B2 / B3)
Tap loai = HOP excl_trail OR excl_dca = 79 cum duy nhat (toan bo do thieu du lieu de mo phong DCA he o it nhat mot bo),
loai khoi MOI bo. 79 cum nay don vao 22 ngay UTC (phan lon la ngay sap) => loai chung co the lam dep ket qua; ERRATA4
se quy dinh phep do nhay cam bat buoc. So sanh cac bo voi G0 trong cf_rows (G0 dung funding Vision), khong so voi ledger.

## H8. Cong suat (gioi han phai noi kem moi ket luan "khong thay gi")
- B1 ho chinh (196 ngay, q 0,05, P3): cong suat BAC-1 cua mot phep IC = 0,21 / 0,46 / 0,90 tai IC ngay thuc 0,13 / 0,18 /
  0,28; dat 80 % o IC ngay ~0,26. C2r yeu hon phep IC don (BAC-1 0,02 / 0,09 / 0,30 khi 5 dac trung cung chieu voi IC
  moi cai ~0,07-0,10 / 0,11-0,17 / 0,15-0,25). Tuc B1 chi thay duoc hieu ung LON; hieu ung nho co the co that ma khong
  chung minh duoc voi 196 ngay.
- A1 ho chinh: IC nho nhat dat 80 %: h4 ~0,053; h24 ~0,09; h72 ~0,15; h168 ~0,20. Ho 648: ~0,09 / ~0,15 / ~0,24 / > 0,20.
