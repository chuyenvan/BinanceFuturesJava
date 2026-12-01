# PROGRAM_IDLE_1201 - ERRATA2: prereg pha R1 (che do thi truong trong IDLE) - MASTER, 01/12/2026

Viet TRUOC khi tinh bat ky so R1 nao. R1 = MO TA + cua kha thi; KHONG co PnL, KHONG co loi suat co huong sau tin hieu.
Ke thua: PROGRAM_IDLE_1201.md (1abd89a8), ERRATA1 (973748a8), R0 da audit (ACTIVE = V1 x=1% H=12 muc coin, BUG-M1 da sua).

## 1. Du lieu + moc thoi gian
- 1m close: res1109/r1_s1/kl + gvz/k2021, cat ts < 2026-01-01. Khong dung OHLCV_1H_v2 cho gia (chi dung cot qv de xep hang, xem 2).
- Diem quyet dinh: moi gio tron t (UTC). Gia tai t = close nen 1m co open_time = t-1 phut. Moi dai luong tai t chi dung gia <= t.
- Ky tinh: 2021-01-01..2025-12-31; bao cao chinh theo nam 2022, 2023, 2024, 2025; 2021 chi bao cao kem (khoi dong nguong).

## 2. Vu tru (co dinh, nhan qua)
- Thang m: top-40 theo tong qv 30 ngay ket thuc o gio cuoi thang m-1 (OHLCV_1H_v2 cot qv; record qv=0 tinh la 0).
  Dieu kien: co gia 1m >= 30 ngay truoc dau thang m; loai index/stable (symbol_lineage_v2 status index, stable/fiat-like).
- KHONG loai theo ngay delist tuong lai (do la nhin truoc). Coin mat du lieu giua thang: tu luc mat thi khong tinh.
- Danh sach vu tru theo thang ghi ra file (de R2/R3 dung lai nguyen ven).

## 3. Chi so + che do thi truong (theo gio, toan thi truong)
- EW alt: I_t = tong luy ke cua trung binh deu log-return 1h cac coin trong vu tru thang do, TRU BTCUSDT (MO-3).
- r72 = I_t - I_{t-72h}. ER72 = |r72| / tong |I_i - I_{i-1}| cua 72 gio cuoi (efficiency ratio). B72 = log-return 72h cua BTCUSDT.
- Nguong = phan vi truot tren cua so [t-365 ngay, t-1h], can >= 90 ngay du lieu (truoc do: che do = NA, khong tinh).
- UP: r72 > q60(r72) va ER72 > q50(ER72) va B72 > q40(B72).
- SIDEWAY: ER72 <= q40(ER72) va |r72| <= q50(|r72|).
- KHAC: con lai (gom ca giam). UP va SIDEWAY loai tru nhau do dieu kien ER.
- Do nhay (CHI mo ta, khong dung de chon): bo nguong thay q60/q50/q40 -> q70/q50/q30.

## 4. Don vi phan tich: coin-gio IDLE
- (coin, t) hop le neu coin thuoc vu tru thang, co gia tai t, va IDLE tai tick 15' bat dau tai t (state r03f_m1, V1 x=1 H=12).
- Gan che do thi truong cua gio t cho moi coin-gio.

## 5. Dau ra R1 (mo ta)
- (a) Theo nam: ti le coin-gio IDLE trong UP / SIDEWAY / KHAC / NA tren tong coin-gio co gia cua vu tru.
- (b) Do ben che do: phan bo do dai doan (gio) UP / SIDEWAY / KHAC; ma tran chuyen 1h.
- (c) Xac suat vo IDLE: P(coin chuyen ACTIVE trong 1 / 6 / 12 / 24 gio toi | IDLE, che do), theo nam.
- (d) Bien do toi: range12 = (max - min close 1m trong (t, t+12h]) / gia tai t, theo che do + nam (p25/p50/p75).
  Day la do bien dong, KHONG co huong; cam bao cao loi suat co dau sau t.
- (e) Theo coin: phan bo ER24 (efficiency ratio 24h cua chinh coin tu close 1h) trong moi che do (chuan bi chon coin o R2).
- (f) Ke hoach du lieu R2: R2/R3 CAN 1m HIGH/LOW (close-only se bo sot wick cham SL -> lac quan). Tim (chi doc, `find`/`ls`)
  tren Oracle xem da co 1m OHLC nao cho vu tru R1 (vd w3/opt/b/work/ohlc, opt/raw, vz/...): duong dan, cot, ky, phu bao nhieu %
  coin-thang cua vu tru. Uoc dung luong phan thieu (parquet, chi ts,o,h,l,c float32, chi vu tru top-40) so voi dia trong.
  KHONG tai gi.

## 6. Cua kha thi R1 (chot ngay, khong doi)
- G1: moi nam 2022-2025, coin-gio IDLE va (SIDEWAY hoac UP) >= 10% tong coin-gio co gia cua vu tru.
- G2: moi nam 2022-2025, median range12 trong coin-gio IDLE+SIDEWAY >= 1,0% (chi phi vong ~0,02% maker + 0,05% taker + truot;
  canh mean-reversion can bien do >= ~8 lan chi phi).
- Truot G1 hoac G2 -> dung chuong trinh, bao owner. (c), (e) chi mo ta, khong co nguong.
- Dat ca hai -> MASTER viet prereg R2 (band, k, chon coin, mo hinh khop ERRATA1) TRUOC khi co du lieu OHLC.
