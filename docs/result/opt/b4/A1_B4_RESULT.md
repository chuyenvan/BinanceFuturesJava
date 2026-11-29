# A1_B4_RESULT (29/11/2026) - audit KET QUA doc lap luoi B4 (sim Java toan he)

Pham vi: chi doc out/b4-*, out/r1-a3-*, b4_state/score, prereg, driver. Khong goi Kaggle, khong chay lenh driver, khong java.
Script tu viet (thu muc tam /tmp/a1b4r.Rzvc, da xoa): parse "Update YYYYMMDD HH:MM => b:X ... unP:Y" trong logs/sim.out.gz,
equity ngay = b+unP cua dong Update CUOI moi ngay (cung nguon voi driver RX_DAILY, code doc lap), printDone.csv doc bang csv.

## 0. Ket luan / canh bao truoc
- KET QUA DUNG: so tinh lai trung B4_SCORE.json tuyet doi (lech toi da 0.00e+00 tren CAGR, maxDD, Calmar, LS 2022-2025, 8 kernel).
- T15G2: KHONG DAT (rot (1) Calmar, (3) maxDD, (4) nam o CA 2 seed; chi qua (2) CAGR). D10J: KHONG DAT (rot (1), (3), (4) ca 2 seed;
  qua (2)). DAT-MANH: khong ap dung. T15G2D10J: KHONG DOC (prereg muc 1) - chi mo ta. Trung phan quyet driver.
- Ca 2 thay doi lam maxDD sau them 2.3-3.6 diem; phan quyet khong phu thuoc nhieu seed (moi tieu chi rot cung chieu ca 2 seed).
- Toan bo IN-SAMPLE 2021-07..2025-12; 2 seed = sang loc; D10J la BIEN THE JAVA (khop CLOSE tick tin hieu), KHONG phai xac nhan /
  bac bo phep muc cum.

## A. Toan ven + cau hinh
| kernel | ok | java_rc | jar | error.log | ngay dau-cuoi | n ngay | gap max | dong printDone | eq cuoi (=result.json) |
|---|---|---|---|---|---|---|---|---|---|
| b4-nen-a1 | True | 1 | cc0f9d11 | 0 dong | 20210701-20251230 | 1644 | 1 | 3622 | 145391 |
| b4-nen-s7 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 3548 | 138042 |
| b4-t15g2-a1 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 3337 | 148261 |
| b4-t15g2-s7 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 3334 | 147922 |
| b4-d10j-a1 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 4470 | 173415 |
| b4-d10j-s7 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 4414 | 156216 |
| b4-t15g2d10j-a1 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 4499 | 159384 |
| b4-t15g2d10j-s7 | True | 1 | cc0f9d11 | 0 | 20210701-20251230 | 1644 | 1 | 4518 | 147814 |
- java_rc = 1 kem ok = True o ca 8 (va r1-a3) - nhu chuong trinh truoc. error.log rong ca 8. Khong run dut som.
- Parity: md5 printDone b4-nen-a1 = r1-a3-a1 = 8986d3320262adfa593a3735762e87f5; b4-nen-s7 = r1-a3-s7 = 083e3de004271d736832124aef4d59d4.
  Metrics r1-a3 tinh lai: 37.24 / -16.85 / 2.211 (A1), 35.67 / -17.69 / 2.016 (S7) = NEN FAMILY2B.
- prof_run (chi khoa lien quan): NEN = r1-a3: ARM 0.07, GAP 0.03/0.03, DCA SCALE 6.0 WEIGHTS 1,1,1,1 (LEVELS mac dinh), FIX_B2 true,
  F_BASE 0.015. T15G2: ARM 0.15, GAP 0.02/0.02, DCA nhu NEN. D10J: ARM 0.07, GAP 0.03/0.03, LEVELS -0.10,-0.50,-0.75,-0.90,
  WEIGHTS 1,1,1,1,1, SCALE 7.5. T15G2D10J: ca hai. Dung overlay. Kich co leg: 6/4 = 7.5/5 = 1.5 x F_BASE = 2.25 % (giong NEN).
- Kiem hanh vi (khong chi config): gia thoat STOP_MARKET_DONE so voi entry, p5 / trung vi: NEN 4.00 / 6.00 %, T15G2 12.98 / 14.49 %,
  T15G2D10J-a1 7.44 / 14.50 % (=> arm 15 % gap 2 % co hieu luc that).
- CONC-PC SUMMARY blocked=0 ca 8 kernel. Khong co dong "[CONC-PC] SKIP".

## B. Tinh lai doc lap + tieu chi
| o | seed | CAGR % | maxDD % | Calmar | LS 2021 (mot phan) | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|
| NEN | A1 | 37.24 | -16.85 | 2.211 | 19.85 | 6.01 | 76.86 | 43.55 | 28.79 |
| NEN | S7 | 35.67 | -17.69 | 2.016 | 19.07 | 5.74 | 66.89 | 42.82 | 31.43 |
| T15G2 | A1 | 37.84 | -20.04 | 1.888 | 23.49 | 4.81 | 76.53 | 39.76 | 32.65 |
| T15G2 | S7 | 37.77 | -19.95 | 1.893 | 22.66 | 8.72 | 72.00 | 40.64 | 31.02 |
| D10J | A1 | 42.73 | -20.44 | 2.090 | 24.20 | 2.91 | 90.32 | 63.24 | 24.77 |
| D10J | S7 | 39.45 | -20.84 | 1.893 | 24.05 | 0.12 | 77.96 | 57.10 | 28.54 |
| T15G2D10J | A1 | 40.08 | -22.55 | 1.777 | 25.09 | 4.79 | 86.92 | 47.24 | 26.22 |
| T15G2D10J | S7 | 37.75 | -22.53 | 1.675 | 23.17 | 1.69 | 83.29 | 43.45 | 28.24 |
Lech so voi B4_SCORE.json: 0 (moi so). maxDD: ca 8 kernel day 20220513 (LUNA).

Tieu chi (so voi NEN cung seed):
| o | seed | (1) Calmar > NEN | (2) CAGR > NEN | (3) maxDD sau <= 2 diem | (4) nam > NEN >= 3/4 | ket |
|---|---|---|---|---|---|---|
| T15G2 | A1 | ROT 1.888 vs 2.211 | DAT +0.60 | ROT -3.19 diem | ROT 1/4 (2025) | KHONG |
| T15G2 | S7 | ROT 1.893 vs 2.016 | DAT +2.10 | ROT -2.26 diem | ROT 2/4 (2022, 2023) | KHONG |
| D10J | A1 | ROT 2.090 vs 2.211 | DAT +5.49 | ROT -3.59 diem | ROT 2/4 (2023, 2024) | KHONG |
| D10J | S7 | ROT 1.893 vs 2.016 | DAT +3.78 | ROT -3.15 diem | ROT 2/4 (2023, 2024) | KHONG |
=> T15G2 KHONG DAT, D10J KHONG DAT, DAT-MANH khong xet, T15G2D10J KHONG DOC. Trung verdict driver (n_dat 0/2).
(T15G2D10J chi mo ta: so voi NEN cung tot hon CAGR nhung Calmar 1.78 / 1.68, maxDD -22.5 - xau nhat luoi; khong dung de ket luan.)

## C. Mo ta bat buoc (cum = (sym, end) trong printDone; thoat = status leg dau)
| kernel | n cum | n leg | leg/cum | giu TB h | von TB/cum | U TB/max (proxy m/(b+unP)) | funding | PnL tong |
|---|---|---|---|---|---|---|---|---|
| nen-a1 | 3559 | 3622 | 1:3506 2:44 3:8 4:1 | 51.2 | 971 | 0.061/0.557 | -2511 | 110391 |
| nen-s7 | 3491 | 3548 | 1:3443 2:40 3:7 4:1 | 52.6 | 907 | 0.061/0.572 | -2416 | 103043 |
| t15g2-a1 | 3261 | 3337 | 1:3201 2:47 3:10 4:3 | 105.6 | 960 | 0.107/0.600 | -4061 | 113262 |
| t15g2-s7 | 3258 | 3334 | 1:3197 2:48 3:11 4:2 | 106.3 | 957 | 0.108/0.604 | -3963 | 112923 |
| d10j-a1 | 3569 | 4470 | 1:2720 2:806 3:35 4:7 5:1 | 45.4 | 1192 | 0.067/0.643 | -3152 | 138416 |
| d10j-s7 | 3509 | 4414 | 1:2653 2:815 3:34 4:6 5:1 | 46.7 | 1066 | 0.067/0.647 | -2782 | 121217 |
| t15g2d10j-a1 | 3282 | 4499 | 1:2135 2:1092 3:42 4:11 5:2 | 102.3 | 1170 | 0.119/0.657 | -4836 | 124385 |
| t15g2d10j-s7 | 3280 | 4518 | 1:2109 2:1118 3:41 4:10 5:2 | 103.2 | 1073 | 0.119/0.656 | -4421 | 112815 |
PnL tong printDone = eq cuoi - 35000 (khop, ca 8).

Ly do thoat (cum). STOP_MARKET_DONE (SM) ~ trailing. STOP_LOSS_DONE tach PROXY theo thoi gian giu leg dau: =168 h (time-stop),
=504 h (168 + gia han 336 h ngay loser = SIM_LOSER_TS_EXT), khac >168 h, <168 h. X14 KHONG tach duoc (log khong in ly do thoat).
| kernel | SM | SL 168h | SL 504h | SL khac >168h | SL <168h | ti le SM |
|---|---|---|---|---|---|---|
| nen-a1 | 3003 | 405 | 57 | 92 | 2 | 84.4 % |
| nen-s7 | 2923 | 413 | 59 | 94 | 2 | 83.7 % |
| t15g2-a1 | 1962 | 1019 | 85 | 193 | 2 | 60.2 % |
| t15g2-s7 | 1943 | 1045 | 85 | 183 | 2 | 59.6 % |
| d10j-a1 | 3143 | 307 | 48 | 70 | 1 | 88.1 % |
| d10j-s7 | 3061 | 324 | 50 | 73 | 1 | 87.2 % |
| t15g2d10j-a1 | 2056 | 970 | 79 | 175 | 2 | 62.6 % |
| t15g2d10j-s7 | 2026 | 999 | 80 | 172 | 3 | 61.8 % |

PnL theo nam (theo nam ngay dong leg):
| kernel | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| nen-a1 | 6947 | 2518 | 34231 | 34194 | 32502 |
| nen-s7 | 6674 | 2394 | 29527 | 31439 | 33009 |
| t15g2-a1 | 8222 | 2079 | 36530 | 29935 | 36495 |
| t15g2-s7 | 7932 | 3743 | 35368 | 30859 | 35020 |
| d10j-a1 | 8471 | 1265 | 40464 | 53783 | 34433 |
| d10j-s7 | 8416 | 54 | 33942 | 44117 | 34688 |
| t15g2d10j-a1 | 8784 | 2096 | 41876 | 38519 | 33110 |
| t15g2d10j-s7 | 8110 | 728 | 38278 | 33145 | 32554 |

Bi chan / so lenh vao: CONC-PC blocked=0 moi kernel; log khong dem so lan bi chan do het slot / het von (GATE_QUOTA_SKIP_WHEN_FULL=ON
nhung khong in so lan skip). Proxy: so dong SELRANK (chon vao) NEN 3311/3243, T15G2 3013/3010, D10J 3329/3269, T15G2D10J 3046/3044.
EXIT-CLAMP-118: NEN 204/196, T15G2 270/269, D10J 199/187, T15G2D10J 271/280.

D10J / ket hop - muc -10 %: cum co leg 2: D10J 849/3569 (23.8 %) A1, 856/3509 (24.4 %) S7; T15G2D10J 1147/3282 (34.9 %), 1171/3280 (35.7 %).
Do sau leg 2 so leg dau: D10J-a1 trong (-12.5,-9.5] 524, (-45,-12.5] 324, <= -45 1; trung vi -11.6 % (khop CLOSE tick tin hieu =>
truot qua -10 %; 324 cum vao leg 2 sau hon -12.5 %). MAU SO "so cum co gia <= -10 % trong khi giu": KHONG co trong output
(printDone khong in gia day cum, log khong in gia ngay) => khong tinh duoc ti le kich / co hoi.
PnL rieng leg 2 (=-10 %): D10J 27965 / 23678; T15G2D10J 20349 / 20373 (NEN leg 2 = muc -50 %: 6154 / 5810, khac nghia).
Von TB / cum: D10J 1192 / 1066 vs NEN 971 / 907 (+23 % / +18 %).

## D. Bat thuong / do on dinh
- Hai seed CUNG chieu tren moi tieu chi (rot cung (1) (3) (4), qua cung (2)).
- Nhieu seed cua NEN: CAGR 1.57 diem, Calmar 0.195, maxDD 0.84 diem. T15G2: dCAGR +0.60 / +2.10 (~ ngang nhieu), dCalmar -0.32 / -0.12,
  dmaxDD -3.19 / -2.26 (> nhieu). D10J: dCAGR +5.49 / +3.78 (> 2x nhieu), dCalmar -0.12 / -0.12, dmaxDD -3.59 / -3.15.
- DD khong chi mot giai doan: maxDD tu 2022-07 tro di: NEN -11.6 / -11.0; T15G2 -13.3 / -13.3 (dot 2024-03..07);
  D10J -16.2 / -15.7 (FTX 2022-11); T15G2D10J -17.7 / -17.7. => DD sau hon lap lai o LUNA, FTX, 2024 - khong phai 1 su kien.
- Loi D10J tap trung 2023-2024 (LS nam: +13.5 / +11.1 va +19.7 / +14.3 diem), THUA NEN 2022 (-3.1 / -5.6) va 2025 (-4.0 / -2.9).
  Bo nam tot nhat (2023), tich (1+r) 2022-2025 con lai: NEN 1.960 / 1.985; D10J 2.096 / 2.022; T15G2 1.943 / 2.003.
- Ti trong 10 cum lai nhat / PnL tong: NEN 7.1 / 7.1 %, T15G2 8.0 / 8.1 %, D10J 6.6 / 6.6 %, T15G2D10J 9.4 / 9.0 % => khong do vai lenh.
- T15G2: giu TB gap doi (51 -> 106 h), so cum giam 8.4 % / 6.7 %, SELRANK giam ~9 %, U TB tang 0.061 -> 0.107; ti le time-stop 168 h
  tang 11 % -> 31 % cum; funding am gap 1.6 lan. Giu lau lam giam so lenh vao (qua quota / slot - log khong dem truc tiep).
- D10J: leg 2 dong gop 20-25 % PnL tong; giu TB ngan hon NEN (45 vs 51 h) do DCA keo gia von xuong -> trailing kich som hon.
- Khong thay loi ky thuat: rc/ok/jar dong nhat, error.log rong, khoang ngay day du 1644 ngay, khong gap.

## E. Gioi han
- IN-SAMPLE 2021-07..2025-12 (holdout 2026 chua mo). 2 seed = sang loc, khong kiem dinh.
- D10J la bien the Java: DCA chi xet o tick co tin hieu thi truong, khop CLOSE (truot: trung vi -11.6 %, 38 % leg 2 sau hon -12.5 %),
  KHAC phep muc cum (moi nen, khop OPEN nen ke). Khong duoc goi la xac nhan / bac bo muc cum.
- Sim: SL bi quan, TP lac quan (MASTER_NOTE_F2B_1128.md dong 12); live kich stop theo MARK.
- Jar cc0f9d11 chua doi chieu voi nguon a8690d46.
- Khong tach duoc X14; time-stop chi la proxy theo thoi gian giu; khong co mau so cum gia <= -10 %; khong co so lan bi chan het slot/von;
  U la proxy margin / equity (sim khong in U sizing).

## sha256 file da dung
- B4_SCORE.json 672f9cb8f94d9aa6c6f1076d6b0f2168518cf5a43767e15efb2b4025a06e5a04
- B4_SCORE.md 4a8b4c0ed7d88c33915929bfc4f02ce1d51299993f60e7c83b455d5c8793bab3
- PREREG_B4_1129.md 019071101777ba04a0f21ee3f3a1a680049d42466101f8eb54fe952e6fc87a85
- b4_driver.py 2a07f0e65df8d77c24197d7d32ff1e6b1fccbe3157bc31edf84fe3447e44f45c (chi doc)
- printDone / sim.out.gz / result.json (16 ky tu dau):
  nen-a1 1eaf4cc6d23be876 / 9e16cbcfe987a5e6 / faca60b2ad8ec9b6; nen-s7 c32fece69663ab16 / 12d5b2799d9900ed / da241bbe4e6087a8
  t15g2-a1 7c3edb072c0cf9bc / 79a8121404b67c79 / 52af234f253031d3; t15g2-s7 b8e757be52aee7a7 / f5417e6147bcc5c3 / 0d30369e1f260321
  d10j-a1 db3d466bf44d9de7 / 398d1748aeb5073a / 80c85c0f2ccb224b; d10j-s7 253d16efb38a69c4 / 0330f3a42dc06641 / f41c0ea2b9decc3e
  t15g2d10j-a1 8ac53fcdcc7065c6 / cdb99cf2357e6ebc / 180c4a318fa99496; t15g2d10j-s7 d82a66c71949c402 / 8ac0c1d554930f02 / 7cb5584d63f79ed1
