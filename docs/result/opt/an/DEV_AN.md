# DEV_AN - phan tich B2 (trailing) + B3 (DCA nong): dac ta + dung co tren KET QUA GIA (vong 1, 29/11)
Thu muc: ~/claude_master/w3/opt/b/an (code/ test/ logs/ work/). Chay voi OMP_NUM_THREADS=1 nice -n 15 (<= 2 tien trinh).
Vong 1 KHONG doc ket qua that: chi khung (b/out/clusters_unique.parquet: sym, t_first_utc, n_seeds; b/out/cf_flags.parquet:
ukey, excl_trail, excl_dca). anlib.load_real_outcomes(key) la duong doc that DUY NHAT, tu choi neu thieu khoa, chua cai dat.
| buoc | lenh | thoi gian | ra |
|---|---|---|---|
| test | OMP_NUM_THREADS=1 python3 test/test_an.py | 3.5 s | 7 test |
| dung co U | OMP_NUM_THREADS=1 nice -n 15 python3 code/size_an.py size --scen <ds> --runs 300 --B 500 --out logs/size_X.json | ~0.25 s / lan chay | ti le lan chay null co >= 1 BAC-1 |
| cong suat U | ... size_an.py power --scen n8_mix,n2_sameday --runs 200 --deltas ... --out logs/power_X.json | | ti le BAC-1 cua bo bi cay |
Import tu opt/scan (nguyen trang, vong 1 CHUA dung; se dung cho phan R): dayperm.py sha256 080c5dd5c06c1360d69ea06a9758fa25e2782f5e7e4301d10cc1f946e75b9697,
b1day.py sha256 bf35d798e2a95f23232fe3dfe60f69656c2e9a05326a75d11bd5f5ca9be4a645.
## Vong 2
| buoc | lenh | thoi gian | ra |
|---|---|---|---|
| dung co n1-n10 | bash code/chain_size2.sh 1 & bash code/chain_size2.sh 2 & | 25 min (2 tien trinh) | logs/size2_*.json |
| cong suat R | python3 code/size_an.py power --scen n2_sameday,n8_mix --runs 200 --B 500 --only R --betas 0.1,0.2,0.3,0.5,0.8 --out logs/power_R.json | 7 min | |
| tong hop + luat | python3 code/summ_an.py | 2 s | logs/SUMM_AN.md |
| test | OMP_NUM_THREADS=1 python3 test/test_an.py && python3 test/test_an2.py | 10 s | 7 + 8 test |
| gia dau-cuoi | python3 code/run_an.py --fake n2_sameday --seed 7 --B 40 --family-override '{"U":["hac5",0.1],"WFO":["flipwk_t",0.05],"R":["P3",0.1]}' | 2 s | logs/fake_report_*.json |
| RUN THAT (CHUA CHAY) | cd ~/claude_master/w3/opt/b/an && OMP_NUM_THREADS=1 nohup nice -n 15 python3 code/run_an.py --real I_HAVE_A1_PASS > logs/run_real.log 2>&1 & | uoc ~1 min (gia B 2 000: 4 s phan tich) | out_an/REPORT_AN.json (+ manifest) |
