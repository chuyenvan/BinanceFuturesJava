# RESULTS_SUMMARY_A2 - do dung co / cong suat tren KET QUA GIA (29/11, 16:36); B = 200; code dong bang (SHA256SUMS_A2.txt)
Tao boi logs/tab.py (chi doc logs/*.jsonl). Dong 'POWER' eff_05b / eff_08b co the CHUA du 40 lan (xem n).
```
NULL
N1 100 200 any_pass 0.000 any_pBH 0.050 any_adds 0.000 praw 0.08 / 0.07 / 0.03 / 0.06 twin_pass_any(ex p) 0.01 n=100 p_alpha_twin<=.05 any 0.04
N2 100 200 any_pass 0.000 any_pBH 0.070 any_adds 0.000 praw 0.07 / 0.04 / 0.10 / 0.09 twin_pass_any(ex p) 0.02 n=59 p_alpha_twin<=.05 any 0.10
N3 100 200 any_pass 0.010 any_pBH 0.040 any_adds 0.000 praw 0.07 / 0.02 / 0.02 / 0.03 twin_pass_any(ex p) 0.03 n=100 p_alpha_twin<=.05 any 0.05
N4 100 200 any_pass 0.000 any_pBH 0.030 any_adds 0.000 praw 0.03 / 0.04 / 0.07 / 0.03 twin_pass_any(ex p) 0.02 n=61 p_alpha_twin<=.05 any 0.03
N5 100 200 any_pass 0.010 any_pBH 0.010 any_adds 0.010 praw 0.04 / 0.03 / 0.08 / 0.02 twin_pass_any(ex p) 0.02 n=100 p_alpha_twin<=.05 any 0.05
POWER
eff_05 40 beta 0.0132 IC24 f17 mean 0.026 any_pass 0.00 any_pBH 0.00 any_adds 0.00
  BTC_f17_dvol_chg24  pass 0.00 | years 0.05 sharpe 0.00 maxdd 0.03 ntr 0.97 p 0.00 drop5 0.00 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.25
  BTC_f01_dvol        pass 0.00 | years 0.05 sharpe 0.00 maxdd 0.05 ntr 0.60 p 0.00 drop5 0.05 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.43
  BTC_f06_skew_m      pass 0.00 | years 0.10 sharpe 0.05 maxdd 0.12 ntr 0.75 p 0.00 drop5 0.03 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.37
  COMBO               pass 0.00 | years 0.25 sharpe 0.03 maxdd 0.00 ntr 0.95 p 0.00 drop5 0.03 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.17
eff_08 40 beta 0.0285 IC24 f17 mean 0.059 any_pass 0.07 any_pBH 0.25 any_adds 0.05
  BTC_f17_dvol_chg24  pass 0.07 | years 0.47 sharpe 0.33 maxdd 0.20 ntr 1.00 p 0.15 drop5 0.15 bh 1.00 | p_alpha_twin<=.05 0.15 adds 0.05 twin_pass(ex p) 0.00 | sharpe med 0.44
  BTC_f01_dvol        pass 0.00 | years 0.20 sharpe 0.07 maxdd 0.07 ntr 0.72 p 0.00 drop5 0.05 bh 1.00 | p_alpha_twin<=.05 0.03 adds 0.00 twin_pass(ex p) 0.03 | sharpe med 0.02
  BTC_f06_skew_m      pass 0.00 | years 0.05 sharpe 0.03 maxdd 0.03 ntr 0.82 p 0.03 drop5 0.03 bh 1.00 | p_alpha_twin<=.05 0.03 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.34
  COMBO               pass 0.00 | years 0.33 sharpe 0.10 maxdd 0.05 ntr 0.97 p 0.07 drop5 0.05 bh 1.00 | p_alpha_twin<=.05 0.07 adds 0.00 twin_pass(ex p) 0.00 | sharpe med 0.07
eff_05b 30 beta 0.0255 IC24 f17 mean 0.052 any_pass 0.00 any_pBH 0.13 any_adds 0.00
  BTC_f17_dvol_chg24  pass 0.00 | years 0.43 sharpe 0.20 maxdd 0.07 ntr 1.00 p 0.13 drop5 0.03 bh 1.00 | p_alpha_twin<=.05 0.10 adds 0.00 twin_pass(ex p) 0.00 | sharpe med 0.03
  BTC_f01_dvol        pass 0.00 | years 0.13 sharpe 0.00 maxdd 0.10 ntr 0.73 p 0.03 drop5 0.00 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.33
  BTC_f06_skew_m      pass 0.00 | years 0.07 sharpe 0.10 maxdd 0.13 ntr 0.70 p 0.03 drop5 0.13 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.37
  COMBO               pass 0.00 | years 0.30 sharpe 0.07 maxdd 0.03 ntr 1.00 p 0.00 drop5 0.00 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.17
eff_08b 22 beta 0.041 IC24 f17 mean 0.076 any_pass 0.18 any_pBH 0.45 any_adds 0.18
  BTC_f17_dvol_chg24  pass 0.18 | years 0.77 sharpe 0.45 maxdd 0.23 ntr 1.00 p 0.41 drop5 0.23 bh 1.00 | p_alpha_twin<=.05 0.50 adds 0.18 twin_pass(ex p) 0.00 | sharpe med 0.63
  BTC_f01_dvol        pass 0.00 | years 0.09 sharpe 0.00 maxdd 0.09 ntr 0.73 p 0.00 drop5 0.05 bh 1.00 | p_alpha_twin<=.05 0.00 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.07
  BTC_f06_skew_m      pass 0.00 | years 0.14 sharpe 0.05 maxdd 0.09 ntr 0.64 p 0.05 drop5 0.05 bh 1.00 | p_alpha_twin<=.05 0.05 adds 0.00 twin_pass(ex p) 0.00 | sharpe med -0.34
  COMBO               pass 0.00 | years 0.41 sharpe 0.18 maxdd 0.00 ntr 1.00 p 0.14 drop5 0.09 bh 1.00 | p_alpha_twin<=.05 0.14 adds 0.00 twin_pass(ex p) 0.00 | sharpe med 0.03
```
LUAT DUNG CO (MASTER): (i) >= 1 he DAT <= 5 %, (ii) >= 1 he p_BH <= 0,05 <= 7 % o moi kich ban -> DAT o N1-N5 (100 lan moi cai; N2 (ii) = 7,0 % dung bien). Khong dung bien the --shift year.
Luu y: 41 lan N2 + 39 lan N4 dau chay bang code vong 1 (ket qua sharpe/p/choice trung khit code moi - hoi quy seed 1000; khong co khoa 'twin' -> cot twin cua N2/N4 chi tren 59/61 lan).
