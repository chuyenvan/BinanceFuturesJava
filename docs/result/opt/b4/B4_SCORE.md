# B4 score (prereg docs/prereg/PREREG_B4_1129.md@609921f4 muc 2) - tu output da fetch, khong goi mang
CHI 2 seed => SANG LOC, khong phai kiem dinh thong ke (PREREG_B4 muc 2). IN-SAMPLE 2021-07..2025-12.
maxDD/CAGR/Calmar: equity MTM cuoi ngay (b+unP, sim.out). Loi suat nam = eq cuoi nam / eq cuoi nam truoc - 1.
D10J = BIEN THE JAVA (DCA chi xet o tick co tin hieu thi truong, khop CLOSE) - khong goi la xac nhan / bac bo phep muc cum.
PARITY_OK: {"A1": true, "S7": true}

| o | seed | trang thai | SCALE | n lenh | CAGR % | maxDD % | Calmar | LS 2022 % | LS 2023 % | LS 2024 % | LS 2025 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T15G2 | A1 | OK | - | 3337 | 37.84 | -20.04 | 1.888 | 4.81 | 76.53 | 39.76 | 32.65 |
| T15G2 | S7 | OK | - | 3334 | 37.77 | -19.95 | 1.893 | 8.72 | 72.00 | 40.64 | 31.02 |
| D10J | A1 | OK | 7.5 | 4470 | 42.73 | -20.44 | 2.090 | 2.91 | 90.32 | 63.24 | 24.77 |
| D10J | S7 | OK | 7.5 | 4414 | 39.45 | -20.84 | 1.893 | 0.12 | 77.96 | 57.10 | 28.54 |
| T15G2D10J | A1 | OK | 7.5 | 4499 | 40.08 | -22.55 | 1.777 | 4.79 | 86.92 | 47.24 | 26.22 |
| T15G2D10J | S7 | OK | 7.5 | 4518 | 37.75 | -22.53 | 1.675 | 1.69 | 83.29 | 43.45 | 28.24 |
| NEN | A1 | PARITY_OK | - | 3622 | 37.24 | -16.85 | 2.211 | 6.01 | 76.86 | 43.55 | 28.79 |
| NEN | S7 | PARITY_OK | - | 3548 | 35.67 | -17.69 | 2.016 | 5.74 | 66.89 | 42.82 | 31.43 |

## Mo ta bat buoc (PREREG_B4 muc 3, khong cham)
Ly do thoat = status leg dau moi cum (STOP_MARKET_DONE ~ trailing; STOP_LOSS_DONE gop time-stop / X14 / khac: khong tach duoc tu printDone). U proxy = margin dang chay / (b+unP) cuoi ngay (sim.out khong in U). So lan bi chan vao lenh do het von / slot: khong co trong output. So cum co gia <= -10 %: khong co trong output.
| o | seed | n cum | n lenh (leg) | U TB | U max | giu TB (h) | von TB / cum | funding | cum co leg 2 (bac grid 1) | drop leg 2 trung vi % | leg / cum | thoat (cum) | PnL 2022 | PnL 2023 | PnL 2024 | PnL 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T15G2 | A1 | 3261 | 3337 | 0.107 | 0.600 | 105.6 | 960 | -4061 | 60 / 3261 | -52.46 | {"1": 3201, "2": 47, "3": 10, "4": 3} | STOP_MARKET_DONE 1962, STOP_LOSS_DONE 1299 | 2079 | 36530 | 29935 | 36495 |
| T15G2 | S7 | 3258 | 3334 | 0.108 | 0.604 | 106.3 | 957 | -3963 | 61 / 3258 | -52.46 | {"1": 3197, "2": 48, "3": 11, "4": 2} | STOP_MARKET_DONE 1943, STOP_LOSS_DONE 1315 | 3743 | 35368 | 30859 | 35020 |
| D10J | A1 | 3569 | 4470 | 0.067 | 0.643 | 45.4 | 1192 | -3152 | 849 / 3569 | -11.62 | {"1": 2720, "2": 806, "3": 35, "4": 7, "5": 1} | STOP_MARKET_DONE 3143, STOP_LOSS_DONE 426 | 1265 | 40464 | 53783 | 34433 |
| D10J | S7 | 3509 | 4414 | 0.067 | 0.647 | 46.7 | 1066 | -2782 | 856 / 3509 | -11.62 | {"1": 2653, "2": 815, "3": 34, "4": 6, "5": 1} | STOP_MARKET_DONE 3061, STOP_LOSS_DONE 448 | 54 | 33942 | 44117 | 34688 |
| T15G2D10J | A1 | 3282 | 4499 | 0.119 | 0.657 | 102.3 | 1170 | -4836 | 1147 / 3282 | -11.60 | {"1": 2135, "2": 1092, "3": 42, "4": 11, "5": 2} | STOP_MARKET_DONE 2056, STOP_LOSS_DONE 1226 | 2096 | 41876 | 38519 | 33110 |
| T15G2D10J | S7 | 3280 | 4518 | 0.119 | 0.656 | 103.2 | 1073 | -4421 | 1171 / 3280 | -11.65 | {"1": 2109, "2": 1118, "3": 41, "4": 10, "5": 2} | STOP_MARKET_DONE 2026, STOP_LOSS_DONE 1254 | 728 | 38278 | 33145 | 32554 |
| NEN | A1 | 3559 | 3622 | 0.061 | 0.557 | 51.2 | 971 | -2511 | 53 / 3559 | -51.79 | {"1": 3506, "2": 44, "3": 8, "4": 1} | STOP_MARKET_DONE 3003, STOP_LOSS_DONE 556 | 2518 | 34231 | 34194 | 32502 |
| NEN | S7 | 3491 | 3548 | 0.061 | 0.572 | 52.6 | 907 | -2416 | 48 / 3491 | -51.79 | {"1": 3443, "2": 40, "3": 7, "4": 1} | STOP_MARKET_DONE 2923, STOP_LOSS_DONE 568 | 2394 | 29527 | 31439 | 33009 |

| o | ket luan | ghi chu / ly do |
|---|---|---|
| T15G2 | KHONG DAT | A1 Calmar 1.8884 <= NEN 2.2107; A1 maxDD -20.04% sau hon NEN -16.85% qua 2.0 diem; A1 nam loi suat > NEN = [2025] (1/4 < 3); S7 Calmar 1.8934 <= NEN 2.0159; S7 maxDD -19.95% sau hon NEN -17.69% qua 2.0 diem; S7 nam loi suat > NEN = [2022, 2023] (2/4 < 3) |
| D10J | KHONG DAT | A1 Calmar 2.0903 <= NEN 2.2107; A1 maxDD -20.44% sau hon NEN -16.85% qua 2.0 diem; A1 nam loi suat > NEN = [2023, 2024] (2/4 < 3); S7 Calmar 1.8935 <= NEN 2.0159; S7 maxDD -20.84% sau hon NEN -17.69% qua 2.0 diem; S7 nam loi suat > NEN = [2023, 2024] (2/4 < 3) |
| T15G2D10J | KHONG DOC | chi doc khi T15G2 va D10J deu DAT (PREREG_B4 muc 1); chi liet ke mo ta |

So o don DAT (T15G2, D10J): 0 / 2
