# A1_A2_RESULT - audit KET QUA that A2 (he long / short BTC) - 29/11/2026
Doi tuong: out/A2_REAL.json sha256 c8e6ea67df6ab58bebf405ad1bc7f87e2f51e47edc9484ea12ec2604df72eab2;
out/A2_REPORT.md sha256 2002e7f6ea357647b9a2d459296937fd66bceda0bbb1ea060fefa0f4fdf4658c. Khong sua out/ code/; khong chay
run_a2 --real; khong doc du lieu >= 2026-01-01 (assert trong ref: max ts 1h / 1m < 2026-01-01; lenh cuoi dong <= 2025-12-31 16:00).
Cong cu (thu muc tam, da xoa): refreal.py = engine tham chieu DOC LAP (vong lap tung lenh, tu doc raw 1h + 1m + funding, tu
tinh dau IC / nguong / WFO / tieu chi / bootstrap alpha); libreal.py = a2lib tren dict gia that do toi tu dung (khong khoa,
khong run_a2) de so tung lenh; p200.py = dich vong 200 luot qua run_a2.run_rows.

## (a) PHAN QUYET: KET QUA DUNG (tai lap doc lap). KHONG he nao DAT. Khong he nao p_BH <= 0,05. Options KHONG them thong tin.
Lech toi da ref doc lap vs JSON / lib (4 he): cau hinh chon tung nam TRUNG 16/16; danh sach lenh TRUNG (71 / 193 / 140 / 78);
loi suat tung lenh |dR| <= 5e-9 (do ref lam tron 1e-8); loi suat ngay |d| <= 2,3e-16; ynet, Sharpe, maxDD, drop5, rho, alpha
trung den 6 chu so; p alpha bootstrap (seed khac) 0.949/0.945, 0.416/0.389, 0.925/0.933, 0.528/0.539 (sai so MC).
p dich vong: 200 luot dau cua CUNG day do lech (xac nhan offsets(200) = 200 phan tu dau cua offsets(2000)):
f17 0.617 (json 0.637), f01 0.209 (0.184), f06 0.801 (0.798), COMBO 0.219 (0.260) - trong ~1,5 SE Monte Carlo => nhat quan.
BH 4 he tinh tay: p (0.637, 0.184, 0.798, 0.260) -> p_BH (0.798, 0.521, 0.798, 0.521) = JSON.
Manifest: code_sha256 trong JSON = logs/real_inputs.sha (5 file code); real_inputs.sha 15 dong (code, scanlib, CHOICES, feat,
raw x6) khop sha da audit; mode REAL, B 2000, shift circ, seed 20261202; phi / truot nam trong a2lib (sha khoa). real.log 4 dong
INFO, khong canh bao; logs/run_N1_x.log = ban sao cung 4 dong (setup_logging mac dinh scen N1). SHA256SUMS_A2 van khop.
Mua-va-giu BTC tinh doc lap = JSON.

## (b) 4 he options (OOS ghep 2022-2025, 1 461 ngay; log-lai)
| he | cau hinh 2022 / 23 / 24 / 25 | lai 22 / 23 / 24 / 25 | tong | Sharpe | maxDD | lenh | long/short (log-lai L / S) | p | p_BH | bo ceil5% lenh tot nhat | rho BH | alpha/ngay (p) | tieu chi DAT | KQ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f17_dvol_chg24 | q0.90/H72/SL0 / FLAT / FLAT / q0.90/H168/SL10 | -0.463 / 0 / 0 / -0.211 | -0.674 | -0.60 | 0.605 | 71 | 43/28 (-0.846 / +0.173) | 0.637 | 0.798 | -1.130 | 0.338 | -0.00054 (0.945) | nam X, Sharpe X, DD X, lenh V, p X, bo5 X, rho V | KHONG |
| f01_dvol | q0.80/H24/SL0 / q0.80/H72/SL0 / q0.80/H72/SL0 / q0.80/H168/SL0 | +0.030 / +0.247 / +0.013 / -0.109 | +0.181 | 0.15 | 0.461 | 193 | 74/119 (+0.320 / -0.140) | 0.184 | 0.521 | -0.824 | 0.169 | +0.00008 (0.389) | nam V(3/4), Sharpe X, DD X, lenh V, p X, bo5 X, rho V | KHONG |
| f06_skew_m | q0.80/H24/SL0 / q0.95/H168/SL10 / FLAT / q0.80/H72/SL10 | -0.437 / +0.0003 / 0 / -0.255 | -0.692 | -0.76 | 0.519 | 140 | 33/107 (+0.281 / -0.973) | 0.798 | 0.798 | -1.296 | -0.298 | -0.00042 (0.933) | nam X, Sharpe X, DD X, lenh V, p X, bo5 X, rho V | KHONG |
| COMBO | q0.90/H24/SL5 / q0.95/H168/SL0 / FLAT / FLAT | -0.453 / +0.444 / 0 / 0 | -0.009 | -0.01 | 0.515 | 78 | 22/56 (-0.241 / +0.232) | 0.260 | 0.521 | -0.587 | 0.110 | -0.00003 (0.539) | nam X, Sharpe X, DD X, lenh V, p X, bo5 X, rho V | KHONG |
Tieu chi (g) rho: |rho| <= 0,5 o ca 4 => dat ma khong can alpha. Phan vi 95 % Sharpe dich vong: 0.39 / 0.53 / 0.42 / 0.52.

## (c) He sinh doi chi-dung-gia (cung khuon, B = 0) + alpha options ~ sinh doi
| cap | cau hinh sinh doi 22/23/24/25 | lai 22/23/24/25 | Sharpe | maxDD | lenh (L/S) | alpha options vs sinh doi /ngay (p) | options them TT |
|---|---|---|---|---|---|---|---|
| f17 <-> P1 | q0.80/H24/SL5 / q0.90/H168/SL0 / q0.90/H24/SL0 / q0.80/H168/SL5 | -0.157/-0.054/-0.208/+0.332 | -0.06 | 0.501 | 243 (126/117) | -0.00044 (0.937) | KHONG |
| f01 <-> P2 | FLAT / q0.80/H168/SL0 x3 | 0/+0.254/+0.188/-0.216 | 0.23 | 0.303 | 47 (28/19) | +0.00008 (0.393) | KHONG |
| f06 <-> P3 | FLAT x4 | 0 | -inf (khong lenh) | 0 | 0 | -0.00093 (0.868)* | KHONG |
| COMBO <-> {P1,P2,P3} | q0.80/H72/SL0 / q0.80/H168/SL0 / q0.90/H24/SL0 / q0.90/H72/SL10 | -0.948/-0.122/+0.009/-0.579 | -1.09 | 0.816 | 216 (123/93) | +0.00023 (0.165) | KHONG |
* sinh doi f06 khong co lenh => run_a2 108-109 hoi quy len bien gia 1e-12 x t: beta 619151 vo nghia (bao cao in ra). Khong anh
  huong ket luan (he f06 khong DAT). Sinh doi f01 (chi gia) Sharpe 0.23 > options f01 0.15.

## (d) ETH (dau + cau hinh BTC, mo ta) va mua-va-giu
ETH: f17 Sharpe -0.80, lai -0.779/0/0/-0.491, DD 0.770, 71 lenh; f01 0.03, +0.114/+0.359/+0.559/-0.980, DD 0.745, 193;
f06 -0.78, -0.781/-0.119/0/-0.218, DD 0.735, 157; COMBO -0.39, -0.714/+0.377/0/0, DD 0.635, 69. (Khong tinh lai doc lap.)
Mua-va-giu BTC 2022-2025: lai -1.028 / +0.940 / +0.793 / -0.066 (tong +0.639), Sharpe 0.31, maxDD 0.670 (ref doc lap trung).
ETH: Sharpe -0.08, tong -0.215, maxDD 0.739.

## (e) Bat thuong
1. FLAT nhieu: 5/16 nam-he dung ngoai (f17 2023+2024, f06 2024, COMBO 2024+2025) => tieu chi 3/4 nam gan nhu khong the dat
   voi f17 / f06 / COMBO bat ke OOS (CHI co f01 qua tieu chi nam).
2. 2022 (train ~5 thang) chiem phan lon lenh: f17 43/71, f06 86/140, COMBO 69/78, f01 99/193 - va 2022 lo nang o f17, f06,
   COMBO (-0.44..-0.46). Ket qua chu yeu phan anh nam kiem yeu nhat ve train (M10).
3. COMBO 2023 +0.444 tu 9 lenh; 1 lenh +0.264 log (~60 % lai 2023) => "nam duong" duy nhat cua COMBO don vao 1 lenh.
4. Lech chieu: f06 nghieng short 107/140, short lo -0.973 (long lai +0.281); f01 short 119/193 lo -0.140, long +0.320;
   f17 long lo -0.846; COMBO short lai +0.232, long lo -0.241. Khong he nao lai ca hai chieu.
5. Cau hinh nhay: f17 / f06 / COMBO doi q, H, SL giua cac nam; chi f01 on dinh q0.80 SL0 (H tang 24->72->168).
6. f06: 3 lenh te nhat deu -0.107 = cham SL 10 % (khop dung muc + chi phi) - dung co che.
7. ic24_full (IC toan mau 2021-2025, KHONG phai ngoai mau): f17 0.046, f01 0.059, f06 -0.013, f08 0.044 - cung bac IC ma do
   cong suat K6 cho ti le DAT 0-7 % => ket qua khong DAT nam trong du kien; K7: KHONG bac bo tin hieu A1.

## (f) KHONG kiem duoc / han che
- Khong chay lai 2 000 luot dich vong (chi 200 luot tien to, nhat quan). Khong tinh lai doc lap he sinh doi, ETH (chi doc JSON /
  lib); sinh doi duoc tai lap qua a2lib tren gia toi tu dung (so lenh + cau hinh trung JSON) - KHONG phai ref doc lap.
- JSON khong luu chuoi ngay / danh sach lenh => tieu chi DAT duoc tinh lai tu chuoi cua ref (trung JSON), khong tu JSON.
- Ref viet theo CUNG dac ta CHOICES / ERRATA5 / 5A: bat loi cai dat, khong bat loi dac ta.
- A2_REPORT.md khop JSON (doc tung o); nhan in-sample / thien lech chon / han che 2022 co; THIEU cong suat K6 + cach doc K7
  (MASTER da nhan them); p in 3 chu so (khong doi ket luan: p_BH nho nhat 0.521).
