# PROGRAM_IDLE_1201 - ERRATA6: ket qua D1a (DEV, da audit) + danh sach bien the D1b - MASTER, 01/12/2026

## 1. D1a (DEV 2022-01..2024-06, claw, ~/claude_master/w3/idle/D1a_REPORT.md) - da audit
- Moc DEV dung: moi script assert ts < 2024-07-01, lenh t <= 2024-06-28 23:00; max exit 2024-06-29 17:37.
- MASTER kiem doc lap (/tmp/mau_idle.PVwp/d1chk*.py): TB R SIDEWAY_L_m1.0_k1.0_S0 DEV n 2986 / -0,1360 (trung);
  BTC 15' tai phut khop lech toi da 9,5e-8 voi F6 cua claw, TB R ngu phan vi UP_L_m1.0 +0,137 / +0,079 / +0,046 / -0,051 / -0,180 (trung, lech nhe o bien bin);
  40 lenh nguoc mo phong lai: 40/40 cung ly do thoat, lech R <= 0,04 (do funding MASTER bo qua).
- Ket qua: 3/460 nhom ngu phan vi co CI duoi > 0 (it hon muc ngau nhien ~11) - deu o UP_L_m1.0. SIDEWAY long am o MOI nhom cua MOI dac trung
  (tot nhat -0,007) => khong bo loc nao (OI, taker, BTC, toc do, ER24, khoang cach...) cuu duoc mua limit trong SIDEWAY.
  Lenh nguoc tai phut khop (taker 2 dau): -0,15..+0,04 R, khong dong nao CI duoi > 0.
- Mau hinh duy nhat co ly giai kinh te (chi la gia thuyet, n nho): UP_L_m1.0 tot hon khi BTC cung vua giam (cu giam mang tinh he thong) va
  xau khi coin giam rieng le (thong tin) - don dieu theo BTC 15'. Moi o deu tot dan khi band sau hon (m 0,5 -> 1,0).

## 2. D1b - co che thay the (CHI DEV, cung su kien R2, thr chinh, S0 va S1); so bien the dem vao so lan thu cho DSR sau nay
- B1 band sau: m in {1,5; 2,0; 2,5} x k {0,5; 1,0; 1,5} x 3 nhom.
- B2 vao sau reclaim: gia di qua L(1-thr) trong [t, t+60') roi mot close tick 15' tro lai tren L trong 4h -> vao market (taker, open phut ke);
  SL = entry - R_dist, TP = entry + k R_dist; m {0,5; 1,0} x k {0,5; 1,0; 1,5}; short doi xung.
- B3 huy theo toc do tiep can: huy lenh cho neu log-return 15' <= -v x sd/2 truoc khi khop (sd = do lech 1h), v in {1,5; 3}; m {0,5; 1,0}, k 1,0.
- B4 cu giam he thong: chi tinh lenh long khop khi log-return 15' cua BTC tai phut khop <= -0,3 % (nguong tuyet doi, chot truoc); m {0,5; 1,0}, k {0,5; 1,0; 1,5}.
- B5 luoi thoat tren m {0,5; 1,0}: k {0,5; 1; 1,5; 2} x SL {1; 1,5; 2} x R_dist x time-stop {4h; 24h} (R tinh theo khoang SL).
- B6 lop huy toan thi truong: huy lenh cho + dong vi the khi EW alt log-return 15' <= -0,5 %; ap len o goc m {0,5; 1,0} k 1,0.
- Bao cao moi bien the: TB R, n, CI95 bootstrap ngay, theo nam DEV (2022 / 2023 / 2024H1). Khong chon o day.
- Sau D1b: MASTER + owner chot <= 3 bien the thanh cong thuc dong bang -> VALIDATION chi PASS/FAIL -> HOLDOUT 2026 (owner quyet).
