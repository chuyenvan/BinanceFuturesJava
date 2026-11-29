# PROGRAM_OPT_1128 - ERRATA4 (29/11/2026, TRUOC khi tong hop ket qua phan thuc te B2 / B3)

Viet boi MASTER. Trang thai luc commit: bo chay phan thuc te cf_b da chay that va da duoc kiem TOAN VEN (cf_rows.parquet
sha256 ed84a9fc..., 459 382 dong, bo (arm 7 %, gap 3 %) trung G0 tuyet doi); CHUA ai tong hop hieu qua theo bo tham so;
code phan tich (~/claude_master/w3/opt/b/an/) moi chi chay tren KET QUA GIA (khung that: 196 ngay, 6 817 cum, 118 tuan).
Cong khai: MASTER da doc ket qua phep quet A1 / B1 (ERRATA3) khoang 12:50 ngay 29/11, TRUOC khi commit errata nay. Moi
lua chon duoi day da duoc co dinh truoc do trong CHOICES_AN.md muc "[MASTER CHOT 29/11]" va test/an_family.json
(sha256 65f18298b5f038262c88f3a8a96c1a69cc5cabbe366960afec7e3f67230fab5a; DEV dien co hoc theo luat), tru muc J6 (do nhay cua ho R) - o do MASTER chon phuong an CHAT hon.
Errata nay cu the hoa / thay the E4, E5 (ERRATA1) va F9 (ERRATA2) o phan phan tich.

## J1. Don vi va bien
- Cum duy nhat (symbol, phut vao leg dau), tru tap loai HOP 79 cum (ERRATA3 H7) => 6 817 cum, van du 196 ngay UTC.
- Ket qua cum cua bo c = trung binh cot ret (= pnl / von toi da) qua cac seed co cum; Delta_c = ret_c - ret_G0 (G0 trong
  cf_rows, funding Vision). D_d(c) = trung binh deu Delta_c cac cum trong ngay d.
- Bo: 14 bo trailing khac goc (arm {3, 5, 7, 10, 15} % x gap {2, 3, 5} % tru (7, 3)); 3 muc DCA nong (-10 / -20 / -30 %)
  khop OPEN nen ke = CHINH; 3 muc khop CLOSE = can tren, bao kem, khong vao ho nao.

## J2. Ho CHINH "WFO" (2 phep)
Voi nam kiem Y trong {2023, 2024, 2025}: c*_Y = bo co trung binh D_d train (cac ngay nam < Y) cao nhat - rieng 14 bo
trailing, rieng 3 muc DCA OPEN. Thong ke = trung binh D_d(c*_Y) gop 139 ngay kiem. Nam 2023 chi co 57 ngay train (ghi ro
khi bao cao). Nhat quan: dau tung nam kiem = dau gop o >= 2/3 nam. BAC-1 = q <= 0,05 (BH 2 phep) va nhat quan va qua J5.

## J3. Ho KHAM PHA "U" (17 phep = 14 trailing + 3 DCA OPEN; BH rieng q <= 0,10)
Thong ke T(c) = trung binh deu theo NGAY cua D_d(c). Nhat quan: dau trung binh tung nam 2022..2025 = dau toan mau o
>= 3/4 nam. Bao kem, KHONG xep bac: trung binh trong so theo cum, chenh PnL tong theo seed va theo nam (duoi null trung
binh theo cum khong bang 0 khi ket qua phu thuoc so cum ngay: 97-100 % lan chay null co p <= 0,05).

## J4. Ho "R" - tuong tac voi che do options (15 phep; BH rieng q <= 0,05)
5 dac trung chinh BTC (f01 dvol, f17 dvol_chg24, f08 vrp30, f21 term72, f06 skew_m; F_d dinh nghia nhu B1 - ERRATA3 H1)
x 3 tuong phan ngay: C_arm = TB D 6 bo arm {10, 15} % - TB D 6 bo arm {3, 5} %; C_gap = TB D 5 bo gap 5 % - TB D 5 bo
gap 2 %; C_dca = TB D 3 muc DCA OPEN. Thong ke = IC Spearman(F_d, C_d) tren ngay F_d khong NaN; suy dien P3 (ERRATA3 H1,
B = 2 000, seed 20261130); nhat quan >= 3/4 nam 2022..2025.

## J5. Phep suy dien cho U va WFO - chon theo luat dat truoc
Luat (nhu ERRATA3 H2): phep phai co ti le "lan chay null co >= 1 BAC-1" <= 12 % o MOI kich ban null (11 kich ban:
iid; tuong quan cung ngay; AR(0,3) ngay; ngay sap; phu thuoc so cum ngay; lech + duoi day; phuong sai theo thoi ky; tron;
lech manh hai chieu; AR(0,5) ngay); nhieu phep dat thi chon cong suat cao nhat, chenh <= 3 diem thi uu tien ti le te nhat
thap hon; ho U thu q 0,10 truoc, ho WFO va R theo ket qua do. Ung vien: t thuong, t HAC (Newey-West 5 ngay), dao dau
theo TUAN lich, dao dau tuan + thong ke t HAC (flipwk_t), bootstrap khoi tuan phan tang studentize.
Ket qua (300-1 000 lan chay moi kich ban, B = 500), ti le te nhat:
- U q 0,10: t HAC 15,6 %; dao dau tuan 25,0 %; flipwk_t 9,7 % => chon flipwk_t, q 0,10 (phep duy nhat dat).
- WFO q 0,10: khong phep nao dat; q 0,05: t HAC 10,0 %, flipwk_t 8,7 % cung dat, cong suat chenh 2,3 diem => flipwk_t.
- R: P3 q 0,10 te nhat 13,3 % => q 0,05 (6,0 %).
flipwk_t: moi luot dao dau D cua CA tuan lich (cung dau cho moi ngay va moi bo trong tuan), thong ke = t HAC 5 ngay;
ho WFO dao dau roi lam lai ca quy trinh; B = 2 000, seed 20261201. Gia dinh: phan phoi D theo tuan doi xung quanh 0 duoi
null (kich ban lech manh hai chieu van dat; kich ban quyet dinh la AR(0,5)).

## J6. Do nhay voi 79 cum bi loai (BAT BUOC)
Chay lai moi ho voi 79 cum duoc gan Delta = phan vi 5 % cua Delta cum cung bo, va lan nua voi phan vi 95 %. Ho U / WFO:
BAC-1 chi giu khi o phep gan BAT LOI (5 % neu hieu ung duong, 95 % neu am) ket qua khong doi dau va p <= 0,05. Ho R
(huong bat loi khong xac dinh): yeu cau CA HAI phep gan cung dau va p <= 0,05. Bo theo tung bo (chi loai cum ma chinh bo
do thieu du lieu): mo ta.

## J7. Cach doc ket qua
- BAC-1 o ho WFO = bo tham so chon theo qua khu thang G0 ngoai mau o muc cum => mo B4 (xac nhan bang sim Java toan he:
  von, so vi the dong thoi, phi) cho dung bo do. Muc cum KHONG phai loi nhuan he: leg DCA them chua lam tron stepSize,
  khong tinh gioi han von / K.
- Dat o ho U hoac R = gia thuyet; bao cao day du co hieu ung + nam; KHONG tu dong mo buoc sau.
- FAMILY2B (sim Java, 24 o tham so, da dong: 0 o dat) la bang chung da co ve trailing o muc he; ket qua muc cum o day
  phai doc cung voi no.
- Khong them bo, tuong phan, dac trung hay phep kiem sau khi thay so that.

## J8. Cong suat (do tren ket qua gia)
- U (flipwk_t, q 0,10): 80 % khi hieu ung ~0,27 x do lech chuan NGAY cua D (kich ban tuong quan cung ngay); o kich ban
  tron (AR + ngay sap + phuong sai theo thoi ky) hieu ung 0,16 x do lech chuan ngay chi dat <= 66 %.
- WFO (q 0,05): trailing 30 / 56 / 94 %, DCA 60 / 86 / 100 % tai hieu ung 0,16 / 0,22 / 0,32 x do lech chuan ngay.
- R (P3, q 0,05): 80 % o IC ngay ~0,27-0,32.
Quy ra diem % loi suat moi cum can do lech chuan that cua D: bao cung bang ket qua. Tuc chi thay duoc hieu ung LON so
voi nhieu ngay; "khong thay gi" khong loai tru hieu ung nho.
