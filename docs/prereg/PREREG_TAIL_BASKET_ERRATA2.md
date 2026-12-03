# PREREG_TAIL_BASKET ERRATA2 (03/12/2026) - owner mo lai nhanh F1 (ro), lam lai tung buoc, doi chung TAT DINH - MASTER

## 0. Ly do
- Owner 03/12: y tuong ro + thoat theo ROI tong chua tung duoc chay truc tiep; yeu cau lam lai tung buoc, chin chu, khong dung chon ngau nhien.
- MASTER nhan loi thiet ke: F1 bi dong boi T-A (tan suat duoi S1 vs coin vol khop) - day la phep do THAY THE, khong do loi nhuan cua ro. Dong F1 tu T-A la qua tay.
- Day la mo lai theo quyet dinh owner SAU khi da thay T0 (ghi ro, khong che). Luoi F1 54 cau hinh giu NGUYEN nhu eec149c2, khong them/bot.
- Bang chung T0 da biet truoc (t0_basket_desc, 451 phut PASS chong lan): ro top-10 tai phut PASS co ret 1 ngay TB +4,3 %, median max MTM 14d +18,9 %.
  Day chu yeu la EDGE THOI DIEM cua he hien tai (mua luc sap) -> ro KHONG phai alpha doc lap; cau hoi dung la: ro + thoat ROI tong co TOT HON X14 tren CUNG dot vao hay khong.

## 1. Doi chung - bo ngau nhien, thay bang tat dinh
- (C-X14) He X14 that (printDone A1) tren CUNG dot: PnL cac lenh A1 mo trong [t_dot, t_dot+6h). Doi chung CHINH.
- (C-TIME) Thoi diem khong gate: top-N S1 luc 12:00 UTC cac ngay khong co PASS +-6h (tap E_s1n T0, tat dinh), cung luat ro.
- (C-SEL) Chon coin khong theo S1: tai cung phut dot, voi moi coin trong ro lay coin GAN NHAT ve vol24 (cung phut, khac coin, khong thuoc top-24 S1; hoa thi chon theo ten sym A-Z) -> ro vol khop tat dinh.
- (C-BTC) Giu BTC cung cua so.
- Placebo ngau nhien 200 lan cua prereg goc: BO (thay bang C-SEL tat dinh).

## 2. Buoc B1 - MO TA DOT (khong tham so chien luoc, khong cua)
- Dot = phut PASS dau tien cach PASS truoc >= 6h (luat F1 goc). Liet ke moi dot DEV (2021-07..2024-06-16): t, so phut PASS trong 6h, top-24 S1, nam.
- Moi dot x N {5;10;20}: duong MTM ro deu 14 ngay (close 1m, delist = close cuoi), max MTM, thoi diem dat +5/+10/+20 %, MAE truoc khi dat.
- C-X14 tren tung dot: so lenh, tong margin, PnL, ROI/margin. C-TIME, C-SEL, C-BTC cung thong ke.
- Bao cao theo nam 2021H2/2022/2023/2024H1. KHONG chon cau hinh o B1.

## 3. Buoc B2 - F1 54 cau hinh (sau khi MASTER audit B1)
- Luat giu nguyen eec149c2 muc 3: N {5;10;20} x TP {5;10;20 %} x T {3;7;14 ngay} x SL {khong; -25 %}; vao o phut dot (gia = close phut dot), 1 ro mot luc, phi 0,05 %/chieu, funding that.
- Cua moi cau hinh (Holm tren 54): TB loi nhuan/ro sau phi > 0 va can duoi CI90 (bootstrap theo dot, 2 000, seed 20261202 - chi la bootstrap thong ke) > 0 o MOI ky 2022, 2023, 2024H1;
  VA vuot C-X14 tren cung dot (ROI/margin), VA vuot C-TIME, VA vuot C-BTC; maxDD chuoi ro <= 30 %. C-SEL bao cao (S1 co gop gia tri hay khong), khong phai cua.
- Dat -> Java sim (chung von voi he hay sleeve rieng: quyet sau, prereg rieng) -> VALIDATION (may) -> HOLDOUT 2026.

## 4. Han che ghi truoc
- So dot doc lap it (~100 trong DEV, T0 n_days 105) -> CI rong; ky 2022 (bear) la ky kho.
- Ro va X14 vao cung luc -> neu chay that se tranh von voi he; B2 chi so sanh, khong cong don.
