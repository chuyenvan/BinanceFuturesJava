# RESULTS_SUMMARY - dung co + cong suat tren KET QUA GIA (khung that). Ngay chay 28-29/11/2026. Chi tiet: test/RESULT_*.json + logs/.
## A1 (dich vong; B = 500; 200 seed null; RESULT_s12a1_BTC_S200_B500.json, RESULT_r3_powa1_S200_B500.json)
- Null: p <= 0,05 ic 0,054 / dec 0,050 / hi 0,051 / lo 0,055; KS D 0,004; >= 1 BAC-1 (648) 0,5 %; ho chinh 20: >= 1 BAC-1 9,5 %, min-p 5 %.
- IC dat 80 % BAC-1: ho chinh 20 h4 ~0,053 / h24 ~0,09 / h72 ~0,15 / h168 ~0,20; ho 648 h4 ~0,09 / h24 ~0,15 / h72 ~0,24 / h168 > 0,20.
- S5: BH = tham chieu; ACF giu; can gio dung; khoa tu choi; tat dinh; fastfam vs chinh xac: lech bac 0/648 (5 seed).
## B1 muc cum, dich vong (BO - sai cau hoi): co hi/lo lech theo so ngay co phu (61 % / 38 % phep KS < 0,01; den 26 % bao dong). RESULT_r3_ks_*.
## B1 muc NGAY, hoan vi trong tang nua nam (RESULT_r6_size_S300_B1000.json; n3/n6/n6b 1 000 seed, khac 300; B = 1 000)
| >= 1 BAC-1, q 0,05 | n1 | n2 | n3 | n4 | n5 | n6 | n6b | n7 |
|---|---|---|---|---|---|---|---|---|
| P1 | 4,3 | 6,3 | 4,6 | 7,7 | 5,7 | 10,7 | 16,9 | 4,0 |
| P2L3 | 4,3 | 5,7 | 4,1 | 7,7 | 7,0 | 6,9 | 8,9 | 3,0 |
| P2L5 | 6,3 | 5,3 | 4,7 | 7,7 | 7,0 | 4,6 | 6,4 | 3,7 |
| P3 (CHON) | 6,7 | 7,3 | 5,1 | 7,7 | 6,7 | 6,8 | 7,5 | 5,7 |
- n5 KHONG phan tang: >= 1 BAC-1 57 % (q 0,10) -> phan tang can thiet.
- Cong suat ho chinh q 0,05 (RESULT_r6_power): IC ngay thuc 0,13 / 0,18 / 0,28 (rho 0,7): P3 0,21 / 0,46 / 0,90; P2L3 0,19 / 0,40 / 0,86;
  P2L5 0,19 / 0,37 / 0,85. IC ngay dat 80 % (P3) ~0,26.
- C2r (P3, ho chinh 6 phep; RESULT_r8_c2r_P3_B1000.json): p <= 0,05 3,9-5,7 % (n1-n7, n6b); >= 1 BAC-1 4,4-7,3 %.
- Cong suat C2r (RESULT_r9_c2r_power.json; 300 seed, B 1 000, 5 dac trung cung chieu): IC thuc tung dac trung ~0,07-0,10 /
  0,11-0,17 / 0,15-0,25 -> C2r BAC-1 0,02 / 0,09 / 0,30 (p <= 0,05: 0,09 / 0,14 / 0,34); "co >= 1 IC don BAC-1" 0,24 / 0,71 / 0,93.
## Vong 10 (29/11, code cuoi; b1day.py 2fdb3428)
- Test nhan nam C2r (test_r10.py label): PASS (y2022 = NaN, y2023..y2025 = gia tri nam kiem).
- Xac nhan cau hinh CHOT (P3, q 0,05, 6 phep; test_r8 seed 77, 300 seed, B 1 000): >= 1 BAC-1 n3 7,0 % / n6b 7,0 % / n7 4,0 %;
  C2r p <= 0,05 n3 4,0 % / n6b 6,0 % / n7 5,0 % - nhat quan voi vong 8 (5,5 / 7,3 / 4,4 %).
- n7 KS (ho kham pha, P3, 300 seed, B 1 000; RESULT_r10_n7ks.json): ti le p <= 0,05 trung binh R_ic 0,047 / R_hi 0,057 / R_lo 0,050 /
  P_ic 0,059; phep KS < 0,01: R_ic 22 % (4 long, 4 bao thu), R_hi 32 % (6 long), R_lo 23 %, P_ic 44 % (5 long, 5 bao thu; MAX 0,50).
  => IC(F, P_d) (tong PnL ngay) LONG manh o vai dac trung khi ket qua phu thuoc so cum/ngay: chi doc (i') nhu kham pha, khong tin don le.
- S4 C1 / C2 muc cum: xem logs/r10_test_s45.py_s4_--S_30_--B_100.log (thiet ke cuoi khong dung C1; C2r co dinh 5 dac trung).
- Thoi gian that (fake, B = 2 000): scan_b1 1 min 53 s, RAM 0,67 GB; scan_a1 (2 000 dich + 1 000 boot) > 11 min (dang do).
## Vong 11 (29/11, code cuoi): (i') IC(F_d, P_d) ra khoi BH -> ho KHAM PHA B1 = 121 phep (41 IC + 41 hi + 39 lo; MASTER ghi 122)
- Test explore122 (so phep 121, chi outcome R, (i') 41 dong mo ta q = NaN): PASS.
- Dung co ho kham pha 121 (P3, q 0,10 + nhat quan; 300 seed, B 1 000; RESULT_r10_explsize.json): lan chay co >= 1 BAC-1
  n1 6,0 % / n3 5,7 % / n6b 6,7 % / n7 5,3 %; ti le p <= 0,05 0,052-0,061.
- Smoke code cuoi: scan_b1 --fake B 2000 rc 0 (1 min 57 s, 0,67 GB); report_scan --fake null_9 rc 0.
