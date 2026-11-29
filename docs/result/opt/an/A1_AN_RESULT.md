# A1_AN_RESULT - audit ket qua that B2/B3 (A1-B, 29/11/2026). REPORT_AN.json sha 4c3620a1ed397757...
PHAN QUYET: KET QUA DUNG (tai lap doc lap: U 17 phep T/t/p/q/nhat quan trung; WFO c*_Y, T, p trung; R 15/15 IC + p P3 trung
(dung chung day xoay dayperm); BH, sd ngay trung). Manifest = real_inputs_sha.txt; B 2000; 6817 cum, 196 ngay (2021:24,
2022:33, 2023:51, 2024:50, 2025:38), 139 ngay kiem, 118 tuan.

## CANH BAO TRUOC
1 Muc CUM, khong phai he: arm 15 % giu cum gap 2 lan (TB 101 h vs 51 h G0; trung vi 62 h vs 11 h; time-stop 36 % vs 15 %).
  ret/cum tang 3.73 -> 5.61 % nhung ret/gio-von GIAM (0.073 -> 0.055 %/h). Khong mo hinh slot/U/vao lai => hieu ung
  co the bien mat o he (FAMILY2B sim Java: 0 o trailing dat). DCA nong: von TB/cum +32 % (954 -> 1263).
2 79 cum bi loai la cum xau nhat cua arm cao: Delta thuc (engine, thieu DCA) TB -38 diem % (min -109) vs gan J6 5 % = -19.4.
  Gop lai ca 79 voi Delta thuc: T(T_0.15_0.02) 2.07 -> 1.65 diem %, van duong.
3 p cham san (1/2001) o 12/17 phep U va ca 2 WFO => p chi la can duoi; BAC-1 ro rang.
4 Khong bi vai ngay chi phoi: bo 5 ngay |D| lon nhat T_0.15_0.02 = 2.42 % (con tang); bo 2022 = 1.81 %. c*_Y on dinh.

## WFO (chinh): BAC-1 ca 2, qua J6
WFO_trail: c* = T_0.15_0.02 ca 3 nam; T 1.64 diem %/cum (t HAC 4.04), p 0.0005, q 0.0005; nam 2.03/1.44/1.38; J6 q05 1.49 (p .0015).
WFO_dca: c* = D_0.1_next_open ca 3 nam; T 1.10 (t 6.75), p .0005, q .0005; nam 1.00/1.42/0.80; J6 q05 1.07.
## U (diem %/cum, TB ngay; sd ngay; p; q; nhat quan; bac) - CW = trong so cum; dPnL = chenh tong PnL TB seed (USDT, G0 111247) - mo ta
T_.03_.02 -1.10 sd4.05 p.001 q.001 Y BAC-1 | CW -1.57 dPnL -41442
T_.03_.03 -1.07 sd4.08 p.001 q.001 Y BAC-1 | -1.51 -39972
T_.03_.05 -1.04 sd4.30 p.001 q.001 Y BAC-1 | -1.49 -39446
T_.05_.02 -0.33 sd3.22 p.163 q.198 Y - | -0.74 -20586
T_.05_.03 -0.34 sd3.17 p.157 q.198 Y - | -0.70 -19413
T_.05_.05 -0.21 sd3.65 p.480 q.480 Y - | -0.65 -19929
T_.07_.02 +0.06 sd0.65 p.282 q.300 N - | +0.02 +110
T_.07_.05 +0.18 sd1.86 p.234 q.266 N - | +0.07 -4
T_.10_.02 +1.04 sd2.44 p.0005 q.001 Y BAC-1 | +1.15 +27203
T_.10_.03 +0.99 sd2.41 p.0005 q.001 Y BAC-1 | +1.12 +25879
T_.10_.05 +0.96 sd2.86 p.0005 q.001 Y BAC-1 | +1.08 +24554
T_.15_.02 +2.07 sd4.84 p.0005 q.001 Y BAC-1 | +2.47 +53540
T_.15_.03 +2.02 sd4.81 p.0005 q.001 Y BAC-1 | +2.47 +54631
T_.15_.05 +2.05 sd5.03 p.0005 q.001 Y BAC-1 | +2.44 +53165
D_.1_open +1.08 sd1.83 p.0005 q.001 Y BAC-1 | +1.20 +37940
D_.2_open +1.10 sd2.04 p.0005 q.001 Y BAC-1 | +1.16 +37326
D_.3_open +0.85 sd2.59 p.0005 q.001 Y BAC-1 | +0.91 +25835
DCA CLOSE (can tren): 1.08 / 1.11 / 0.86 - gan nhu OPEN.
## R: 0/15 dat (q min 0.075). p <= 0.10: dvol|C_arm IC .187 p .005 q .075; dvol|C_gap .109 p .088; dvol|C_dca -.120 p .075;
dvol_chg24|C_dca -.128 p .076; skew_m|C_dca .155 p .066.
## Cong suat: MDE80 ~0.27 x sd ngay: T_.15_.02 1.3 diem %, T_.07_.02 0.17, D_.1_open 0.50, D_.2_open 0.55.
## Ket luan: o muc cum, arm cao (10-15 %) va DCA nong -10/-20 % tot hon G0 dang tin (WFO + U, qua J6); arm thap (3 %) te hon;
gap gan nhu khong anh huong. Phai xac nhan bang sim Java toan he (B4): hieu ung arm cao co the do giu von lau hon.
