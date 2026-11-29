# CHOICES_AN - dac ta DE XUAT phan tich B2 / B3 (vong 1, 29/11). Chua cho nao duoc chot; [MO] = MASTER quyet.
Tat ca so trong file nay tu KET QUA GIA tren KHUNG that (196 ngay, 6 817 cum sau khi bo 79 cum loai, 118 tuan lich).

## 1. Don vi va bien (theo khung MASTER)
1.1 Cum duy nhat (sym, t_first) tru tap loai HOP 79 cum (H7; 22 ngay co cum bi loai, nhung KHONG ngay nao mat het cum
    => van 196 ngay). Ngay = ngay UTC cua t_first. Ngay/nam: 2021 24, 2022 33, 2023 51, 2024 50, 2025 38. So cum/ngay:
    min 1, trung vi 29, p90 74.5, max 312. Tuan lich (thu Hai) khong cat qua nua nam (kiem: 0 tuan).
1.2 Ket qua cum cua bo c: ret_c = trung binh qua seed co cum (cot `ret` = pnl / cap_max cua cf_rows); Delta_c = ret_c -
    ret_G0 (G0 trong cf_rows, funding Vision). D_d(c) = trung binh deu Delta_c cac cum trong ngay d.
1.3 Bo: 14 trailing khac goc (T_arm_gap), 3 DCA nong khop OPEN (CHINH), 3 DCA khop CLOSE (can tren, bao kem, khong vao ho).
1.4 Thong ke U: T(c) = trung binh deu theo NGAY cua D_d(c) (CHINH). Bao kem: trong so theo cum (= tong Delta / tong cum),
    chenh PnL tong theo seed + theo nam: MO TA, nhan "khong dung co".
1.5 NHAT QUAN (de xuat, giong B1): U - dau trung binh tung nam 2022..2025 = dau toan mau o >= 3/4 nam (2021 chi 24 ngay:
    khong tinh). WFO - dau tung nam kiem = dau gop o >= 2/3 nam kiem.
1.6 Ho kham pha U = 17 phep (14 + 3 OPEN), BH rieng. Ho CHINH U = 2 phep WFO (trailing 14; DCA 3 OPEN): Y in 2023..2025,
    c*_Y = argmax trung binh D train (ngay nam < Y); thong ke = trung binh D_d(c*_Y) gop cac ngay kiem (139 ngay).

## 2. Ung vien suy dien (cai dat code/anlib.py Infer)
- iid_t: t thuong, p chuan. - hac5: t Newey-West Bartlett L = 5 ngay giao dich, p chuan.
- flipwk: dao dau D theo TUAN lich (cung dau cho moi ngay + moi bo trong tuan), thong ke = trung binh. Ho WFO: dao dau CA quy
  trinh (chon lai c* tren du lieu da dao). - flipwk_t: nhu flipwk nhung thong ke = t HAC5 (studentize).
- bootwk_t: bootstrap khoi tuan PHAN TANG nua nam, studentize bang se khoi, t* can giua tai trung binh mau.
- Ho WFO voi iid_t / hac5 / bootwk_t / flipwk_t: suy dien CO DIEU KIEN tren chuoi ngay kiem cua c* (chon chi dung ngay
  truoc nam kiem). flipwk: dao dau ca quy trinh.

## 3. Bo sinh ket qua gia (anlib.gen) - Delta muc cum (N, 20)
Delta = sqrt(rho) x nhan to NGAY (chung, arm, gap, dca; 4 nhan to) . tai + sqrt(1 - rho) x nhan to CUM (4) . tai + 0,4 x rieng
tung bo. Tai: chung 0,6 + 4|arm - 0,07| + 8|gap - 0,03| (DCA 0,5 + x); arm (arm - 0,07)/0,08; gap (gap - 0,03)/0,02; dca x/0,3.
rho = 0,35 (n1: 0). Kich ban null (E = 0 theo trong so NGAY, moi bo): n1 iid; n2 tuong quan cung ngay; n3 AR(0,3) theo ngay;
n4 ngay sap (5 % ngay -4 sd, con lai bu => lech am); n5 phu thuoc so cum ngay (trung binh +0,6 z, phuong sai x(1 + 0,5|z|),
z = log(1 + n) can giua theo ngay => trong so CUM KHONG con trung binh 0); n6 lech + duoi day (lognormal + t3);
n7 phuong sai theo thoi ky (x2,5 nam 2022 va 2025H2, x0,6 con lai); n8 tron (AR + sap + n_ngay + phuong sai thoi ky).
Hieu ung: cay delta (don vi Delta) vao T_0.1_0.05 va D_0.2_next_open. Doi don vi: o n2 sd cum T_0.1_0.05 = 1,42, sd D_d = 0,93;
o n8: 3,26 / 1,93 (DCA 0,2: 1,04 / 0,68 va 2,31 / 1,36).

## 4. Ket qua dung co vong 1 (300 lan chay / kich ban, B = 500; % lan chay null co >= 1 BAC-1; sai so MC ~ +-1,7 diem tai 10 %)
Xem logs/size_A.json, size_B.json (bang trong bao cao). Tom tat (te nhat qua 8 kich ban):
| ho | q0 | iid_t | hac5 | flipwk | flipwk_t | bootwk_t |
|---|---|---|---|---|---|---|
| U 17 | 0,10 | 23,0 | 9,3 | 12,3 | 7,0 | 17,3 |
| U 17 | 0,05 | 12,0 | 6,0 | 5,3 | 4,0 | 8,7 |
| WFO 2 | 0,10 | 25,3 | 17,0 | 17,7 | 13,3 | 22,0 |
| WFO 2 | 0,05 | 18,7 | 10,0 | 9,3 | 7,7 | 15,0 |
Kich ban te nhat gan nhu luon la n3 AR(0,3) (tu tuong quan ngay) - iid_t va bootwk_t long o do.

## 5. Cho MO can MASTER chot
[MO-1] Phep suy dien: theo luat (<= 12 % moi kich ban; q 0,10 truoc): ho U -> flipwk_t hoac hac5 (ca hai dat o q 0,10);
       ho WFO -> khong phep nao dat o q 0,10 => q 0,05: flipwk_t / flipwk / hac5 dat. Chon theo cong suat (logs/power_*.json).
       De xuat: flipwk_t cho ca hai ho (dung co tot nhat, mot phep cho ca hai) neu cong suat khong kem > 3 diem.
[MO-2] Gia dinh doi xung cua dao dau: dao dau chi dung khi phan phoi D tuan doi xung quanh 0 duoi null; n4 / n6 (lech) van
       dat, nhung neu MASTER muon them kich ban lech manh hon (vd ngay sap -8 sd) thi do lai.
[MO-3] B that = 2 000 (vong 1 dung 500), seed co dinh 20261201 (flip / boot), 20261202 (ngay kiem WFO).
[MO-4] Trong so cum (bao kem): o n5 trung binh theo cum KHONG = 0 duoi null theo ngay => chi la mo ta.
[MO-5] Do nhay 79 cum loai (chon 1-2): (a) gan cho cum bi loai Delta = phan vi 5 % (va lan 2: 95 %) cua Delta cum cung bo,
       chay lai ca ho, bao ca hai dau; (b) voi moi bo chi bo cac cum ma CHINH bo do bi miss_dca / bars_end (tap khac nhau
       giua bo - lech chon mau, chi mo ta). De xuat (a) bat buoc + (b) mo ta.
[MO-6] Don vi cong suat: power tinh theo don vi Delta GIA; quy ra diem % ret / cum can sd that cua Delta (la so lieu ket qua)
       => de xuat: bao sau khi mo khoa, cung bang, duoi dang "hieu ung nho nhat dat 80 % = k x sd_ngay that".
[MO-7] Rang buoc WFO 2023: train chi co 57 ngay (2021H2 + 2022). Giu hay bat dau kiem tu 2024 (2 nam kiem)?
[MO-8] DCA CLOSE: chi bao kem (khong vao ho), cung phep suy dien.
[MO-9] Phan R (vong 2): C_arm, C_gap, C_dca theo dinh nghia MASTER; F_d nhu B1; P3 dayperm (import nguyen trang); 15 phep BH;
       nhat quan >= 3/4 nam. Can do dung co rieng vi C_d la hieu cua cac D co nhan to chung (n5 / n8 co the long).

## 6. Cong suat vong 1 (200 lan chay / o, B = 500; % lan BAC-1 dung bo bi cay; delta don vi Delta gia)
U (q 0,10) bo trailing T_0.1_0.05 (sd ngay 0,93 o n2 / 1,93 o n8):
| kich ban | phep | 0,05 | 0,10 | 0,15 | 0,20 | 0,30 |
|---|---|---|---|---|---|---|
| n2 | hac5 | 4 | 14 | 38 | 69 | 98 |
| n2 | flipwk_t | 2 | 10 | 28 | 60 | 96 |
| n8 | hac5 | 2 | 2 | 6 | 12 | 36 |
| n8 | flipwk_t | 2 | 2 | 4 | 9 | 32 |
U (q 0,10) DCA D_0.2_next_open (sd ngay 0,68 / 1,36): n2 hac5 6/28/70/94/100, flipwk_t 4/18/54/88/100; n8 hac5 2/8/14/22/54,
flipwk_t 1/6/10/18/50. WFO (q 0,05) trailing: n2 hac5 4/13/34/61/96, flipwk 2/12/30/60/95, flipwk_t 2/10/30/56/94; n8 <= 31 %
tai 0,30. WFO DCA: n2 hac5 8/31/64/91/100, flipwk_t 7/26/60/86/100; n8 hac5 66 %, flipwk_t 60 % tai 0,30.
=> 80 % dat o khoang 0,27 x sd ngay cua D (n2) cho ca trailing va DCA; o n8 (tron, phuong sai thoi ky + sap) can > 0,15 x sd
ngay ... thuc te > 0,3 don vi (khong dat trong luoi). Chi phat hien duoc hieu ung LON so voi do nhieu ngay.
Theo luat "nhieu phep dat thi chon cong suat cao nhat (chenh > 3 diem)": U -> hac5 (cao hon flipwk_t 4-16 diem o n2;
dung co te nhat 9,3 % o q 0,10). WFO q 0,05 -> hac5 / flipwk / flipwk_t chenh <= 5 diem; hac5 dung co te nhat 10,0 %
(sat nguong 12 % - MC +-1,7). [MO-1] MASTER chot: de xuat hac5 cho U, flipwk_t cho WFO (an toan dung co hon, mat <= 5 diem).

## [MASTER CHOT 29/11]
1. Chon phep THEO DUNG LUAT: trong cac phep dat <= 12 % o MOI kich ban, chon cong suat cao nhat; chenh <= 3 diem thi uu tien
   ti le te nhat thap hon. Truoc khi chot: them n9 (D lech manh, hai chieu: n9a / n9b) va n10 (AR(0,5)); 1 000 lan chay cho
   kich ban quyet dinh; cong suat WFO q 0,05 cho 3 phep (n2 + n8). Ho U: q 0,10 (khong phep nao dat thi 0,05); WFO: q 0,05.
   Khong phep nao dat o q 0,05 => bao, MASTER quyet.
2. Do nhay 79 cum: (a) gan phan vi 5 % / 95 % Delta cung bo = BAT BUOC bao kem moi phep; BAC-1 chi khi khong doi dau va
   p <= 0,05 o phep gan BAT LOI (5 % neu hieu ung duong, 95 % neu am); (b) bo theo tung bo = mo ta.
3. Cong suat theo diem % ret: bao sau khi mo khoa.
4. WFO giu nam kiem 2023-2025 (ERRATA1 E4); 2023 chi co 57 ngay train - ghi ro trong bao cao.
5. B that = 2 000.

## Bo sung vong 2 (DEV)
C10 n9a / n9b (anlib._skew_strong): 4 % gia tri +12 (n9a) / -12 (n9b), con lai bu => TB 0, chuan hoa sd 1; ap ca nhan to ngay
    va nhan to cum. n10: nhan to ngay AR(0,5).
C11 Phan R: F_d theo DUNG B1 = dayperm.DayFrame tren TOAN BO 6 896 cum duy nhat (cum som nhat cua ngay, KHONG bo 79 cum) -
    ngay trung 196 ngay cua tap chinh (assert). Hoan vi P3 = DayFrame.perms(B, 20261130, True, 'P3') (dayperm nguyen trang).
    C_arm: 6 bo arm {.10,.15} - 6 bo arm {.03,.05}; C_gap: 5 bo gap .05 - 5 bo gap .02; C_dca: TB 3 DCA OPEN. IC = Spearman
    (scanlib.spearman_rows) tren ngay F_d khong NaN (f06 skew_m: 15 ngay NaN). 15 phep BH; nhat quan >= 3/4 nam 2022-2025.
C12 [MO-R1] Do nhay phan R: "bat loi" khong xac dinh mot chieu cho IC => run_an yeu cau CA HAI (gan 5 % va 95 %) cung dau +
    p <= 0,05. MASTER xac nhan hoac chon mot chieu.
C13 Trong so theo cum (bao kem): T_w = tong Delta / tong cum; p HAC5 tren chuoi ngay (S_d - T_w n_d) / TB n_d. Khong xep bac.
C14 Duong that (run_an.py --real): doc cf_rows cot seed, ukey, cfg, ok, ret, pnl, t_first; assert 459 382 dong, ok het; ret cum
    = TB qua seed; Delta = ret_c - ret_G0; manifest sha (cf_rows ed84a9fc..., feat_hourly dc3d22d5... assert tien to) truoc khi doc.
    Tu choi neu test/an_family.json chua chot (cand / q0 null). Mo ta PnL tong theo seed / nam: nhan "khong dung co".

## 7. Ket qua vong 2 (KET QUA GIA; logs/SUMM_AN.md, size2_*.json, power_*.json)
Dung co (% lan chay null co >= 1 BAC-1; 1 000 lan chay: n3 n4 n6 n9a n9b n10; 300: n1 n2 n5 n7 n8; B = 500):
| ho | q0 | hac5 | flipwk | flipwk_t | te nhat o |
|---|---|---|---|---|---|
| U 17 | 0,10 | 15,6 | 25,0 | 9,7 | n10 AR(0,5) |
| U 17 | 0,05 | 9,5 | 18,2 | 5,7 | n10 |
| WFO 2 | 0,05 | 10,0 | 15,4 | 8,7 | n10 / n6 |
| R 15 (P3) | 0,10 / 0,05 | 13,3 / 6,0 | | | n3 |
AR(0,5) (n10) lam hong hac5 / flipwk o ho U; flipwk_t (dao dau tuan + studentize HAC5) on dinh nhat.
Ap luat: U -> flipwk_t, q 0,10 (phep duy nhat dat). WFO -> q 0,05: hac5 + flipwk_t dat; cong suat TB luoi 33,6 / 31,3 %
(chenh 2,3 <= 3 diem) => flipwk_t (te nhat 8,7 < 10,0). R -> P3 q 0,10 KHONG dat (13,3 %) => q 0,05 (te nhat 6,0 %).
=> test/an_family.json da dien theo luat (DEV ap co hoc; MASTER xac nhan).
Cong suat (delta / IC cay vao, 200 lan chay): U flipwk_t q 0,10: 80 % tai ~0,27 x sd ngay D (n2), n8 < 66 % tai 0,30 don vi.
WFO q 0,05 (vong 1 power_n2/n8, M): flipwk_t n2 trailing 2/10/30/56/94, DCA 7/26/60/86/100 % tai delta 0,05..0,30.
R (P3 q 0,05; cay vao BTC_f01 -> C_arm va C_dca): IC thuc 0,17 / 0,25 / 0,39 -> cong suat 26 / 62 / 100 % (n2, C_arm);
n8: IC 0,20 / 0,30 / 0,46 -> 25 / 72 / 100 %. C_dca: IC 0,17 / 0,28 -> 31 / 90 % (n2). => 80 % o IC ngay ~0,27-0,32
(tuong duong B1: IC ~0,26).
Trong so theo cum (CW, HAC, 17 phep, p <= 0,05 khong BH): 23-39 % lan chay null co >= 1 phep p <= 0,05 (ky vong ~58 % neu
doc lap), n5 / n8: 97-100 % vi trung binh theo cum KHONG = 0 khi ket qua phu thuoc so cum ngay => CW chi la MO TA.

## [MASTER CHOT 29/11 - A1_AN] WFO flipwk_t = suy dien CO DIEU KIEN (giu c*_Y, dao dau tuan chuoi ngay kiem) - xem ERRATA4A (commit e460d101); code khong doi.
