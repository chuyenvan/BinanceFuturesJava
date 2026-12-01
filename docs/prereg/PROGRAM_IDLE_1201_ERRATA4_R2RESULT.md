# PROGRAM_IDLE_1201 - ERRATA4: ket qua R2 (MASTER, 01/12/2026) - TRUOT, de nghi DUNG chuong trinh

Theo ERRATA3 (7b257f73) muc 6. Nguon: ~/claude_master/w3/idle/out/r2b_cells.csv, r2b_trades.parquet, r2b_events_summary.csv
(claw R2b luot t1, engine code/r2b_engine.py, test 11/11 PASS - MASTER chay lai 13:13 cung PASS).

## 1. Ket qua cua (thr chinh 0,02 %)
- Cua (i) (TB R rong >= +0,10 o >= 3/4 nam 2022-2025): **0 / 36 o dat**. O tot nhat theo so nam dat: SIDEWAY_L_m1.0_k1.5_S1 chi 1 nam
  (2025 +0,140; 2022 -0,152, 2023 -0,075, 2024 -0,206). TB gop 2022-2025 cao nhat trong 36 o: UP_L_m1.0_k1.5_S0 +0,008 R.
- Vi (i) truot o moi o, (ii)-(v) khong con y nghia; theo cach tinh da chot trong BRIEF_R2b, khong o nao can placebo
  (p = 1 cho ca 36 o). Claw chua chay r2b_gate.py (luot ngat do model idle timeout); ket luan khong phu thuoc buoc nay.
- Gop theo nhom (moi m, k, chon coin; thr chinh):
  | nhom | so lenh | TB R | lenh chuyen tiep (khop <= 60' truoc ACTIVE) | TB R chuyen tiep | TB R con lai | % thoat do ACTIVE |
  |---|---|---|---|---|---|---|
  | SIDEWAY long | 83 277 | -0,165 | 7,7 % | -0,457 | -0,140 | 20,5 % |
  | SIDEWAY short | 94 049 | -0,069 | 2,4 % | +0,022 | -0,072 | 13,2 % |
  | UP long | 32 887 | -0,096 | 9,3 % | -0,314 | -0,074 | 24,1 % |
- Do nhay thr 0,05 %: moi o xau hon them 0,01-0,04 R.

## 2. Kiem doc lap MASTER (script rieng /tmp/mau_idle.PVwp/r2bchk.py, doc OHLC goc)
- 8 lenh ngau nhien (seed 20261201, 4 nhom o): cung phut khop 8/8, cung ly do thoat 8/8, gia vao khop (lech <= 2e-7 tuong doi),
  R lech chi do funding (MASTER khong tinh funding): vd THETA -1,0375 vs -1,0370; BCH +0,4620 vs +0,4620; GALA +1,4538 vs +1,4630.
- O UP_L_m1.0_k1.0_S0 nam 2025: claw n 232, TB -0,0009 R; MASTER mo phong lai 230 lenh, TB +0,0051 R (khong funding);
  ly do thoat ACTIVE 98 / TP 64 / SL 41-43 / TIME 27 - khop.
- So su kien (moi coin-gio hop le) trung voi R1 da audit: SIDEWAY 2023 / 2024 / 2025 = 81 943 / 54 106 / 59 319; UP 45 604 / 39 050 / 33 405
  (2022 thap hon R1 vai tram do 24 gio dau 2022 chua du cua so C24).
- Doc engine: dung dac ta (khop qua thr, SL = min(SL, open phut ke), cung phut TP & SL -> SL, phut vao khong TP, ACTIVE -> open T+1',
  het hieu luc min(t+60', T_act+1'), post-only, phi, funding dung dau). Sai lech nho da biet: khi chinh phut cham SL mo cua da duoi SL
  (gap), engine lay min(SL, open phut ke) thay vi open phut do - lac quan rat nho, khong doi ket luan.

## 3. Dien giai (rui ro / bai hoc)
- Chon nguoc (adverse selection) xac nhan: lenh mua limit duoi band khop chu yeu khi gia dang di xuong; nhom khop ngay truoc khi coin
  chuyen ACTIVE (bat dao roi) mat -0,46 R / lenh (SIDEWAY long). Ngay ca bo lenh chuyen tiep, phan con lai van am (-0,14 R).
- Short tren band trong SIDEWAY gan hoa nhung van am sau phi; UP long m=1,0 quanh 0. Khong co nhom nao du canh de qua cua.
- Khong tune them (cam theo prereg). Chuong trinh PROGRAM_IDLE dung o R2 theo luat dung som; R3-R5 KHONG chay.
- Neu owner muon thu huong khac cho thoi gian IDLE, can prereg MOI (khong dung lai du lieu R2 de chon tham so).
