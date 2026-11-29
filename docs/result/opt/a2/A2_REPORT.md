# A2 - he long / short BTC: ket qua REAL

> NHAN: so 2021-2025 la IN-SAMPLE cua chuong trinh (2026 = holdout chua mo). Cac nam kiem 2022-2025 la NGOAI MAU theo WFO mo rong (chon cau hinh tren du lieu < nam kiem), KHONG phai holdout. Dac trung chon tu A1 tren CHINH giai doan nay => co thien lech chon. Nam kiem 2022 chi co ~5 thang train va phan vi 365 ngay chua du cua so (M10).

B dich vong = 2000, seed offsets 20261202. Mode REAL.

## He options (4 he, BH q 0,05 tren 4 p)
| he | cau hinh 2022 / 23 / 24 / 25 | log-lai nam 22 / 23 / 24 / 25 | Sharpe ngay | maxDD | lenh | p | p_BH | bo 5 % lenh tot nhat | rho mua-giu | alpha mua-giu (p) | ket luan | tieu chi rot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC_f17_dvol_chg24 | q0.90/H72/SL0% / FLAT / FLAT / q0.90/H168/SL10% | -0.463 / 0.000 / 0.000 / -0.211 | -0.60 | 0.605 | 71 | 0.637 | 0.798 | -1.130 | 0.338 | -0.00054 (p 0.945) | KHONG | years,sharpe,maxdd,p,drop5 |
| BTC_f01_dvol | q0.80/H24/SL0% / q0.80/H72/SL0% / q0.80/H72/SL0% / q0.80/H168/SL0% | 0.030 / 0.247 / 0.013 / -0.109 | 0.15 | 0.461 | 193 | 0.184 | 0.521 | -0.824 | 0.169 | 0.00008 (p 0.389) | KHONG | sharpe,maxdd,p,drop5 |
| BTC_f06_skew_m | q0.80/H24/SL0% / q0.95/H168/SL10% / FLAT / q0.80/H72/SL10% | -0.437 / 0.000 / 0.000 / -0.255 | -0.76 | 0.519 | 140 | 0.798 | 0.798 | -1.296 | -0.298 | -0.00042 (p 0.933) | KHONG | years,sharpe,maxdd,p,drop5 |
| COMBO | q0.90/H24/SL5% / q0.95/H168/SL0% / FLAT / FLAT | -0.453 / 0.444 / 0.000 / 0.000 | -0.01 | 0.515 | 78 | 0.260 | 0.521 | -0.587 | 0.110 | -0.00003 (p 0.539) | KHONG | years,sharpe,maxdd,p,drop5 |

## Options so voi he sinh doi chi-dung-gia (B3)
| he | Sharpe he | Sharpe sinh doi | alpha / ngay (OLS len sinh doi) | beta | p alpha (bootstrap khoi tuan) | "options them thong tin" |
|---|---|---|---|---|---|---|
| BTC_f17_dvol_chg24 | -0.60 | -0.06 | -0.00044 | 0.291 | 0.937 | KHONG |
| BTC_f01_dvol | 0.15 | 0.23 | 0.00008 | 0.263 | 0.393 | KHONG |
| BTC_f06_skew_m | -0.76 | -inf | -0.00093 | 619151.028 | 0.868 | KHONG |
| COMBO | -0.01 | -1.09 | 0.00023 | 0.211 | 0.165 | KHONG |

## He sinh doi (cung khuon, khong dich vong)
| he | cau hinh 2022 / 23 / 24 / 25 | log-lai nam 22 / 23 / 24 / 25 | Sharpe ngay | maxDD | lenh | p | p_BH | bo 5 % lenh tot nhat | rho mua-giu | alpha mua-giu (p) | ket luan | tieu chi rot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| twin(BTC_f17_dvol_chg24) | q0.80/H24/SL5% / q0.90/H168/SL0% / q0.90/H24/SL0% / q0.80/H168/SL5% | -0.157 / -0.054 / -0.208 / 0.332 | -0.06 | 0.501 | 243 | - | - | -1.567 | 0.255 | -0.00013 (p 0.581) | - | - |
| twin(BTC_f01_dvol) | FLAT / q0.80/H168/SL0% / q0.80/H168/SL0% / q0.80/H168/SL0% | 0.000 / 0.254 / 0.188 / -0.216 | 0.23 | 0.303 | 47 | - | - | -0.134 | 0.144 | 0.00013 (p 0.335) | - | - |
| twin(BTC_f06_skew_m) | FLAT / FLAT / FLAT / FLAT | 0.000 / 0.000 / 0.000 / 0.000 | -inf | 0.000 | 0 | - | - | 0.000 | 0.000 | nan (p nan) | - | - |
| twin(COMBO) | q0.80/H72/SL0% / q0.80/H168/SL0% / q0.90/H24/SL0% / q0.90/H72/SL10% | -0.948 / -0.122 / 0.009 / -0.579 | -1.09 | 0.816 | 216 | - | - | -2.590 | 0.237 | -0.00120 (p 0.990) | - | - |

## ETH (B4, mo ta: cau hinh + dau cua BTC)
| he | Sharpe | log-lai nam 22 / 23 / 24 / 25 | maxDD | lenh | rho mua-giu ETH |
|---|---|---|---|---|---|
| BTC_f17_dvol_chg24 | -0.80 | -0.779 / 0.000 / 0.000 / -0.491 | 0.770 | 71 | 0.456 |
| BTC_f01_dvol | 0.03 | 0.114 / 0.359 / 0.559 / -0.980 | 0.745 | 193 | 0.007 |
| BTC_f06_skew_m | -0.78 | -0.781 / -0.119 / 0.000 / -0.218 | 0.735 | 157 | -0.273 |
| COMBO | -0.39 | -0.714 / 0.377 / 0.000 / 0.000 | 0.635 | 69 | 0.102 |

## Mua-va-giu (cung cua so 2022-2025)
BTC: Sharpe 0.31, maxDD 0.670, log-lai 0.639 (nam: -1.028 / 0.940 / 0.793 / -0.066).
ETH: Sharpe -0.08, maxDD 0.739, log-lai -0.215.

Tong: >= 1 he DAT: False; >= 1 he p_BH <= 0,05: False; options them thong tin: False.

sha256 code: a2lib.py be3d3eef8963, fakegen.py b7cca0c77a36, report_a2.py defc3417daa5, run_a2.py 4c334da3fe76, summarize.py 73815f1b49fe
