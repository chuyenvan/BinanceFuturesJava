# DEV_SCAN - PROGRAM_OPT A1 / B1 scan (DEV-SCAN, 29/11/2026). Thiet ke: CHOICES_SCAN.md (muc DAC TA CHOT dau file).
Moi lenh chay tu ~/claude_master/w3/opt/scan/code, nice -n 15, /usr/bin/python3. KHOA: --real I_HAVE_A1_PASS (thieu -> tu choi).
Moi lenh --real ghi manifest (sha code, feat_hourly, clusters_unique, main_family.json, tham so, seed, gio UTC).
## RUN that (CHI sau A1 code PASS)
| buoc | lenh | thoi gian / RAM (uoc tu smoke + test) | ra (out/) |
|---|---|---|---|
| A1 BTC | nohup nice -n 15 /usr/bin/python3 scan_a1.py --sym BTC --real I_HAVE_A1_PASS > ../logs/a1_btc_real.log 2>&1 & | DO THAT (fake B=2000 + 1000 boot): 10 min 45 s, RAM 0,64 GB | A1_BTC.parquet, A1_BTC.json |
| A1 ETH | nohup nice -n 15 /usr/bin/python3 scan_a1.py --sym ETH --real I_HAVE_A1_PASS > ../logs/a1_eth_real.log 2>&1 & | ~11 min, RAM ~0,65 GB (nhu BTC) | A1_ETH.parquet, A1_ETH.json |
| A1 mo rong | nice -n 15 /usr/bin/python3 scan_a1.py --sym BTC --ext --real I_HAVE_A1_PASS (ETH tuong tu) | ~10 min | A1_BTC_EXT.* |
| B1 | nohup nice -n 15 /usr/bin/python3 scan_b1.py --real I_HAVE_A1_PASS > ../logs/b1_real.log 2>&1 & | DO THAT (fake B=2000, code cuoi): 1 min 57 s, RAM 0,67 GB | B1DAY_{main,explore,resid,combo_other,impact_insample,cluster_ic_reference}.parquet, B1DAY_MANIFEST.json |
| report | nice -n 15 /usr/bin/python3 report_scan.py --real I_HAVE_A1_PASS | < 1 min | A1_BTC.md, A1_ETH.md, B1.md |
Smoke fake da do (29/11): scan_a1 --fake null --seed 1 --nperm 200 --nboot 50 rc 0; scan_b1 --fake null --seed 1 --nperm 100 --nboot 20 rc 0 (~55 s);
report_scan --fake null_1 rc 0; report_scan (khong khoa) rc 1 (tu choi).
## Test (ket qua GIA): test/test_scan.py (S1/S2 cu), test_s45.py (S4/S5), test_r3..r9.py; tong hop test/RESULTS_SUMMARY.md.
