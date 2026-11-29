# CHOICES_SCAN (DEV-SCAN)

## DAC TA CHOT (MASTER CHOT 28-29/11; doi chieu voi code: code/dayperm.py, b1day.py, scan_b1.py, scan_a1.py, scanlib.py)
B1 (scan_b1.py --level day, mac dinh):
 1. Don vi = NGAY UTC cua phut vao leg dau (t_first_utc) cua cum DUY NHAT (clusters_unique; KHONG ap excl_trail/excl_dca). 196 ngay.
 2. R_d = trung binh `ret` cac cum cua ngay (moi cum = trung binh qua seed co cum); P_d = tong `pnl` (trung binh qua seed).
 3. F_d = z90 (hi / lo cho co) tai k = floor_gio(t_first_utc) cua cum SOM NHAT trong ngay (dong feat ts = k: trade < k-5', nen dong <= k).
 4. IC = Spearman (hang trung binh) tren cac ngay F_d khong NaN; y xep hang lai trong tap do (chinh xac, b1day.ic_exact).
 5. Tang = nua nam lich theo ngay UTC (thang 1-6 / 7-12); tang < 6 ngay gop tang truoc (thuc te 9 tang, 15-28 ngay, khong gop).
 6. Suy dien P3: moi luot, moi tang doc lap: off ~ nguyen deu [1, n_tang-1] (numpy default_rng(20261130)); dac trung o vi tri j
    lay tu ngay g[(j - off) mod n_tang] (np.roll). B = 2000 (--nperm). Ket qua giu nguyen vi tri.
 7. p = (1 + #{|T*| >= |T|}) / (B + 1), hai phia. Ho CHINH (6 phep) = IC(F_d, R_d) cua BTC_f01_dvol, BTC_f17_dvol_chg24,
    BTC_f08_vrp30, BTC_f21_term72, BTC_f06_skew_m + C2r. BH trong ho; BAC-1 = q <= 0,05 va NHAT QUAN; BAC-2 = theo doi
    ((q <= 0,25 hoac p <= 0,05) va nhat quan; duoi null gan nhu luon co). FWER: min-p Westfall-Young mot buoc,
    p_b = (B - hang_tang_dan(|T*_b|) + 1)/(B + 1).
 8. NHAT QUAN: dau IC tung nam 2022..2025 = dau toan mau o >= 3/4 nam. C2r: >= 2/3 nam kiem (cai dat: 3 nam + gia tri gop, can 3/4).
 9. C2r: Rr_d = R_d - OLS(R_d ~ 1 + log(1 + n_cum_ngay)) trong TUNG tang (co dinh qua cac luot vi n_ngay di cung ngay).
    Nam kiem Y in {2023, 2024, 2025}; train = ngay nam < Y. Trong so = IC_train(f) = Spearman(z90_f, Rr) tren ngay train
    khong NaN; diem = sum_5 IC_train(f) * z90c_f (NaN -> 0). Nguong = phan vi 20 % diem train; GIU ngay kiem co diem > nguong.
    T = TB Rr ngay giu - TB Rr moi ngay kiem (gop 3 nam). Ca quy trinh lam lai moi luot. Ban 10 % va C2 tho: bao kem, khong xep bac.
10. Ho KHAM PHA [MASTER CHOT r11]: 41 IC(F,R) + 41 hi + 39 lo (khong lo cho BTC_f16 va ETH_f16, F4) = 121 phep;
    (ii)/(iii) = TB R_d ngay co = 1 tru ngay co = 0; BH rieng q <= 0,10; nhan "kham pha"; khong FWER. (i') IC(F_d, P_d) = MO TA
    (IC + p tho, "khong dung co, khong xep bac"; n7: long toi 50 %), khong vao BH. (MASTER ghi 122; dem dung = 121.)
11. F10 phan du: OLS z90c ~ [1, log-ret BTC 24h truoc k, RV7 BTC tai k (std log-ret 1h 168 nen, nam hoa), n_cum_ngay] tren ngay
    khong NaN; IC(phan du, R_d), cung cac luot P3. Doi chieu: IC muc cum bang dich vong (khong xep bac). CI 90 %: bootstrap
    khoi TUAN lich (1 000) cho IC ho chinh. Uoc tho tung seed (IN-SAMPLE): bo 20 % ngay xau nhat theo dau IC toan mau.
A1 (scan_a1.py): bien phu thuoc ln(C[t+h]/C[t]) nen 1h perp BTC (ETH lap rieng), moc 00/08/16 UTC, bo moc co nen volume 0.
12. Ho CHINH 20 = 5 dac trung tren (ETH: tien to ETH_) x h {4,24,72,168} x IC Spearman z90. Kham pha = 648 (ic, dec, hi, lo).
13. Dich vong: offset nguyen deu [720, M-720] gio tren luoi 2021-04-01..2025-12-31 23:00, cung offset moi dac trung; B = 2000;
    seed 20261128 (BTC) / 20261129 (ETH). BH ho chinh q <= 0,10 + nhat quan >= 4/5 nam (2021..2025); kham pha BH rieng.
    Bang mo rong --ext 2020-02-01.. cho dac trung khong DVOL, khong FDR. CI 90 %: bootstrap khoi tuan 1 000.

## [MASTER CHOT 28/11]
1. Shift domain = main hour grid 2021-04-01..2025-12-31 (A1 and B1).
2. A1 (iii)/(iv) vs mean of samples with valid flag; B1 vs the rest (flag = 0).
3. Deciles by average rank (top: rank > 0.9 n; bottom: rank <= 0.1 n).
4. C2: z90c NaN -> 0; two-sided p; delta PnL = -(sum pnl of dropped clusters); report n dropped per year.
5. Cluster outcome = mean of `ret` / `pnl` over seeds having the cluster.
6. A1 volume-0 mask reads the real kline volume column (frame).
## New choices (DEV, need MASTER)
7. Test harness fastfam: IC uses ranks of y over the whole frame sample (not re-ranked inside each shift's valid mask). Used ONLY for tests; real runs use exact scan_a1/scan_b1. Cross-check S5 (A1, B=200): seed 100 max |dp| 0.0099, mean 0.00016, tier mismatch 0/648 (remaining seeds in test/RESULT_s5_*.json).
8. Tests use B=500 shifts (real run 2000); S1 offsets fixed across fake seeds (one offset draw).
9. Effects injected on BTC_f02_atm_s (A1) and BTC_f01_dvol (B1); beta calibrated to mean Spearman over 3 null draws.
10. Fake B1 null: latent = sqrt(rho_d) day + sqrt(0.05) week + rest; skew map 0.02+0.03L-0.03 max(-L,0)^2; tail = 5% days with -15% on every cluster of the day.
11. C1 = sign_train(f) x equal weight over selected features (BAC-1+BAC-2 of full-sample B1), same drop rule as C2.
12. FWER max-T standardizes by perm SD; S1 shows it is LIBERAL in B1 main (13% of null runs p_family<=0.05). Proposal: replace by min-p (rank-based) max statistic - needs MASTER.

## [MASTER CHOT 29/11] B1 redesign (to be fixed in ERRATA3; proven on FAKE outcomes only)
A. B1 unit = trading day (UTC day with >= 1 unique cluster; 196 days). F_d = feature (z90, hi, lo) at decision hour k of
   the FIRST cluster of the day. R_d = mean cluster return of the day (cluster = mean over seeds); P_d = sum of cluster PnL.
   Stats: (i) IC(F_d, R_d); (i') IC(F_d, P_d); (ii) mean R_d hi=1 minus rest; (iii) lo=1 minus rest (no lo for f16).
   Inference = permutation of days WITHIN half-year strata (2021H2 .. 2025H2; stratum < 6 days merged with previous);
   p two-sided (1 + #|T*| >= |T|)/(B + 1). Consistency: same sign in >= 3/4 years 2022..2025.
   Implementation: permuting feature rows within strata (equivalent; strata never cross a year).
B. MAIN family (read from test/main_family.json): IC(i) for BTC f01 dvol, f17 dvol_chg24, f08 vrp30, f21 term72,
   f06 skew_m + C2 = 6 tests, BH. C2 = day-level score sum_f IC_train(f) x z90c_f over the 5 MAIN features only;
   train = days before test year Y in {2023, 2024, 2025}; drop days with score <= train 20 % quantile (10 % reported
   alongside, not in family); stat = mean R_d kept - mean R_d all test days (pooled 3 years); C2 consistency = same sign
   in >= 2/3 test years; p = permutation of the whole procedure. FWER for main family: min-p (Westfall-Young single step,
   p scale (B - rank + 1)/(B + 1)). EXPLORE family: 41 x (i), (i'), (ii), (iii) at day level, own BH, label
   "kham pha", no FWER. BAC-2 = watch list only ("under null almost always present").
C. Cluster-level IC with circular shift kept as a REFERENCE column only; cluster-level hi/lo shift tests dropped.
D. Residual at day level: OLS of z90c(F_d) on [BTC log return 24 h before k, RV7 BTC at k, n clusters of the day];
   IC(residual, R_d) reported next to the main family.
E. A1 keeps circular shift. MAIN A1 = 5 BTC features above x 4 horizons x IC (20 tests); ETH: same 5 ETH features;
   explore = 648.
## Pending (round 6): choice of permutation scheme P1 / P2L3 / P2L5 / P3 and main-family q (0.10 or 0.05) by the rule
   fixed by MASTER (smallest worst-case "runs with >= 1 BAC-1" over n1-n7 + n6b, must be <= 12 %; tie -> highest
   BAC-1 power at day IC ~0.19, rho 0.7). Results: test/RESULT_r6_size_S300_B1000.json.

## [MASTER CHOT 29/11 r6-r8] permutation scheme + q (applied rule, numbers from FAKE outcomes; B = 1 000)
- q for B1 MAIN family = 0.05 (at q 0.10 no scheme stayed <= 12 % ">= 1 BAC-1" in every null scenario).
- ">= 1 BAC-1" main family at q 0.05, worst case over n1-n7 + n6b (n3/n6/n6b 1 000 seeds, others 300):
  P1 16.9 % (n6b) - excluded; P2L3 8.9 % (n6b); P2L5 7.7 % (n4); P3 8.0 % (n4).
- Power main BAC-1 at q 0.05, realised day IC 0.182, rho 0.7 (300 seeds): P3 0.460, P2L3 0.403, P2L5 0.373, P1 0.457.
  Gap P3 vs next > 3 points -> CHOSEN: P3 (rotation within half-year stratum). Stored in test/main_family.json.
- Smallest day IC with 80 % BAC-1 power at q 0.05 (P3, interpolated): ~0.26 (rho 0.7 and rho 0.3).
- Full tables: test/RESULT_r6_size_S300_B1000.json, test/RESULT_r6_power_S300_B1000.json.

## [MASTER CHOT 29/11 r8] C2r
- C2 tho long o n7 (9,7-10,3 % p <= 0,05). Bien the DUY NHAT C2r (muc 9 dac ta). P3, B = 1 000: C2r p <= 0,05 = 3,9-5,7 % o n1-n7 + n6b
  (<= 7 %) -> ho chinh B1 = 5 IC + C2r. ">= 1 BAC-1" ho chinh 6 phep q 0,05: 4,4-7,3 % (<= 12 %). test/RESULT_r8_c2r_P3_B1000.json.
