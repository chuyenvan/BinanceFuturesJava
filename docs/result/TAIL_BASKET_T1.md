# TAIL_BASKET T1 (F2 runner) - ket qua + audit MASTER (02/12/2026) - KET LUAN: F2 FAIL, DONG HUONG TAIL_BASKET

Luat: PREREG_TAIL_BASKET.md muc 3 + ERRATA1 muc 2 (f774a470). Claw ~/claude_master/w3/tail (BRIEF_T1 sha 155e6041), code/t1_runner.py co assert ts < 2024-07-01 cho moi chuoi gia/funding.

## So claw (A1, 2 364 chan dung cua so; loai 42 do cua so 14 ngay vuot moc)
| cau hinh | tong gain DEV (USD, sau phi+funding) | TB/chan 2022 | 2023 | 2024H1 | placebo p | BTC cung thoi diem | maxDD |
|---|---|---|---|---|---|---|---|
| T20 | -1 383 | -3,53 | +5,58 | -9,56 | 0,795 | 5 883 | 4 754 |
| T30 | +1 200 | -1,17 | +8,48 | -12,52 | 0,850 | 6 606 | 8 212 |
| T40 | +6 178 | -0,73 | +11,35 | -8,18 | 0,640 | 6 697 | 11 017 |
- Ca 3 cau hinh: 2022 va 2024H1 TB am, CI90 duoi < 0; placebo khong vuot (Holm p = 1); thua BTC giu cung thoi diem. Chi maxDD dat.
- 2023 dat rieng le (CI90 duoi > 0) nhung cua yeu cau MOI ky -> FAIL.

## MASTER tinh lai doc lap (/tmp/mau_idle.PVwp/t1chk.py: doc printDone + kline1m, tu viet trailing)
1. So chan A1 dung cua so: 2 369 (khop claw 2 369). Gia thoat X14 = entry x (1+profit/100): lech <= 1,1e-7.
2. 5 chan ngau nhien 2023-24, T30, lai gop truoc phi: ZRX 67,23 | UNFI 224,54 | LDO -59,88 | STX 66,66 | SKL 31,48 - khop claw toi 1e-5.
3. Tong lai gop T30 cac chan thoat nam 2022: -900,61 USD (claw -900,61); sau phi+funding -695 (claw chia ky theo cach khac: 598 chan, -700).
4. Chua tinh lai placebo (p 0,64-0,85 xa nguong 0,05, khong doi ket luan).

## Doi chieu du bao ghi truoc (ERRATA1 muc 3)
- Du bao: ky 2022 truot -> DUNG. Them: 2024H1 cung am du giu-14-ngay +20k - trailing bi rung ra trong song meme bien dong manh.
- Placebo p ~0,8: runner tren coin he vua thoat KHONG tot hon coin ngau nhien cung vol -> khong co "troi gia sau thoat" rieng cua he. Phan "bo lo" o T0 la beta/vol thi truong, khong phai alpha.

## Ket luan
F1 (ro) dong o T0 (T-A sai); F2 (runner) FAIL o T1. DONG HUONG TAIL_BASKET. Khong VALIDATION, khong Java sim.
Mo lai chi khi co gia thuyet moi co can cu khac (vd tin hieu rieng ve thoi diem pump), qua prereg moi.
