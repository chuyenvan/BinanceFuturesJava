# PROGRAM_IDLE_1201 - ERRATA7: ket thuc pha D1 (DEV) - MASTER, 01/12/2026 - DE NGHI DUNG han

## 1. D1b (claw, DEV 2022-01..2024-06, ~/claude_master/w3/idle/D1b_REPORT.md, out/d1b_variants.csv)
- 438 bien the theo ERRATA6 muc 2: B1 band sau 54, B2 reclaim 36, B3 huy theo toc do 24, B4 cu giam BTC 24, B5 luoi thoat 288, B6 lop huy EW 12.
  1 394 987 trade (truoc fix B4). Test engine 5/5 + test B4 4/4 PASS. O goc qua engine moi = 2 986 / -0,13605 (trung R2/D1a).
- Trung vi TB R theo co che: B1 +0,011, B2 -0,092, B3 -0,062, B4 -0,121 (sau fix), B5 -0,050, B6 -0,083.
- Sau fix: 3 / 438 dong CI duoi > 0 (it hon muc ngau nhien ~11); **0 / 438 dong dong thoi TB R > 0, CI duoi > 0, duong ca 2022 / 2023 / 2024H1**.
  Gan nhat: B4_UP_L_m1.0_k1.0_S0 n 417, +0,119, CI [-0,001; +0,242], 2022 -0,056; B1_SIDEWAY_L_m2.5_*_S1 n 60, am 2024H1.

## 2. Loi phat hien khi audit + xu ly
- LOI NHIN TRUOC B4: dieu kien BTC 15' dung btc15[am] = close CUA CHINH phut khop (sau thoi diem khop toi 59 s). Kiem doc lap: 27 % lenh
  B4_UP_L_m1.0_k1.0_S0 khong thoa dieu kien khi tinh nhan qua. Sua: btc15[am-1] + test ca BTC giam dung phut khop (CHOICES_D1b MO-D1b-11).
  Sau sua, MASTER kiem lai: 100 % lenh B4 co BTC 15' nhan qua <= -0,3 %. So dong CI duoi > 0 cua B4: 1 -> 0.
- B2 reclaim: claw kiem close phut k (k boi so 15 tinh tu t) roi vao open phut k+1 - lech 1' so voi "close tick 15'" nhung nhan qua; chap nhan.
- B1: 30 lenh mo phong lai doc lap, 29/30 trung phut khop + ly do thoat (lech R <= 0,035 do funding).

## 3. Ket luan
- Tong so cau hinh da thu cho ho IDLE: 36 o R2 (x 2 thr) + 460 nhom D1a + 18 dong lenh nguoc + 438 bien the D1b. Khong cau hinh nao
  vuot nguong DEV da chot; so dong "dep" deu o muc ngau nhien.
- Gia thuyet "cu giam he thong" (UP long chi khi BTC cung giam) la quan sat da bi do tim (snoop) tu D1a tren chinh DEV; du ket qua DEV
  khong dat (am 2022) => KHONG dua vao VALIDATION.
- **De nghi DUNG han PROGRAM_IDLE.** Khong chay VALIDATION / HOLDOUT cho ho nay. Mo lai chi khi co du lieu / co che khac han
  (vd du lieu order book / thanh ly de tranh chon nguoc) kem prereg moi va owner duyet.
