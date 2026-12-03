# GIAO VIEC CHO UNIDEEP (OpenClaw) - ENTRY_MICRO pha EM0 (03/12/2026)
Nguoi giao: MASTER (Claude), duoc owner chi dinh dieu phoi + audit. Tra loi bang tieng Viet, giu thuat ngu tieng Anh.
DOC TRUOC (chi doc, BAT BUOC): `~/claude_master/vz_e1_wt/docs/prereg/PREREG_ENTRY_MICRO_1203.md` (luat chinh - brief nay chi
huong dan thuc thi; mau thuan thi prereg thang). Mau code tham khao (chi doc, duoc chep sang code/ roi sua):
`~/claude_master/vz_e1_wt/research/analysis/exec_legs.py`, `exec_fetch.py`, `exec_measure.py`, ket qua cu `docs/result/EXEC_RESULT.md`.
Vai tro: DEV + RUN. Thu muc lam viec: `~/claude_master/w3/emicro/` (code/, out/, logs/, tmp/).

## LUAT AN TOAN (BAT BUOC - vi pham bat ky dieu nao = dung ngay, bao cao)
1. KHONG ket noi may production 242 (khong ssh / scp / rsync / curl toi 103.157.x.x, khong dung bat ky key trong ~/.ssh). KHONG
   chay bat ky script nao trong `ops/`, `deploy/`, `golive_*`, `install_*`, `*swap*`, `*rollback*`; KHONG dung toi bot live.
2. KHONG doc / in / copy noi dung file bi mat: `~/.ssh/*`, `*.env`, `keys*`, `PrivateConfig*`, `kaggle.json`, `~/.kaggle/*`,
   `~/.openclaw/openclaw.json`, `*.token`, `/proc/*/environ`; khong `ps e` / `ps auxe`; khong in bien moi truong.
3. CHI GHI trong `~/claude_master/w3/emicro/` (va thu muc tam `mktemp -d` trong /tmp, xoa dung duong dan khi xong). Moi thu muc
   khac (`~/claude_master/**`, `~/vz/**`, `~/src/**`, worktree git) = CHI DOC.
4. KHONG git ghi (commit / push / checkout / branch / worktree / reset / stash) o bat ky repo nao. KHONG Kaggle (ke ca list /
   download). KHONG cai dat (pip / npm / apt / sudo). KHONG cron / systemd / at / nohup / setsid / tien trinh nen song lau hon luot
   cua ban. KHONG kill / pkill tien trinh khong phai cua ban.
5. KHONG doc du lieu thi truong >= 2024-07-01 (loc ngay khi doc; assert trong code: moi ts < 1719792000000).
6. Tai nguyen: toi da 2 tien trinh `nice -n 15`; RAM < 4 GB moi tien trinh; KHONG tao file > 1 GB; tong dung luong thu muc
   lam viec <= 4 GB; dia trong may phai con >= 10 GB (kiem `df -m /` truoc moi buoc ghi lon; < 10 GB thi dung, bao cao).
   Job nang: `flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 <lenh>`.
7. Tai du lieu ngoai: CHI `https://data.binance.vision/data/futures/um/...` (daily aggTrades + monthly klines 1m), toi da 4 luong song song, kiem sha256 voi .CHECKSUM, cat cua so roi XOA zip ngay; KHONG goi Binance REST (fapi/api). Ghi `out/fetch_status.json` (resume duoc).
8. Logging Python dung `logging` (khong print trong code chinh). Moi so trong bao cao phai co lenh / script tai lap duoc.
9. Khong tu doi dinh nghia / nguong / tieu chi / tham so trong prereg. Cho nao chua ro: ghi CHOICES muc "[MO]" va DUNG.
   Khong chay them bien the ngoai prereg sau khi thay so. Bat thuong chua co bang chung: ghi "CHUA GIAI THICH".
10. Thoi gian (ms) luon int64; assert so phut; quy uoc GMT+7 vs UTC phai in ra 3 vi du kiem tay trong REPORT.

## VIEC (theo thu tu; moi buoc xong ghi PROGRESS.md + checkpoint, het luot thi dung va bao "chua xong buoc X")
EM0.1 Tap chan: doc 8 printDone `~/kaggle_sim/out/tsx-x14-{a1,s7,s13,s21,s99,s123,s777,s2024}/storage/printDone.csv` (start/end GMT+7
  dang 'YYYYMMDD HH:MM'; margin = notional; profit = ROI %; pnl USD). Loc start < 2024-06-16 00:00 +07. Xac dinh dong CHAN DAU cum
  (cot level/lastentry/...; ghi cach lam + so dem vao CHOICES_EM0.md; khong chac => [MO] va dung). Bang `out/legs.parquet`
  (seed, sym, s_ms UTC, margin, profit, pnl, pred15m, symbolPred, is_first) + `out/events.parquet` (su kien duy nhat (sym, s_ms), N).
  In so chan / su kien theo ky 2021H2, 2022, 2023, 2024H1.
EM0.2 Tai + cat:
  (a) aggTrades daily cho moi (sym, ngay UTC) chua [s_ms+60s, s_ms+150s]; giu cac print trong cua so do (+ print cuoi cung truoc
      s_ms+60s de co close_M) -> `out/agg/<sym>_<ngay>.npz` (t, p, q, is_buyer_maker).
  (b) klines 1m monthly cho moi (sym, thang) chua [s_ms - 7 ngay - 15', s_ms] -> giu cot open_time, quote_volume,
      taker_buy_quote_volume, close trong cua so do -> `out/kl/<sym>_<thang>.npz`.
  Luu y: file Vision cu co the KHONG co header; transact_time / open_time la ms UTC. Ghi tong dung luong da tai.
EM0.3 TIMING (prereg muc 1): tinh c(tau) cho moi su kien, L = 0,25 / 0,10 / 0,50; Delta = c(66,5) - c(64,5); bang theo ky, CI90
  bootstrap cum ngay +07 2000 lan seed 20261203; duong cong mo ta; danh gia 4 dieu kien (a)-(d) dung chu prereg.
EM0.4 FLOW (prereg muc 2): F1 tss15, F2 sellz cho chan dau a1 (va 8 seed robustness); z nhan qua; IC Spearman gop 2022-2024H1 +
  tung ky; Holm tren 2; bo 5 % chan lai nhat; corr voi pred15m, symbolPred; tilt mo ta.
EM0.5 Kiem hop le V1..V6 (prereg muc 3) + unit test (pytest hoac assert trong `code/test_em0.py`) - GHI KET QUA KIEM TRUOC moi so.

## DAU RA
`REPORT_EM0.md` (tieng Viet; muc 0 = ket qua kiem V1..V6; muc 1 TIMING ket luan GO-KY-THUAT / DONG theo dung 4 dieu kien; muc 2
FLOW ket luan QUA / KHONG QUA P0 tung dac trung; muc 3 dieu bat thuong), `CHOICES_EM0.md`, `SHA256SUMS_EM0.txt` (code + out chinh),
`out/em0_result.json` (moi so trong report). Tra loi cuoi luot: 10 dong tom tat + duong dan file.
