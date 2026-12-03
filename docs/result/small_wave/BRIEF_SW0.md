# GIAO VIEC CHO UNIDEEP (OpenClaw) - SMALL_WAVE pha SW0 (03/12/2026)
Nguoi giao: MASTER (Claude), duoc owner chi dinh dieu phoi + audit. Tra loi bang tieng Viet, giu thuat ngu tieng Anh.
DOC TRUOC (chi doc, BAT BUOC): `~/claude_master/vz_e1_wt/docs/prereg/PREREG_SMALL_WAVE_1203.md` (luat chinh; mau thuan thi prereg
thang); `~/claude_master/w3/wave/WG0_REPORT.md`, `BRIEF_WG0.md`, `code/wg0_lib.py` (tai lap gate co bo coin dang giu + skipFull);
`~/claude_master/vz_e1_wt/research/analysis/gate_offline.py`; `~/claude_master/w3/opt/b/out/PARITY_B.md` + `~/claude_master/w3/opt/b/code/exit_engine_b.py`
(engine thoat, cau hinh NEN); `~/claude_master/w3/idle/` bai hoc doc Aerospike `test.kline_1m_opt` (khoa phut +07 `YYYYMMDD-HHMM`,
snappy + `aprobe.parse_map` o `~/claude_master/gst1030/wt/research/analysis/`).
Vai tro: DEV + RUN. Thu muc lam viec: `~/claude_master/w3/swave/` (code/, out/, logs/, tmp/).

## LUAT AN TOAN (BAT BUOC - vi pham bat ky dieu nao = dung ngay, bao cao)
1. KHONG ket noi may production 242 (khong ssh / scp / rsync / curl toi 103.157.x.x, khong dung bat ky key trong ~/.ssh). KHONG
   chay bat ky script nao trong `ops/`, `deploy/`, `golive_*`, `install_*`, `*swap*`, `*rollback*`; KHONG dung toi bot live.
2. KHONG doc / in / copy noi dung file bi mat: `~/.ssh/*`, `*.env`, `keys*`, `PrivateConfig*`, `kaggle.json`, `~/.kaggle/*`,
   `~/.openclaw/openclaw.json`, `*.token`, `/proc/*/environ`; khong `ps e` / `ps auxe`; khong in bien moi truong.
3. CHI GHI trong `~/claude_master/w3/swave/` (va thu muc tam `mktemp -d` trong /tmp, xoa dung duong dan khi xong). Moi thu muc
   khac (`~/claude_master/**`, `~/vz/**`, `~/src/**`, worktree git) = CHI DOC.
4. KHONG git ghi (commit / push / checkout / branch / worktree / reset / stash) o bat ky repo nao. KHONG Kaggle (ke ca list /
   download). KHONG cai dat (pip / npm / apt / sudo). KHONG cron / systemd / at / nohup / setsid / tien trinh nen song lau hon luot
   cua ban. KHONG kill / pkill tien trinh khong phai cua ban.
5. KHONG doc du lieu thi truong >= 2024-07-01 (loc ngay khi doc; assert trong code: moi ts < 1719792000000).
6. Tai nguyen: toi da 2 tien trinh `nice -n 15`; RAM < 4 GB moi tien trinh; KHONG tao file > 1 GB; tong dung luong thu muc
   lam viec <= 4 GB; dia trong may phai con >= 10 GB (kiem `df -m /` truoc moi buoc ghi lon; < 10 GB thi dung, bao cao).
   Job nang: `flock -w 3600 ~/claude_master/locks/oracle_heavy.lock nice -n 15 <lenh>`.
7. Tai du lieu ngoai: CAM (ke ca data.binance.vision). Chi dung du lieu noi bo da audit: res1109 kline close, Aerospike Oracle 127.0.0.1:3222 (CHI DOC, khong ghi bat ky set nao), printDone tsx-x14-*, mask skipFull cua WG0.
8. Logging Python dung `logging` (khong print trong code chinh). Moi so trong bao cao phai co lenh / script tai lap duoc.
9. Khong tu doi dinh nghia / nguong / tieu chi / tham so trong prereg. Cho nao chua ro: ghi CHOICES muc "[MO]" va DUNG.
   Khong chay them bien the ngoai prereg sau khi thay so. Bat thuong chua co bang chung: ghi "CHUA GIAI THICH".
10. Thoi gian (ms) luon int64; assert so phut; quy uoc GMT+7 vs UTC phai in ra 3 vi du kiem tay trong REPORT.
11. Bay da biet: printDone gio GMT+7; sp (symbolPred / score S1) THAP = TOT; close 1m x[i] -> tai phut i chi dung x[i-1] neu vao
    lenh TRONG phut i (o day vao o close nen t* da dong => dung toi x[t*]); phai ghi ro quy uoc ts cua file res1109 (dau hay cuoi nen)
    va kiem voi Aerospike tren 3 vi du.

## VIEC (theo thu tu; moi buoc xong ghi PROGRESS.md + checkpoint)
SW0.0 Tai lap gate a1 + 8 seed bang wg0_lib (giu chuan V1 cua prereg muc 5); bang `out/gate_min.parquet` (seed, minute, n_cand, max r/q_t,
  n_pass, book_full, n_held_top24).
SW0.1 D15 + phut nong + dot (prereg muc 2) -> `out/waves.parquet` (id, start, end, depth, bac Q1..Q5, so phut). Them dot WAVE_GATE (mo ta).
SW0.2 P0.1 (prereg muc 3) moi dot.
SW0.3 V2 parity engine (200 cum a1) - KHONG DAT thi DUNG.
SW0.4 P0.2 + P0.3 + P0.4.
SW0.5 Danh gia S-a..S-d dung chu prereg muc 4; V3, V4.

## DAU RA
`REPORT_SW0.md` (muc 0 = kiem V1..V4; muc 1 bang dot theo bac x ky: so dot, % 0 PASS, ly do; muc 2 ROI P0.2 vs P0.3 + CI; muc 3 P0.4;
muc 4 S-a..S-d DAT/KHONG; muc 5 bat thuong), `CHOICES_SW0.md`, `SHA256SUMS_SW0.txt`, `out/sw0_result.json`. Tra loi cuoi luot: 10 dong
tom tat + duong dan file.
