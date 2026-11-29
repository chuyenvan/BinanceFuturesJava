# DEV_A2 - nhat ky DEV-A2 vong 1 (29/11/2026)
Gioi han da giu: KHONG chay --real; khong tinh PnL / Sharpe / IC nao tren loi suat BTC / ETH that; chi doc dac trung that
(qua scanlib.Feat) va cau truc raw (schema, so dong, khoang ts, volume 0 - xem duoi). Chi ghi trong opt/a2/.

## Kiem cau truc du lieu that (khong loi suat)
- 1h BTC 52 608 nen 2020-01-01..2025-12-31 23:00, 1 nen volume 0; 1m 3 156 480 dong lien tuc, 369 phut volume 0 (filler).
- funding BTC/ETH 6 576 dong 2020-01-01..2025-12-31 16:00, calc_time lech ms (lam tron ve gio, assert < 1 phut).
- feat_hourly 61 368 dong 2019-01..2025-12-31 23:00; BTC_f01/f17 z90 tu 2021-04-23/24; f06 z90 tu 2019-02.

## Code
- code/a2lib.py: market_real (KHOA: scanlib.check_lock, sai/thieu token -> SystemExit), precompute (bang lenh moi moc x
  H x SL x chieu: R, dong gop ngay, moc ra), walk (di bo khong chong lenh, vector hoa qua B luot dich), run_system (dau
  train, nguong truot, 27 cau hinh x 4 fold, chon, OOS ghep), criteria, twin_feats, week_boot_alpha.
- code/run_a2.py: one_run dung CHUNG cho --fake va --real; --calib hieu chinh beta.
- code/fakegen.py: muc 6 CHOICES_A2.md.  code/summarize.py: bang ti le.
- sweep1.sh / sweep2.sh: lo chay gia (nohup nice 15, 2 tien trinh).

## Test (test/test_engine.py) - ALL TESTS PASS 13:32
flat (R = -0,18 % dung, tong dong gop ngay = ln(1+R), moc ra = i + H/8); funding (long -/short + 0,01 % x H/8);
SL (long SL 5 % khop dung muc, moc ke tiep dung; short khong cham ra dung gia); walk khong chong lenh; khoa real;
khong nhin truoc (nguong truot, dau train khong doi khi sua nhan >= Y); duong gia khong mo file raw/ (chan read_parquet).

## Toc do
B = 200: ~43 s / lan chay (3 he don ~5 s, to hop ~28 s do 36 lan rolling quantile tren 201 cot). 100 lan / kich ban
~72 phut / tien trinh.

## Vong 2 (29/11 14:00-)
- Sua theo MASTER: tieu chi (f) bo 5 % lenh TOT NHAT; alpha mua-giu luon bao; N5; bien the du phong `--shift year`
  (chua dung); chay theo khoi hang (CHUNK 201); nguong to hop tinh mot lan / (hang, mau dau), cat cuoi nam kiem.
- Hoi quy toc do: seed 1000 N2 B 200 code moi vs vong 1: sharpe, p, p_BH, so lenh, maxDD, cau hinh chon TRUNG khit
  (chi drop5 doi do doi dinh nghia). 33 s / lan (vong 1: 43 s).
- Test them (test/test_r2.py, ALL R2 TESTS PASS): engine tham chieu doc lap (vong lap python tung lenh, 9 cau hinh, 3 591
  lenh: trung R < 1e-12, cung lenh, tong ngay = tong ln(1+R)); WFO khong nhin truoc (thay gia tu 2023-01-01: cau hinh
  2022 / 2023 khong doi o 3 seed x 3 he) + DOT BIEN `_LEAK_DAYS = 200` (chon thay 200 ngay nam kiem) BI BAT 4/9 truong
  hop; he sinh doi chi dung `c` (chan read_parquet, ket qua trung khi chi dua {'c'}); lenh cuoi 2025: dat NaN moi nen tu
  2025-12-31 16:00 -> R / VAL / dong gop khong doi. test/test_engine.py van PASS. Bien the year: moi nguon cung nam lich.
- Do B = 2 000 (gia, seed 9999): 5:08 wall, RSS max 2,28 GB (1 tien trinh, nice 15). That them doc 1m (2 x 130 MB):
  du kien ~6 phut, < 3 GB.

## LENH RUN THAT (CHI chay sau khi A1 audit PASS; RUN agent kiem sha truoc)
cd ~/claude_master/w3/opt/a2 && sha256sum -c SHA256SUMS_A2.txt && mkdir -p out && nohup nice -n 15 python3 code/run_a2.py --real I_HAVE_A1_PASS --B 2000 --out out/A2_REAL.json > logs/real.log 2>&1 && python3 code/report_a2.py out/A2_REAL.json > out/A2_REPORT.md &
File ra: out/A2_REAL.json (moi so + code_sha256), out/A2_REPORT.md, logs/real.log (+ logs/run_N1_x.log). Thoi gian ~6 phut.
- 14:55: beta hieu chinh vong 1 SAI (noi suy 2 diem, 4 seed nhieu): IC24 thuc = 0,027 (beta 0,0132) va 0,056 (beta 0,0285).
  Them sweep5/6 (cho sweep3/4 xong roi chay, luon <= 2 tien trinh): beta 0,041 (IC ~0,08) va 0,0255 (IC ~0,05), 40 lan moi muc.
