# CHOICES_EM0 — lua chon thuc thi cho ENTRY_MICRO (03/12/2026)

Prereg la luat. File nay ghi cac diem prereg khong noi het va cach da chon, de tai lap. Khong doi dinh nghia/nguong.

## 1. Tap chan va CHAN DAU cum (EM0.1)
- Nguon: `~/kaggle_sim/out/tsx-x14-{a1,s7,s13,s21,s99,s123,s777,s2024}/storage/printDone.csv`. Cot sau khi strip:
  `sym,side,entry,tp,profit,status,start,time_start_format,end,level,maxmin15m,lastentry,volume,quantity,margin,pnl,...`.
- `start`/`end` doc `%Y%m%d %H:%M` theo GMT+7; `s_ms = start − 7h` (int64 ms UTC), `e_ms` tuong tu.
- Loc DEV: `start < 2024-06-16 00:00 +07` ⇔ `s_ms < 1718470800000` (UTC). Moi du lieu thi truong doc vao co assert `max(ts) < 1719792000000` (2024-07-01 UTC).
- **Cum** = nhom `(sym, e_ms)` (cung symbol, cung thoi diem dong lenh) — day la dinh nghia DCA cua sim: cac chan DCA mo sau, dong cung `end`.
- **Chan dau cum** = dong co `s_ms` nho nhat trong cum (sau khi sort `s_ms,row`; `keep='first'`). Bang chung: trong 18920 chan DEV, 260 dong `level=DCA_LEVEL1`; kiem tra toan bo 8 seed cho thay `DCA_LEVEL1` **luon** co `s_ms` lon hon chan khong-DCA cung cum (0 vi pham). 6 cum co 2 dong khong-DCA (`BIG_DOWN` + `PREDICT_SYMBOL_TRADE`) — chan dau van la dong mo som hon.
- `lastentry == entry` 100 % trong a1; `maxmin15m` rong 100 % (ghi o REPORT muc 3). `margin = quantity*entry` = notional (kiem 5003×0.4799≈2400.9).
- So dem: **18920 chan / 4332 su kien / 276 symbol** (8 seed, DEV). Theo ky (chan/chan dau/su kien): 2021H2 4680/4680/987; 2022 4856/4608/1326; 2023 6067/6063/1306; 2024H1 3317/3309/713. DCA=260 dong, khong dong nao la chan dau.
- Cot `out/legs.parquet`: seed, sym, s_ms, margin, profit, pnl, pred15m, symbolPred, is_first, level, e_ms, entry, status, row, period.
- Cot `out/events.parquet`: sym, s_ms, N, nseed, a1_margin, period, eid. `N` = margin dong a1 cua su kien; su kien khong co o a1 ⇒ trung vi margin cac seed co.

## 2. Tai du lieu (EM0.2)
- Chi `https://data.binance.vision/data/futures/um/...`. aggTrades daily: `daily/aggTrades/<SYM>USDT/<SYM>USDT-aggTrades-<YYYY-MM-DD>.zip`; klines 1m monthly: `monthly/klines/<SYM>USDT/1m/<SYM>USDT-1m-<YYYY-MM>.zip`.
- Kiem sha256 voi `.CHECKSUM`; 4 luong; zip xoa ngay sau khi cat.
- aggTrades: giu print trong `[s+60s, s+150s]` (dung cho τ tới 120 s + đuôi 30 s; τ=120, L=0.5 có thể vượt 0,5 s cuối — chỉ ảnh hưởng nhánh `thin` của điểm cong mô tả), **cong them** print cuoi cung co `transact_time < s+60s` (close_M). File Vision co the khong header: tu nhan header theo ky tu dau dong 1.
- `close_M` = print cuoi cung `t < s+60s` trong ngay UTC chua `s+60s−1` (KHONG chan duoi `t>=s`; neu nen M khong co giao dich thi lay print truoc do — dung nghia "print cuoi cung truoc s+60s"). Ket qua: **4332/4332 su kien tim duoc close_M**, khong phai tai lai file nao.
- klines: giu cot `open_time, close, quote_volume, taker_buy_quote_volume` trong `[s − 7d − 15', s]` (phu ca cua so F2 `M−10094..M−15`).
- `transact_time`/`open_time` la ms; neu > 1e14 thi chia 1000 (co file cu dung microsecond).
- Ghi `out/fetch_status.json` + `out/fetch_<kind>.jsonl` (resume: file `.npz` da co thi bo qua).

## 3. TIMING (EM0.3) — dien giai cac diem mo ho
- τ tính bằng giây kể từ `s_ms`; `Γ = τ + L`. Cua so mua bat dau tai `s_ms + round(Γ*1000)` (ms, int). 3 s / 30 s tính **tu moc bat dau nay** (`Γ .. Γ+3s`, `Γ .. Γ+30s`) — theo cau "tu τ+L toi khi du notional; neu 3 s chua du thi noi toi 30 s".
- `P(τ)` = VWAP print taker-mua (`is_buyer_maker=false`) theo **notional luỹ ke** tới `N`: `P = N / (Q_da_khop + (N−F)/p_max)` khi du; khi thieu 30 s (`short`) dung cung cong thuc voi `F=Σpq` cua 30 s, `p_max` = gia cao nhat trong cac print da dung. (Prereg ghi "phan thieu tinh o print cao nhat".)
- `close_M` lay tu aggTrades (muc 2). `c = (P/close_M − 1)*1e4` bps.
- Δ chinh = c(66,5) − c(64,5) tai `L=0,25`; độ nhạy `L=0,10`; điều kiện (c) `L=0,50`.
- Su kien khong co print taker-mua trong cua so 30 s (`noprint`), khong co close_M (`nocM`) hoac khong co agg (`noagg`) ⇒ Δ = NaN, loai khoi TB và báo số.
- **Dieu kien (d)**: prereg viet "Δ (bps) × Σ notional chân a1 DEV ≥ 1 % ΣPnL a1 DEV". Dien giai theo nghia USD: `meanΔ/1e4 × Σmargin(a1 leg DEV) ≥ 0,01 × Σpnl(a1 leg DEV)`. Bao them ban trong so su kien `Σ(Δ_i/1e4 × N_i)` (khac neu N phan bo lech); dung ban literal cho pass/fail.
- CI90: bootstrap cum **ngay +07** (resample ngay co hoan lai), 2000 lan, seed 20261203, percentile 5/95.

## 4. FLOW (EM0.4)
- Mau do: dong a1 `is_first`, ky 2022/2023/2024H1 (2021H2 chi khoi dong z). Bien ket qua `profit` (ROI %).
- F1 = `1 − 2·Σtbq/Σq` tren 15 nen `M−14..M`; thieu bat ky nen nao trong 15 ⇒ NaN.
- F2 = `ln Σ(q−tbq)` (15 nen tren) − `ln median(tong truot 15 phut cua q−tbq)` tren 10080 nen `M−10094..M−15`.
  Thieu >20 % nen trong 7 ngay ⇒ NaN. Thieu ≤20 %: dat NaN theo phut, rolling 15 phut voi `min_periods=15` (cua so co du 15 nen), median tren cac cua so hop le. Numerator thieu nen ⇒ NaN.
- z nhan qua: sort theo `s_ms,sym`; `z_t=(F_t−mean(F truoc))/sd(F truoc)` voi ≥200 chan truoc; 2021H2 chi de khoi dong.
- IC = Spearman(F, profit) gop 2022–2024H1; CI bootstrap cum ngay 2000 lan seed 20261203. Holm m=2: p nho hon dung muc 0,025 (cận dưới = percentile 2,5), con lai 0,05 (percentile 5).
- `drop_top5`: bo các chan co `profit >=` phan vi 95 (5 % lai nhat) roi tinh lai IC.
- Robustness: 8 seed, cung F, `profit` cua tung seed, chan dau moi seed.
- Tilt mo ta: `w=clip(1+0,5z,0,5;1,5)` tren a1 first legs; `ΔΣPnL=Σ(w−1)pnl` theo ky + tong; bo qua rang buoc von (khong phai ky vong he).

## 5. Kiem hop le (EM0.5)
- V1: sha256 khop 100 % voi `.CHECKSUM`; liet ke file thieu.
- V2: ≥98 % su kien co ≥1 print taker-mua trong `[τ_now, τ_now+30s]`; ≥95 % chan co du F1.
- V3: `close_M(agg)` vs `close(kline)` cung nen: `|close_M/close−1| ≤ 1e-6` o ≥85 %; duoi 85 % ⇒ DUNG, bao cao.
- V4: phan bo ti so `entry/close_M` (khong phai cong).
- V5: unit test chen gia tri cuc lon vao nen M+1, F1/F2 khong doi (`code/test_em0.py`).
- V6: 3 su kien ngau nhien seed 20261203, in du print dung cho P(64,5)/P(66,5) (`out/v6_samples.json`).

## 6. Chua ro / [MO]
- Khong co muc nao phai dung [MO] tai thoi diem bat dau: cac diem mo ho o tren deu co cach dien giai truc tiep tu prereg + code tham khao, da ghi lai. Neu xuat hien diem khong the dien giai, se ghi [MO] va dung giua chung.
