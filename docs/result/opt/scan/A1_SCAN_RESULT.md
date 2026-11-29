# A1_SCAN_RESULT - audit KET QUA THAT phep quet A1 / B1 (29/11/2026, agent A1-SCAN)
Dau vao: out/ (RUN 29/11 11:57-12:19 +07). Moi so IN-SAMPLE 2021-2025; 2026 chua mo (khong doc).

## PHAN QUYET: KET QUA DUNG (tinh toan). Canh bao dien giai o muc 0.
## 0. Rui ro / canh bao truoc
- B1: BAC-1 duy nhat (BTC_f01_dvol, IC ngay 0,192) KHONG chuyen thanh loi PnL in-sample: bo 20 % ngay co f01 thap nhat
  lam GIAM tong PnL o CA 6 seed (TB 111 252 -> 107 646, -3,2 %); chi 2022 tang, 2023 / 2025 giam. IC theo nam lech:
  2022 0,383 / 2023 0,059 / 2024 0,264 / 2025 0,047 (2 nam gan 0). Phan du F10 IC 0,130 p 0,036 (chi BAC-2) -> mot phan
  hieu ung la thong tin da biet (ret24 / RV7 / so cum). Duoi null ">= 1 BAC-1" ho chinh = 4-9 % (do o A1_SCAN): mot BAC-1
  don le la bang chung yeu-vua. min-p ho chinh 0,030.
- B1 kham pha: 1 phep dat q <= 0,10 + nhat quan: BTC_f16_liq IC 0,245, p = 0,0005 = 1/(B+1) (SAN p, khong phan giai
  duoc nho hon), q 0,060; nam 2022 chi 0,044. Nhan "kham pha" - gia thuyet, khong tu mo buoc sau.
- A1 BTC: 7/20 BAC-1 nhung gan nhu MOT hieu ung (DVOL muc / thay doi -> loi suat BTC sau do duong) dem lap qua horizon
  chong lan (h72 / h168 chong muc 8 h) va 2 dac trung tuong quan (f01, f17); them f06 skew h4. IC nho 0,03-0,08.
  Mot so phep "nhat quan" nho nam ~0 (f17 h168 y2025 0,004; f17 h4 y2025 -0,016). min-p 0,017.
- A1 ETH: 3/20 BAC-1 (deu ETH_f17_dvol_chg24, h4 / h72 / h168, q 0,080 sat nguong 0,10); min-p 0,132 (FWER KHONG dat).
- Kham pha A1 (648 moi ma): 0 phep dat ca BTC va ETH (q nho nhat 0,16 / 0,52).
- Khong co bat thuong ky thuat: khong p = 1/(B+1) hang loat (A1: 0; B1: 1 phep), khong |IC| > 0,3 o A1, N A1 >= 4 898.

## 1. Manifest / toan ven
- sha code trong 3 manifest = ban da audit (A1_SCAN.md muc 1). sha256sum -c logs/real_inputs_sha.txt: tat ca OK
  (feat dc3d22d5..., clusters_unique 9d7fde6b..., 6 clusters_<seed>, kline BTC d93d549e..., ETH daeeae61...).
- Tham so: B1 nperm 2000, P3, q_main 0,05, 196 ngay, 9 tang, 125 tuan, 6 896 cum, boot 1000. A1 nperm 2000, boot 1000,
  seed 20261128 (BTC) / 20261129 (ETH), 648 phep, ho chinh 20. Moc A1 5208/5205/5199/5187, dropped_vol0 = 0 ca 2 ma;
  t+h lon nhat 2025-12-31 20:00 UTC -> khong gia >= 2026. Log: khong WARNING / Traceback. Thoi gian B1 113 s, A1 631 / 624 s.

## 2. Tinh lai doc lap (ban tham chieu rieng, doc ret/pnl/kline that, P3 va off tai sinh)
| phan | so phep kiem | max lech thong ke | max lech p | q / bac / nhat quan |
|---|---|---|---|---|
| B1 ho chinh 5 IC + C2r | 6 | 3,9e-12 (IC nam 2,8e-10) | 0 | q 0, bac 0 lech, nhat quan 0 lech; min-p trung 0,02999 |
| B1 C2r 10 % | 1 | trung (0,003021) | 0 | - |
| B1 kham pha IC (30 ngau nhien + phep q<=0,10) | 30 | 2,8e-17 | 0 | BH tinh lai tu cot p: lech 0; nhat quan 121/121 trung |
| B1 hi / lo | 12 | 5,4e-9 | 0 | - |
| B1 phan du F10 (tu tinh ret24 / RV7 tu kline) | 5 | 2,8e-17 | 0 | - |
| A1 BTC ho chinh (loi suat tu tinh tu close) | 20 | 1,4e-17 | 0 | q 0, nhat quan 0 lech |
| A1 ETH ho chinh | 20 | 1,4e-17 | 0 | q 0, nhat quan 0 lech |
| A1 kham pha IC BTC / ETH | 30 / 30 | <= 2,8e-17 | 0 | BH 648 tinh lai lech 0; nhat quan 648/648 trung |
So phep: B1 kham pha 121 (41 ic + 41 hi + 39 lo); A1 648 moi ma (164 ic, 164 dec, 164 hi, 156 lo).

## 3. Bao cao md
A1_BTC.md / A1_ETH.md: 20/20 dong ho chinh khop parquet (dinh dang %.4g). B1.md khop parquet. Nhan IN-SAMPLE, ho chinh /
kham pha, (i') "mo ta - khong dung co, khong xep bac", BAC-2 "theo doi": dung. Loi nhan da biet: "122 phep" (dung 121).
Luu y doc: bang kham pha B1.md cung liet ke BTC_f01_dvol voi tier BAC-2 (q 0,20 trong ho 121) - BAC-1 cua no la o HO CHINH.

## 4. B1 ho chinh (196 ngay; P3; q 0,05)
| phep | IC | CI90 | p | q | bac | dau 2022/23/24/25 | N ngay |
|---|---|---|---|---|---|---|---|
| BTC_f01_dvol | 0,192 | 0,077..0,298 | 0,0050 | 0,030 | BAC-1 | + + + + (0,383/0,059/0,264/0,047) | 196 |
| BTC_f17_dvol_chg24 | 0,149 | 0,034..0,260 | 0,0295 | 0,088 | BAC-2 | + - + + | 196 |
| BTC_f08_vrp30 | 0,043 | -0,068..0,153 | 0,522 | 0,627 | KHONG | - + - - | 196 |
| BTC_f21_term72 | 0,068 | -0,038..0,185 | 0,340 | 0,510 | KHONG | + + + - | 196 |
| BTC_f06_skew_m | -0,017 | -0,138..0,096 | 0,803 | 0,803 | KHONG | + - - + | 181 |
| C2r (bo 20 %) | 0,00389 | - | 0,134 | 0,268 | KHONG | nam kiem 23/24/25 + + - | 196 |
min-p ho chinh 0,030. C2r ban 10 %: 0,00302, p 0,101. C2 tho 20 %: 0,00401 p 0,257; 10 %: 0,00462 p 0,054 (khong xep bac).
Phan du F10: f01 0,130 p 0,036 (BAC-2); f17 0,088 p 0,200; f08 0,022 p 0,741; f21 -0,065 p 0,285; f06 -0,077 p 0,343.
IC muc cum (doi chieu, dich vong): f01 0,103 p 0,0045; f17 0,056 p 0,073.
Uoc tho IN-SAMPLE bo 20 % ngay xau theo dac trung (TB 6 seed, PnL gia lap): baseline n 3 480 / PnL 111 252; bo theo f01
107 646; f17 93 507; f21 89 441; f06 88 092; f08 76 713 -> MOI bo loc deu giam PnL.
(i') IC(F, P_d) mo ta: BTC_f16_liq 0,215 p 0,0045; ETH_f16_liq 0,192 p 0,009; f01 0,134 p 0,089.

## 5. B1 kham pha (121, BH q 0,10 + nhat quan): 1 dat (BTC_f16_liq ic). 8 p nho nhat:
| phep | gia tri | p | q | nhat quan |
|---|---|---|---|---|
| BTC_f16_liq ic | 0,245 | 0,0005 | 0,060 | co |
| ETH_f16_liq ic | 0,217 | 0,0020 | 0,121 | co |
| BTC_f01_dvol ic | 0,192 | 0,0050 | 0,202 | co |
| BTC_f01_dvol lo | -0,0315 | 0,0110 | 0,259 | co |
| ETH_f16_liq hi | 0,0243 | 0,0135 | 0,259 | co |
| ETH_f01_dvol ic | 0,166 | 0,0145 | 0,259 | co |
| ETH_f18_dvol_chg72 ic | 0,170 | 0,0150 | 0,259 | co |
| BTC_f04_atm_l lo | -0,0286 | 0,0230 | 0,324 | co |
Nhom: f16 liq (3), DVOL muc / thay doi (4), atm_l (1).

## 6. A1 ho chinh
BTC: 7 BAC-1, 3 BAC-2, min-p 0,017. ETH: 3 BAC-1, 5 BAC-2, min-p 0,132.
| ma | phep | h | IC | p | q | nhat quan (n/5) |
|---|---|---|---|---|---|---|
| BTC | f17_dvol_chg24 | 4 / 24 / 72 / 168 | 0,034 / 0,048 / 0,078 / 0,066 | 0,0085 / 0,013 / 0,0010 / 0,0010 | 0,042 / 0,047 / 0,010 / 0,010 | 4 / 4 / 5 / 5 (BAC-1 ca 4) |
| BTC | f01_dvol | 4 / 24 / 72 / 168 | 0,030 / 0,060 / 0,075 / 0,089 | 0,027 / 0,0025 / 0,050 / 0,148 | 0,079 / 0,017 / 0,112 / 0,270 | 5 / 5 / 4 / 3 (BAC-1 h4, h24) |
| BTC | f06_skew_m | 4 | -0,035 | 0,014 | 0,047 | 5 (BAC-1) |
| BTC | f08_vrp30 | 4 / 24 | 0,023 / 0,044 | 0,097 / 0,043 | 0,194 / 0,107 | BAC-2 |
| ETH | f17_dvol_chg24 | 4 / 24 / 72 / 168 | 0,037 / 0,042 / 0,049 / 0,055 | 0,0085 / 0,026 / 0,012 / 0,011 | 0,080 / 0,130 / 0,080 / 0,080 | BAC-1 h4/h72/h168 |
| ETH | f01_dvol | 4 / 24 | 0,026 / 0,043 | 0,055 / 0,058 | 0,193 | BAC-2 |
| ETH | f08_vrp30 | 24 / 72 | 0,038 / 0,064 | 0,080 / 0,091 | 0,229 | BAC-2 |
Cac phep con lai p > 0,10. IC lon nhat theo h (BTC): h4 f06 -0,035; h24 f01 0,060; h72 f17 0,078; h168 f01 0,089.

## 7. A1 kham pha (648 moi ma): 0 dat ca BTC va ETH.
BTC 8 p nho nhat (q 0,16-0,18): f17 h72 ic 0,078; f17 h168 dec; f17 h168 ic; f18 h24 ic 0,078; f17 h72 dec; f17 h24 dec;
ETH_f18 h4 ic; f01 h24 ic -> 1 nhom (DVOL thay doi / muc).
ETH 8 p nho nhat (q 0,52-0,69): BTC_f10_pcr_vol h24 hi; BTC_f11_pcr_prem h4 hi; BTC_f17 h72 ic; BTC_f10 h24 dec;
BTC_f18 h24 ic; BTC_f11 h4 dec; BTC_f17 h168 ic; ETH_f17 h4 ic -> 2 nhom (put/call ratio; DVOL thay doi).

## 8. So BAC-2 (chi liet ke)
B1: ho chinh 1, phan du 1, to hop khac 2, kham pha 14. A1 BTC: ho chinh 3, kham pha 45. A1 ETH: ho chinh 5, kham pha 34.

## 9. sha256 file out/ da audit
A1_BTC.json b9ccf1899e4608e11decf958efe16376e366c2d1e1a61a5ea1d9ef6ee0218e8b
A1_BTC.md 611d2afa61f5f2ef99cc2779eb0f195426109fdbce79c1d6c2c45b6c116a306d
A1_BTC.parquet 84dc8f25d801d9ecd241ff019587e1d88bd9ccc744275e04548f587a9ff93a16
A1_ETH.json b8014f000de21746956dfa546ea3533e512a4665afd735ac8b2a7cd79c86df71
A1_ETH.md 61c15ece14c32698fc6ff42fc4857fe3c3f373437c0a73527012756f348c19f9
A1_ETH.parquet 5c5cd826e1c699bb9966c6ae37481580f504aafaf87c0bea1232d0ca1403260c
B1.md 88f7b0caf063cd7c1b902e3e65b3cd62231368561dc8d8abde1acb6e2ecc9288
B1DAY_MANIFEST.json a3f74ef955de0f213433514d5d5aa9822c04532f960a6b50dbb0570bc8f8be62
B1DAY_cluster_ic_reference.parquet c4712ece9dc96521afe8bf48cdba81bec61f49fdb374607b8fc2b9600c95f18b
B1DAY_combo_other.parquet 3ded5416df85f6f775e013d7fd5bf4a640234f3d339760a2d5098dcdbebc6c6b
B1DAY_descr_P.parquet a083c6f8ea53518ffd374373c3579c5e5878367895f13cd34b2c0d929cb18040
B1DAY_explore.parquet 9dfbfc0fb0cc0a79a5e98d255639fcc23dfdfa79db72dc16148bb4350aa008ad
B1DAY_impact_insample.parquet 4b2cc6ebb10a14e36482d38a4d0c372e2bd9faf5dce10c9f0e1944855a2a622e
B1DAY_main.parquet 9ec3bdf78fccceb14a7aeab57f401b2e789f806c50dff9312caf680b3904ae31
B1DAY_resid.parquet c5d5d6ad3b6dbb2abf67f3fbde09a60ac010472aab63e4c02c5c1d54bff33454

## 10. Khong kiem
CI bootstrap 90 % (khong tinh lai); A1 hi/lo/dec va phep A1 EXT (khong chay); uoc tho impact chi doc, khong tinh lai.
