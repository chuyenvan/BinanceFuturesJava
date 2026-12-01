# PROGRAM_IDLE_1201 - ERRATA5: nhan loi + mo lai o tang DEV (chan doan) - MASTER, 01/12/2026

## 1. Nhan loi (owner chi ra 01/12)
- (a) Nguon du lieu: MASTER cho tai 1m OHLC tu data.binance.vision thay vi dung nguon noi bo da audit (Aerospike test.kline_1m_opt,
  Kaggle vz-*). Kiem doi chieu sau do (script /tmp/mau_idle.PVwp/aspchk7.py): Aerospike Oracle (khoa phut = gio +07) vs file dung o R2,
  4 coin-ngay (FIL 2022-12-14, BCH 2025-09-10, XRP 2024-03-05 - vision; DOGE 2023-04-11 - work_ohlc): o/h/l/c trung 100 % (1440/1440).
  => R2 KHONG bi sai do nguon; nhung tai lai la thua (0,92 GB tren dia 93 %). Tu nay: dung nguon noi bo truoc, Vision chi khi noi bo thieu
  va co ly do ghi lai. LUNAUSDT 2022-05/06 cung khong co trong Aerospike (khoa LUNAUSDT/LUNA) -> khong mat gi.
- (b) Vi pham DATA_GOVERNANCE_PROTOCOL (docs/data, chot 2026-08-24): R1/R2 tinh tren 2022-2025 va MASTER + owner da xem so TUNG O cua
  tang VALIDATION (2024-07-15..2025-12-31) - tang nay chi may duoc cham. He qua: voi ho IDLE, VALIDATION coi nhu DA NHIN; moi bien the
  moi chi duoc coi la dat neu qua VALIDATION (chi bao PASS/FAIL) VA HOLDOUT 2026 (mot lan, owner duyet).

## 2. Ket luan R2 giu nguyen
Ho "dat LIMIT san o band co dinh" (36 o) truot. Nhung tin hieu quan trong: lenh khop bi chon nguoc rat manh (SIDEWAY long -0,165 R/lenh;
khop <= 60' truoc ACTIVE -0,46 R) => SU KIEN KHOP mang thong tin (dong luong / thanh ly). Day la nguyen lieu cho gia thuyet moi, KHONG phai
ly do chinh tham so ho cu.

## 3. Pha D1 - chan doan tren DEV (chi 2022-01-01..2024-06-30; nguoi duoc xem tu do theo protocol)
- Moc cung: moi du lieu doc < 2024-07-01 00:00 UTC; su kien t <= 2024-06-28 23:00 (de 60' + 24h ket thuc truoc moc). Code phai assert.
- Nguon: OHLC da co (da chung minh trung Aerospike), OI/taker/top-trader: ~/vz/out/metrics5m, funding: ~/vz/out/funding, gia 1h/IDLE/che do: out R0/R1.
- D1a (dac trung tai phut khop, nhan qua, chi dung du lieu <= phut truoc khop): F1 toc do tiep can (log-return 15' va 60' truoc khop / sd);
  F2 doi OI 1h, 4h (%), va 4 nhom gia x OI (gia xuong & OI tang = mo vi the moi; gia xuong & OI giam = dong/thanh ly ...);
  F3 taker_ls_vol 30' truoc; F4 toptrader_ls_sum muc + doi 4h; F5 funding gan nhat; F6 BTC 15' va 1h; F7 EW alt 1h (tu out R1);
  F8 gio UTC; F9 sigma_d (tam phan vi theo nam); F10 ER24; F11 khoang cach gia t / band; F12 so gio tu dau che do.
  Bang: TB R, n, CI95 bootstrap khoi ngay theo nhom ngu phan vi cua moi Fi, cho 3 nhom (SIDEWAY_L, SIDEWAY_S, UP_L) x 2 o
  (m1.0_k1.0_S0, m0.5_k1.0_S0), thr chinh, lay tu out/r2b_trades.parquet loc DEV.
- D1a (them): lenh NGUOC tai phut khop ("fade the fill" / breakout): vao nguoc chieu tai gia band, phi taker ca vao va ra (bao thu),
  SL = band +- R_dist ve phia nguoc, TP = k x R_dist, cung luat ACTIVE / time-stop / cung phut -> SL. TB R theo nhom + nam DEV.
- D1b (sau D1a, brief rieng): co che thay the - vao sau khi gia lay lai band (reclaim), huy theo toc do tiep can, band sau hon m 1,5 / 2,
  luoi thoat (k x SL x time-stop), lop huy toan thi truong, loc OI. Chi tren DEV.
- Sau D1: MASTER + owner chot <= 3 bien the thanh CONG THUC DONG BANG (prereg + hash); claw chay VALIDATION chi xuat PASS/FAIL (+DSR);
  PASS -> owner quyet HOLDOUT 2026.
