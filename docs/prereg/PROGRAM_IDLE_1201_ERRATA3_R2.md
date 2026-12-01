# PROGRAM_IDLE_1201 - ERRATA3: ket qua R1 da audit + prereg pha R2 (nghien cuu su kien lenh LIMIT don) - MASTER, 01/12/2026

Viet TRUOC khi co du lieu OHLC cho R2 va truoc bat ky so PnL / R nao. Ke thua 1abd89a8, ERRATA1 973748a8, ERRATA2 d2702ff2.

## 0. R1 - DAT, da audit
- G1 (IDLE & UP|SIDEWAY / coin-gio co gia) 2022-2025: 0.237 / 0.364 / 0.265 / 0.265 - DAT. G2 (median range12 IDLE&SIDEWAY):
  0.0337 / 0.0274 / 0.0343 / 0.0360 - DAT.
- Kiem cheo MASTER (script rieng, /tmp): vu tru 48 thang 2022-01..2025-12 trung 100 %; che do theo gio 2023 va 2024 trung 100 %
  (r72 lech toi da 1e-7); G1 2023 0.363995 vs 0.364004 (cung mau so 350 400); G2 2023 0.027380 vs 0.027376 (cung n 81 943;
  lech do cua so 1 phut).
- Ghi nhan quan trong cho R2: P(coin chuyen ACTIVE trong 12h | IDLE & SIDEWAY) = 0.27-0.41 theo nam; doan IDLE ngan
  => rui ro lenh mua duoi band khop dung cu giam lam bat ACTIVE (bat dao roi) la rui ro trung tam, phai do rieng.

## 1. Du lieu R2
- Gia 1m OHLC (ts open_time, o, h, l, c) cho moi coin-thang cua vu tru R1 (out/r1_universe.csv) 2022-01..2025-12, + 1 thang
  sau moi coin-thang (de theo doi vi the qua bien thang; khong vuot 2025-12-31).
- Nguon: work/ohlc + gvz/k2021 da co; phan thieu tai tu data.binance.vision (futures/um/monthly/klines/<SYM>/1m), MIEN PHI.
  Bat buoc: kiem .CHECKSUM sha256 tung file; khong tai file nao thang >= 2026-01; chuyen sang parquet (ts int64, o/h/l/c float32);
  xoa zip sau khi chuyen; tong <= 1,5 GB; dia trong >= 10 GB truoc moi lo.
- Kiem nhat quan (cua du lieu, phai DAT truoc khi tinh su kien): voi moi coin-thang, close 1m OHLC == close res1109 o >= 99,9 %
  phut chung (sai so tuong doi <= 1e-6), va l <= min(o,c), h >= max(o,c) moi dong. Coin-thang truot -> loai, liet ke.
- Tick size: snapshot exchangeInfo 2026 (MO-5); symbol khong co trong snapshot -> tick = 0, ghi danh sach.

## 2. Su kien (don vi quyet dinh)
- Tai moi gio tron t (2022-01-01..2025-12-31 UTC), moi coin-gio HOP LE theo ERRATA2 muc 4 (vu tru, co gia, IDLE tai tick t)
  va che do thi truong gio t thuoc {SIDEWAY, UP}.
- Muc tham chieu (chi dung gia <= t): C = trung binh 24 close 1h (t-23h..t); sd = do lech chuan 24 log-return 1h cuoi; sigma_d =
  sd x sqrt(24). Ban rong R_dist = m x sigma_d x C.
- Lenh: BUY LIMIT post-only tai L = C - R_dist (SIDEWAY va UP); SELL LIMIT post-only tai U = C + R_dist (chi SIDEWAY).
  Post-only: chi dat neu gia tai t > L x (1 + thr) (buy) / < U x (1 - thr) (sell); khong thi ghi "tu choi", khong vao.
- Hieu luc: phut co open_time trong [t, min(t + 60', T_act + 1')), T_act = dau tick 15' ACTIVE dau tien sau t cua coin do.
- Khop: buy khop o phut dau tien co low <= L x (1 - thr); sell: high >= U x (1 + thr). Gia khop = L / U (maker).
  thr chinh = max(tick/gia, 0,02 %); do nhay bat buoc thr = max(tick/gia, 0,05 %).
- Moi coin moi phia toi da 1 vi the; su kien cung coin cung phia trong luc vi the mo -> bo qua (ghi dem).

## 3. Vong doi sau khi khop (long; short doi xung)
- SL = entry - R_dist (STOP_MARKET): kich hoat o phut co low <= SL; gia thoat = min(SL, open phut ke) ; taker.
- TP = entry + k x R_dist (LIMIT maker): khop khi high >= TP x (1 + thr).
- Cung phut cham ca TP va SL -> SL. Phut khop vao lenh: SL co the kich hoat ngay trong phut do, TP thi KHONG.
- Coin chuyen ACTIVE (tick T) khi dang mo -> dong o open phut T + 1' (taker). Time-stop 24h -> dong o close phut cuoi (taker).
- Phi: maker 0,02 %, taker 0,05 %. Funding that tu vz/out neu co cho coin-thoi diem do; khong co -> tru 0,01 % moi moc 8h di qua
  (bat loi cho vi the). Ket qua tinh bang don vi R: (PnL rong theo gia) / R_dist.
- Ghi them cho moi lenh: MFE, MAE (R), thoi gian giu, ly do thoat, co phai "lenh chuyen tiep" (khop trong 60' truoc T_act).

## 4. Luoi o (36 o, khai co dinh)
phia-che do {SIDEWAY-long, SIDEWAY-short, UP-long} x m {0,5; 1,0} x k {0,5; 1,0; 1,5} x chon coin {S0 = moi coin hop le;
S1 = ER24 cua coin <= trung vi ER24 cat ngang cac coin hop le tai t}.

## 5. Placebo
Voi moi lenh da khop cua mot o: rut ngau nhien 1 phut u trong cua so hieu luc cua chinh su kien do, vao lenh o open phut u voi
cung R_dist, cung luat TP / SL / ACTIVE / time-stop, cung phi maker luc vao. 200 lan rut (seed co dinh 20261201).
p_placebo(o) = (1 + #{trung binh placebo >= trung binh that}) / 201, tren gop 2022-2025.

## 6. Cua qua R2 -> R3 (chot ngay, khong doi)
Mot o DAT neu dong thoi:
- (i) trung binh R rong / lenh >= +0,10 o >= 3 / 4 nam 2022-2025, voi thr chinh;
- (ii) (i) van dung voi thr do nhay 0,05 %;
- (iii) p_placebo sau BH tren 36 o <= 0,05;
- (iv) >= 100 lenh khop moi nam trong 4 nam;
- (v) trung binh gop 2022-2025 > 0 va can duoi CI 95 % bootstrap khoi ngay (2 000 lan) > 0.
Khong o nao DAT -> dung PROGRAM_IDLE, bao owner. Co o DAT -> MASTER viet prereg R3 (backtest vong doi + von, chi tren cac o DAT).
Bao cao bat buoc (khong la cua): ti le khop, ti le tu choi post-only, PnL rieng cua lenh chuyen tiep, phan bo ly do thoat,
ket qua 2021 (neu co du lieu) chi tham khao.

## 7. Thuc hien
- R2a (claw): du lieu muc 1 + kiem nhat quan -> MASTER audit -> R2b (claw): su kien + placebo + cua. Khong dung S1/selector.
