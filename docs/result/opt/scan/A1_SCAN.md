# A1_SCAN - audit doc lap code phep quet A1 / B1 (29/11/2026, agent A1-SCAN)
Pham vi: code/{scanlib,scan_a1,scan_b1,b1day,dayperm,report_scan,fake_outcomes,fastfam}.py + test/main_family.json,
doi chieu ERRATA3 H1-H8 va CHOICES_SCAN.md "DAC TA CHOT". Khong chay --real I_HAVE_A1_PASS; khong doc ret/pnl that
(chi doc khoa seed/sym/t_first_utc cua clusters_<seed>.parquet); khong doc du lieu >= 2026. Moi so duoi day tren KET QUA GIA.

## PHAN QUYET: PASS-WITH-MINOR
Khong co phat hien NGHIEM TRONG. 3 VUA (khong chan RUN, 1 cai xu ly bang lenh RUN), 12 NHO.
CHO RUN: CO (theo lenh muc 7, co buoc ghi sha nguon ket qua truoc khi chay).

## 1. Toan ven (A)
sha256 dau va cuoi audit = so MASTER = SHA256SUMS.txt (mtime khong doi):
- b1day.py bf35d798e2a95f23232fe3dfe60f69656c2e9a05326a75d11bd5f5ca9be4a645
- dayperm.py 080c5dd5c06c1360d69ea06a9758fa25e2782f5e7e4301d10cc1f946e75b9697
- fake_outcomes.py a941b4e27a616322c53ab5e838a5e9ff70687d9f5505f3d0e041c193899d7c47
- fastfam.py 898f3728e4d90c99f13a0253f0489f13f60b761b1906219409176447ed0b6e1f
- report_scan.py 1efcb2fb3fc13d5ba912cf5dfbe5e9f6218beb9f6c5afe13a7c886d39584d14a
- scan_a1.py eca7c80259bd1debd1f97f248bb34d268eec9d96301ca81f395b2ef38c9f67f6
- scan_b1.py 1de91bde376ff7718f716f87d720d028d52dd44369e18e98bf7eb8e82e3555f2
- scanlib.py a5ddd19686752d448c2daffa77fd65f248140edcd4087ccab7d905328a84d4c6
- test/main_family.json edd1ac90161cb0645d91361b1e4816a49367f5c0ec47c8e2f7a99f30046e1ae3
out/ rong (chua co ket qua that).

## 2. Khop dac ta (B)
B1 (scan_b1.main_day -> dayperm.DayFrame / perms, b1day.run):
- Don vi ngay UTC = floor(t_first_utc / 24h) (scan_b1.py:21); 196 ngay. KHOP.
- R_d = TB cum trong ngay, cum = TB qua seed (scan_b1.py:45-50, dayperm.py:188-194). KHOP (NHO N5: float32).
- F_d = z90 tai k = floor_gio(t_first) cua cum SOM NHAT (scan_b1.py:20, dayperm.py:178-181; assert feat.ts == k).
  Ban tham chieu cua toi tinh doc lap tu parquet -> khop tuyet doi; dot bien k+24h bi bat (muc 5). Khong nhin truoc. KHOP.
- IC Spearman chinh xac, bo ngay NaN, y xep hang lai trong mat na, can >= 10 (scanlib.py:112-126). KHOP.
- Tang nua nam, gop < 6 (dayperm.py:185-186, 222-234); that: 9 tang 15-28 ngay, khong gop. KHOP.
- P3: moi luot, moi tang doc lap rut off ~ U[1, n-1], xoay vong (dayperm.py:214-215). Do lech dung CHUNG cho moi dac trung
  trong mot luot (hoan vi hang ngay) - dac ta khong noi ro; cach nay dung (giu tuong quan cheo). Seed 20261130, B 2000. KHOP.
- p = (1 + #|T*| >= |T|)/(B+1) hai phia (fastfam.py:57,75). BH ho chinh 6 phep, q 0,05 doc tu json (b1day.py:92,107). KHOP.
- Nhat quan IC >= 3/4 nam 2022-2025; C2r: 3 nam kiem + gia tri gop, can 3/4 <=> >= 2/3 nam kiem (b1day.py:84, fastfam.py:79-80). KHOP.
- C2r (b1day.py:15-42, dayperm.py:276-287): phan du trong tang tren [1, log(1+n_ngay)]; train = nam < Y; trong so IC_train
  Spearman chinh xac; z90c NaN->0; giu diem > phan vi 20 % train; TB giu - TB moi ngay kiem gop 3 nam; lam lai moi luot. KHOP.
- min-p WY mot buoc (fastfam.py:62-66,88). KHOP. Ho kham pha 121 = 41 IC + 41 hi + 39 lo, BH rieng q 0,10 (b1day.py:60-76,107). KHOP.
- (i') IC(F,P_d) o acc rieng, q = NaN, nhan "mo ta" (b1day.py:58,110-112) - KHONG vao BH. KHOP.
- Phan du F10 muc ngay: OLS z90c ~ [1, ret24 BTC, RV7, n_ngay] (scan_b1.py:264-265, b1day.py:85-91, scanlib.py:233-245:
  ret24 = close tai k - close tai k-24h, RV7 168 nen dong <= k). KHOP.
A1 (scan_a1.py, scanlib.py):
- Moc 00/08/16 UTC trong [2021-04-01, MAIN1 - h]; bo moc co nen dong tai t hoac t+h volume 0/thieu (scan_a1.py:14-24).
  Ban doc lap cua toi tao lai luoi -> trung tuyet doi; max(t+h) = 2025-12-31 20:00 -> khong doc 2026. KHOP.
- Quy uoc thoi gian: C[t] = close cua nen ts = t-1h (scanlib.py:224-230); dac trung dong ts = t (Feat.idx). Loi suat
  (t, t+h] khong chong vao qua khu cua dac trung. Dot bien +1h bi bat (muc 5). KHOP.
- Ho chinh 20 = 5 dac trung json x 4 h x IC z90; ETH thay tien to (5 cot ETH ton tai). BH rieng; BAC-1 q <= 0,10 + >= 4/5 nam. KHOP.
- Dich vong off ~ U[720, M-720] tren luoi 2021-04-01..2025-12-31 23:00, cung off moi dac trung/horizon, B 2000,
  seed 20261128/20261129 (scan_a1.py:144). KHOP. Ho kham pha 648 BH rieng (scan_a1.py:75-76). KHOP.

## 3. Duong --real va --fake (C)
Hai duong dung CHUNG toan bo code thong ke; chi khac nguon ket qua (scan_b1.py:256-261 load_real_outcomes vs FO.b1_fake;
scan_a1.py:138-143 real_returns vs FO.a1_fake). Phan rieng chua tung chay: load_real_outcomes / real_returns (ngan, co assert).
Da kiem cau truc (chi doc khoa): 6 file clusters_<seed>.parquet ton tai, khoa duy nhat moi seed, moi khoa nam trong
clusters_unique, so seed moi cum = n_seeds, khong co dong 2026 -> anh xa u dung. Khoa: --real WRONG -> rc 1 "refused"
o scan_b1 / scan_a1 / report_scan, khong ghi file; khong co co -> tu choi. Manifest: sha code, feat_hourly, clusters_unique,
main_family.json, args (nperm, seed fake), gio UTC; seed hoan vi co dinh trong code (xem V1).

## 4. Phat hien
VUA
- V1 Manifest KHONG ghi sha nguon ket qua that: clusters_<seed>.parquet (scan_b1.py:238-245) va kline BTC/ETH
  (scanlib.py:273-281). Khong anh huong so, anh huong kha nang tai lap. Xu ly KHONG sua code: lenh RUN muc 7 ghi sha truoc.
- V2 Dung co DEV bao (4,4-7,3 %; r6/r8/r10) do tren dayperm.run_day + fastfam (IC xap xi; c2_day dien z NaN = 0 truoc xep
  hang), KHONG phai duong chinh xac b1day.run cua scan_b1. Khac nhau o f06 skew_m (15/196 ngay NaN) va C2r. Toi do lai tren
  ban tham chieu khop tuyet doi voi scan_b1 (muc 5-6): 3,0-9,0 % -> van <= 12 %. Khong chan.
- V3 Khi ket qua ngay tu tuong quan AR(0,5), P3 hoi long voi dac trung ben: p <= 0,05 = 7,5 % (f01), 7,2 % (f08) (S 1000,
  SE ~0,7 %); BAC-1 tung phep 1,0-2,2 %. Tinh chat thiet ke, khong phai loi code. Doc "p tho <= 0,05" o B1 than trong.
NHO
- N1 report_scan.py:53 tieu de "122 phep" -> dung la 121.
- N2 Bang B1 khong co cot N ngay khong NaN tung phep (f06: 181/196); chi co N ngay chung o tieu de.
- N3 report_scan.py:19 dinh dang '%.4g': q sat 0,05 co the hien "0.05" trong khi tier KHONG; cot tier la quyet dinh.
- N4 report A1 in "p_family max-T" (da biet long) o tieu de canh min-p (report_scan.py:28-29); min-p in float tho.
- N5 dayperm.py:188-194 tinh R_d / P_d bang float32 (sai so ~1e-9 tuyet doi); ban float64 cua toi khop IC 3,6e-12, p trung.
- N6 b1day.py:92 cfg.get('q_bac1_B1_main', 0.10): mac dinh 0,10 neu thieu khoa; json hien co khoa 0,05 (sha khoa) -> on.
- N7 scan_b1.py:174,252 --perm ghi de duoc phep hoan vi; manifest ghi args; lenh RUN khong dung --perm.
- N8 --ext: code van tinh q/tier BH cho bang mo rong (ERRATA3 H5: "khong FDR"); report khong in EXT -> bo qua cot q/tier EXT.
- N9 dayperm.merge_strata co the gop tang qua ranh nam neu tang < 6 (comment "strata never cross a year" khong dam bao
  tong quat); du lieu that khong gop -> khong anh huong.
- N10 Phan phoi min-p (fastfam.Acc / scanlib.minp_family) dung B luot khong gom quan sat that - chuan WY, khong anh huong.
- N11 A1 phep dot bien "off khac nhau moi dac trung" (cung tap off, thu tu khac) KHONG doi p tung phep (p chi phu thuoc tap
  off); chi doi min-p (0,6246 -> 0,6412). Khong phai loi, chi la gioi han kiem.
- N12 Test cua DEV KHONG bat duoc dot bien o b1day (k+24h, C2r khong lam lai, nhat quan 2/4) va A1 lech +1h: test size /
  power chay dayperm.run_day, test_r10 chi kiem nhan/so phep, S5 chi kiem gio cho B1. Ban tham chieu cua toi bat duoc het
  (muc 5). De nghi: truoc moi lan doi code, chay lai phep doi chieu D.

## 5. Bang doi chieu D (tinh lai doc lap) va F (dot bien)
D. Ban tham chieu viet moi (scipy spearmanr vong lap + ban vector), P3 tu sinh lai, BH tu viet:
| phep | so sanh | max lech thong ke | max lech p | max lech q | nhat quan / bac |
|---|---|---|---|---|---|
| B1 ho chinh 6 phep (5 IC + C2r), scan_b1 --fake null --seed 3 --nperm 500 | ref vs B1DAY_main | 3,6e-12 | 0 (tai lap day hoan vi) | 0 | trung 6/6 |
| ban vector (dung cho E) vs vong lap | | 5,6e-17 | 0 | - | - |
| A1 BTC ho chinh 20 phep, scan_a1 --fake null --seed 3 --nperm 300 | ref vs A1_BTC parquet | 1,4e-17 | 0 (tai lap off) | 0 | trung 20/20 |
| A1 luoi moc 4 horizon | ref vs a1_frame | trung tuyet doi (5208/5205/5199/5187 moc) | | | |

F. Dot bien (ban copy trong thu muc tam; so voi ket qua goc = ref):
| dot bien | file | ban ref cua toi bat? | test DEV bat? |
|---|---|---|---|
| M1 F_d lay tai k+24h | dayperm.py:181 | CO (|dIC| 0,083, |dp| 0,62) | KHONG (null khong lo nhin truoc) |
| M2 bo phan tang (1 tang) | dayperm.py:186 | CO (|dp| 0,33) | co the (size n5, chi khi chay lai) |
| M3 P3 -> hoan vi doc lap | dayperm.py:215 | CO (|dp| 0,076) | co the (size P1, chi khi chay lai) |
| M4 C2r trong so chi tu luot that | b1day.py:30 | CO (|dp| 0,036 dong C2r) | KHONG |
| M5 nhat quan can 2 thay 3 | b1day.py:95 | CO (1 dong doi) | KHONG |
| M6 A1 dac trung lech +1h | scan_a1.py:47 | CO (|dIC| 0,003, |dp| 0,12) | KHONG |
| M7 A1 off khac thu tu moi dac trung | scan_a1.py:54 | chi min-p doi (N11) | KHONG |

## 6. Dung co tu do (E) - ban tham chieu (= scan_b1 chinh xac), P3 seed rieng, B 500
Bo sinh cua toi (khong dung fake_outcomes): latent ngay + nhieu cum, skew_map, khong dung dac trung -> null that su.
fake_outcomes.py: null A1 = GARCH doc lap dac trung; null B1 = latent ngay/tuan/cum doc lap dac trung; dac trung chi vao o
kich ban hieu ung (beff/bmany/bhi). Khong doc ret/pnl that. -> bo sinh gia la null, khong ro ri.
| kich ban B1 (cau hinh chot: P3, q 0,05, 6 phep) | lan | >= 1 BAC-1 | p<=0,05 f01/f17/f08/f21/f06/C2r |
|---|---|---|---|
| EA ngay AR(0,5) | 300 | 9,0 % | 10,0/4,0/7,7/5,7/5,0/4,0 % |
| EA ngay AR(0,5), seed hoan vi khac | 1000 | 7,3 % | 7,5/5,1/7,2/4,5/5,2/4,6 % |
| EB phu thuoc so cum ngay (+0,5 sd latent theo log n, ngay sap 10 %/2 %) | 300 | 3,0 % | 6,0/2,7/4,3/3,7/4,7/5,0 % |
| EC ngay iid | 300 | 6,3 % | 3,0/4,3/6,7/5,7/8,7/4,0 % |
DEV bao 4,4-7,3 %: ket qua cua toi 3,0-9,0 % (SE ~1,4-1,7 % voi 300 lan) - tuong thich, deu <= 12 %.
A1 BTC ho chinh 20 phep, GARCH-t tu viet, dich vong B 200, 60 lan: >= 1 BAC-1 3,3 %; ti le p <= 0,05 5,25 % (DEV: 9,5 %
voi 200 lan; ca hai <= ~10 %; SE cua toi ~2,3 %).

## 7. G - report / DEV_SCAN; H - trang thai test DEV
- report_scan: nhan IN-SAMPLE, ho CHINH / KHAM PHA, N cum / ngay / tuan / tang, (i') "mo ta - khong dung co, khong xep bac",
  BAC-2 "theo doi": DUNG. Loi nho N1-N4. Report doc out/ chi khi co khoa.
- DEV_SCAN lenh RUN dung tham so mac dinh (B 2000, boot 1000, seed trong code); thoi gian/RAM do that hop ly
  (B1 ~2 min 0,67 GB; A1 ~11 min 0,64 GB moi ma). Lan chay fake cua toi: scan_b1 B500 31 s; scan_a1 B300 khong boot 61 s.
- r10_status.log: tat ca rc 0 (explore122 lan dau rc 1, chay lai 121 phep rc 0); S4 (test_s45 s4 S30 B100) rc 0,
  RESULT_s4_S30_B100.json co (C1/C2 muc cum - thiet ke cu, khong dung trong ho chinh).

## 8. LENH RUN (chi sau khi MASTER chap nhan; chay tu ~/claude_master/w3/opt/scan/code)
  test -z "$(ls ../out)" && sha256sum *.py ../test/main_family.json ../../feat/out/feat_hourly.parquet ../../b/out/clusters_*.parquet ../../raw/binance_perp_BTCUSDT_1h.parquet ../../raw/binance_perp_ETHUSDT_1h.parquet > ../logs/real_inputs_sha.txt
  nohup nice -n 15 /usr/bin/python3 scan_b1.py --real I_HAVE_A1_PASS > ../logs/b1_real.log 2>&1 &
  nohup nice -n 15 /usr/bin/python3 scan_a1.py --sym BTC --real I_HAVE_A1_PASS > ../logs/a1_btc_real.log 2>&1 &
  (sau khi 2 lenh tren xong) nohup nice -n 15 /usr/bin/python3 scan_a1.py --sym ETH --real I_HAVE_A1_PASS > ../logs/a1_eth_real.log 2>&1 &
  (mo ta, tuy chon) nice -n 15 /usr/bin/python3 scan_a1.py --sym BTC --ext --real I_HAVE_A1_PASS ; tuong tu ETH
  nice -n 15 /usr/bin/python3 report_scan.py --real I_HAVE_A1_PASS
Dieu kien DUNG (khong sua, khong chay lai, bao MASTER): sha code trong real_inputs_sha.txt hoac manifest khac muc 1;
out/ khong rong truoc chay; bat ky assert / traceback; rc != 0; thoi gian > 3x uoc (B1 > 10 min, A1 > 40 min);
manifest B1 n_days != 196, n_strata != 9, n_clusters != 6896, perm != P3, q_main != 0.05; A1 so moc khac 5208/5205/5199/5187 (BTC).
Khong them dac trung / horizon / nguong / phep sau khi thay so (ERRATA3 H6).

## 9. Khong kiem duoc
- Duong real_returns / load_real_outcomes chua chay voi gia tri that (chi kiem cau truc khoa).
- ETH: khong chay fake rieng (code chung, chi doi tien to + seed); ETH kline chi kiem gian tiep.
- E cho A1 chi 60 lan B 200; khong do ETH; khong do ho kham pha / phan du / hi-lo bang ban doc lap (chi so luong 121).
- Khong kiem CI bootstrap (khong xep bac) va rough_impact (mo ta in-sample).
