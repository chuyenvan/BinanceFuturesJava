# A1_B - kiem toan doc lap DEV-B (agent A1-B, 2026-11-28)
PHAN QUYET: PASS-WITH-MINOR (engine KHONG dung dap an ledger; tai lap dung; co 3 viec PHAI lam truoc phan thuc te, muc 9).

1 sha256: 33/33 file khop SHA256SUMS.txt. CUM (code rieng, csv thuan): c0s42 3402, r1a3_a1 3559 = DEV; lech 0 o moi cot (t_first, t_end, gia, status, n_legs, capital, pnl, ret, leg_t, leg_e); tong PnL = ledger (103932.2337 / 110391.1926); legs 1/2/3/4 = 3352/41/8/1 va 3506/44/8/1; 0 cum co nhieu tp/status; 0 chong lan cung sym. capital = sum(margin) = sum(e*q) (ti so 1 +-1.5e-7, lev 1) => ret = PnL/von toi da: hop ly. TZ: 300/300 va 299/299 gia vao = close nen tai lech 7h (lech 0h: 12, 14h: 2). unique: 6896 = toi; 0 trung trong seed; LUU Y 110 cum (sym,t_first) nhieu seed co thoat/leg KHAC nhau.
2 Engine vs Java: thu tu tick (update gia+funding -> time-stop neo leg dau, min(O,C), X14 -> cong arm theo HIGH, arm khong khop cung nen -> SL khop minPrice<=SL tai min(SL,OPEN) -> ratchet SL moi>SL & >entry, minPrice=close -> merge DCA: VWAP float32, minPrice=close, SL=null) khop SIM:1000-1111, OTI:133-268, TU:52-58, SIM:1199-1260. Phi = q*e*(0.000982+2*0.000067) tren notional VAO (dung calTp). Funding = rate*qty*close, moc (last, t], tu leg dau, mang qua merge = accrueFundingMark OTI:347-365. (a) dau vao simulate = (t,e,q) leg + nen + tick + ext_days(prof_run) + cua so t0+45d: KHONG dung phut/gia/ly do/PnL ledger -> PASS.
3 parity_b.py: 20881/20881 (DEV). Vong rieng 402 cum-seed (seed 13; dca 40, x14 40, ts168 40, delist 12, openfill 34, random 236): 402/402.
4 Dot bien (3000 cum-seed): m0 100; m1 85.6; m2 83.1; m3 94.1; m4 24.0; m5 99.4 (tren cum DCA n=44: 59.1); m6 94.4; m7 27.3; m8 84.4. Moi dot bien deu bi bat.
5 test_b: 28/28 OK. 7 ca nen GIA rieng (arm3/gap2; arm15/gap5; extra-10%+hoi; extra->time-stop; extra+DCA -50%; ret/von toi da 189; leg DCA bi bo khi thoat som): 7/7 dung tinh tay.
6 OHLC 30 file: 30/30 CHECKSUM ok, so dong + ts trung, sai so tuong doi 0 (parquet float64); nen phang vol 0: 2506/1297410 (0.19%). 6 thang delist: Vision 404, nen cuoi truoc thang -> dung.
7 Khong tim thay ket qua phan thuc te tren cum that (chi docstring/CHOICES/DEV_B nhac extra_dca).
2b HANH VI DCA PHAN THUC TE: leg DCA ledger chen DUNG timestamp ledger; thoat som -> bi bo (dung). Engine KHONG tu sinh DCA theo muc gia. Neu cum song LAU hon ledger (gap rong/arm cao/ts dai) thi moi DCA sau thoi diem thoat goc BI THIEU -> sai lech co huong. Cum chua dong sau 45 ngay tra ok=False (bars_end) -> neu bo qua la thien lech chon mau.
2c extra_dca: kich khi CLOSE<=firstEntry*(1-x), khop gia CLOSE cung nen, sau buoc thoat, khong cong tin hieu/ngan sach -> LAC QUAN ve kha nang khop (sim chi DCA o tick co tin hieu + budget).
9 PHAI SUA: (i) danh dau + dem cum phan thuc te co t_exit > t_end_ledger ma LOW cham firstEntry*(1-0.5) trong (t_end_ledger, t_exit] (DCA thieu), bao rieng/loai; (ii) xu ly bars_end (khong am tham bo); (iii) gan nhan extra_dca la can tren lac quan, them bien the khop o OPEN nen sau. LUU Y: 110 cum unique khong dong nhat giua seed; khong phan hoi danh muc (U, skipFull, vao lai cung coin); live kich theo MARK ~10 s.
sha256: 
5bf55316  code/exit_engine_b.py
774ca2ea  code/parity_b.py
9d7fde6b  out/clusters_unique.parquet
7e80cc2f  out/PARITY_B.json
97b03389  work/ohlc_manifest.csv
a2a00180  test/test_b.py

## BO SUNG R4 (A1-B, 2026-11-29)
PHAN QUYET: CHO RUN cf_b.py --real (co dieu kien duoi). Khong co loi logic; khong dung dap an ledger.
1 sha: 38/38 khop SHA256SUMS. DIFF_ENGINE_R4 chi them: Params extra_fill/miss_dca_level, co miss_dca, ket qua OPEN_AT_WINDOW_END (MTM close nen cuoi), extra_dca 1 leg (USDT = leg dau, next_open|close). Nhanh goc khong doi. parity_b.py chay lai (ban sao, OUT tam): 20881/20881; PARITY_B.json VA PARITY_B.md trung tung byte (7e80cc2f).
2 miss_dca: dung F9b (t > t_thoat_ledger, LOW <= leg dau x 0.5, tinh ca nen thoat engine; thoat som hon ledger -> khong bao gio co). Cum da DCA (2-4 leg): gan co khi cham 0.5 lan nua du muc ke tiep la 0.25/0.10 -> GAN THUA (bao thu), khong sot (LOW<=0.25 thi cung <=0.5). Do nhay de xuat: nguong theo so leg (0.5/0.25/0.10/khong).
3 extra_dca: tin hieu CLOSE nen i SAU buoc thoat (thoat trong nen i -> khong them); khop OPEN nen i+1 TRUOC moi kiem nen i+1 (time-stop cung nen van cat ngay tai min(O,C)); merge = VWAP moi, SL=null, minPrice=gia khop; leg ledger sau do van phat lai dung gio (gia leg ledger, dk grid neo firstEntry -> hop ly) - cum 4 leg + extra = 5 leg (6 cum-seed, khong gioi han). Von toi da = tong e*q; ret = PnL/von; phi tung leg; funding qty sau merge. stepSize: minQty/qty leg dau trung vi 0.03 %, p99 6.7 % (pin hien tai, 1279 cum khong biet) -> lech co leg them toi ~p99 6.7 %.
4 cf_b.py: khong tong hop theo bo (CF_RUN.json chi dem); luoi 1+15+6=22 dung; funding Vision; assert G0 = ledger (phut/gia/status/PnL<=1e-3) va T_0.07_0.03 == G0; flags rieng trail (G0+trail) / dca, "bat ky bo" + ok=False. LUU Y: F9b noi MOT tap cho ca luoi -> phan tich nen dung hop (excl_trail OR excl_dca). Khoa sai -> exit 2, khong ghi. Chay lai: part co san bi DUNG LAI im lang (khong kiem sha engine) va cf_rows/cf_flags bi ghi de.
5 test_cf 14/14, test_b 28/28, --fake (ra tam): 181 cum x 22 = 3982 dong, 0 co (fake khong thu nhanh co). 8 ca nen GIA rieng (miss dung/khong/thoat som/cum 2 leg; next_open gap 80 -> SL VWAP*1.05; close fill; extra roi DCA ledger von 300; bars_end MTM PnL 0.8884; pending + time-stop) dung tinh tay.
6 Gioi han them: co miss_dca gan thua cum da DCA; extra_dca = can tren (khong cong tin hieu/U); leg them khong lam tron stepSize; grid sim co the dem leg them (lech bac DCA sau); toi da 5 leg; khong phan hoi danh muc; MARK/10 s.
7 RUN: dieu kien truoc: sha256 4 file = duoi; KHONG ton tai work/cf_parts va out/cf_rows.parquet, out/cf_flags.parquet, out/CF_RUN.json; dia trong >= 11.3 GB.
   cd ~/claude_master/w3/opt/b && nohup nice -n 15 python3 code/cf_b.py --real I_HAVE_A1_PASS --workers 3 > logs/cf_real.log 2>&1 &
   DUNG/huy ket qua neu: bat ky AssertionError; n_rows != 459382; n_rows_not_ok > 0 chua giai thich; exit 3 (dia). Uoc ~70-80 phut (fake 0.62 s/cum/worker).
3578018c9c42a6aabe094258fd39df05fb93d3de9e6f2dc8a114deb46a686c91  code/exit_engine_b.py
e36ed866a75036f3c576c23bbf2941ec9d487a293c4bd3729afce525ae40b548  code/cf_b.py
9d7fde6bc88b69ff84999f1760430e05ebd54c5dbbd11ecb1a43b0da51abb474  out/clusters_unique.parquet
97b033890267e3952961fb59b86f92f229f4f2dfd7a197ea60ff64f179dad480  work/ohlc_manifest.csv

## BO SUNG R5 (A1-B, 2026-11-29)
PHAN QUYET: CHO RUN r5.
1 sha: cf_b.py ac443582...dc8a73; exit_engine_b.py 3578018c..., clusters_unique 9d7fde6b..., ohlc_manifest 97b03389... khong doi.
2 diff r4->r5: chi _free_ok, tham so --min-free-gb (mac dinh 11.3 GiB cho --real), kiem dia TRUOC makedirs/_init va truoc moi part (exit 3, part da ghi giu lai). Khong dong nao cham luoi/engine/funding/assert/gop part/co/khoa.
3 --fake r4 vs r5 (thu muc tam): cf_rows fe02092f = fe02092f (3982 dong), cf_flags c7fc4b0e = c7fc4b0e, DataFrame bang nhau. --real WRONG -> exit 2. --real I_HAVE_A1_PASS --min-free-gb 9999 -> exit 3 ngay (truoc khi nap du lieu), khong tao work/cf_parts.
4 Truoc/sau: khong ton tai work/cf_parts, out/cf_rows*, out/cf_flags*, out/CF_RUN*.
5 Lenh: cd ~/claude_master/w3/opt/b && nohup nice -n 15 python3 code/cf_b.py --real I_HAVE_A1_PASS --workers 3 > logs/cf_real.log 2>&1 &
  Dung/huy neu: AssertionError; n_rows != 459382; n_rows_not_ok > 0 chua giai thich; exit 3. Neu exit 3 giua chung: part cu duoc dung lai khi chay lai - chi chay lai khi sha engine/cf_b khong doi.

## KET QUA CF 29/11 (A1-B) - chi kiem tinh dung, KHONG tinh hieu qua theo bo
PHAN QUYET: KET QUA DUNG DE PHAN TICH.
1 cf_b.py/exit_engine_b.py khong doi (ac443582/3578018c). Log 29 dong, 0 Traceback/Assert/ERROR/WARN; CF_RUN.json = dong XONG cua log.
2 459382 x 25 = 20881 x 22; moi (seed,ukey) dung 22 dong, moi cfg 20881 dong; 0 trung khoa; 540 part = 459382 dong; ukey = clusters_unique (6896). NaN chi o cot x (334096 = 16 cfg khong DCA, dung thiet ke); 0 inf; ok 100 %; 0 bars_end.
3 G0 vs ledger: phut / gia / status lech 0/20881; von lech tuong doi <= 5.8e-8. PnL G0 = funding VISION (F9a) -> khac PnL ledger o 20850 dong (max 3.858 = LIT); sau khi thay funding ledger bang funding engine: lech max 8.2e-5, q99.9 2.9e-5. Funding lech > 1e-6 von: 77 dong, max 0.385 % von (LIT, ledger 0).
4 T_0.07_0.03 == G0: 0 lech o 8 cot. Bat bien: ho trail n_extra = 0; ho DCA khong co leg them => trung G0 (0 lech / 102250); G0 thoat time/delist + arm >= 0.07 => trung G0 (0 / 29106); n_legs <= ledger + extra; miss_dca chi khi t_exit > t_end_ledger; ret = pnl/cap_max (lech 0); don dieu x (.1 >= .2 >= .3) va close <=> next_open: 0 vi pham.
5 Tinh lai 40 dong (seed 20261129; 10 DCA nong co leg, 5 delist, 5 cum da DCA, 20 ngau nhien) truc tiep engine + OHLC + funding: 40/40 trung (phut, gia, pnl 1e-9, ret, status, so leg, co).
6 Co: excl_trail 75 cum (tat ca miss_dca, 236 cum-seed, chu yeu arm 0.15/0.10), excl_dca 12 (27 cum-seed), hop 79, giao 8; tinh lai co tu cf_rows = cf_flags. Cum bi loai tap trung 22 ngay UTC (2025-10-10: 17, 2022-05-09..11: 24, 2022-11-08: 7).
7 Su kien leg them (moi cfg / 20881): x .10: 6747, .20: 3302, .30: 1469; ban close va next_open trung so su kien. n_legs toi da 5.
LUU Y cho nguoi phan tich: dung ret (= pnl/cap_max, funding Vision) va so voi G0 cua chinh cf_rows, KHONG so voi pnl ledger; loai hop 79 cum (F9b) cho ca luoi; cum loai tap trung vao vai ngay sap => thien lech; 110 cum unique khong dong nhat -> trung binh seed (F9d); extra_dca la can tren.
ac4435820054e106fac85c3d89051ca5879184cf5ca795a98cb9be2c7dbc8a73  code/cf_b.py
3578018c9c42a6aabe094258fd39df05fb93d3de9e6f2dc8a114deb46a686c91  code/exit_engine_b.py
ed84a9fc3777c010aff518d2f9a3089c456db89869b367361dade0807ec76a80  out/cf_rows.parquet
7885f145ef319a9b13276f8d36a06434c6b50b4cde4f92afacda3699de7af162  out/cf_flags.parquet
aec213920bab00a4495547622f3c97bbf768929b774d512b70daff614c6b24d4  out/CF_RUN.json
