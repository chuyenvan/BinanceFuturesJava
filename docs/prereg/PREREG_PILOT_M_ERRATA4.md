# PREREG_PILOT_M - ERRATA4 (02/12/2026, MASTER) - cap nhat jar ky vong cho K2 sau doi jar co chu dich

- Su kien: 30/11/2026 21:44 owner doi jar bot sang HOTFIX-NET1 (md5 55fe7e20516da9655e13a71104e68964), ghi o
  docs/result/pilot_m/EVENT_20261130_JAR_SWAP.md (685eb93e). Cong cu PILOT-M v5 (pilot_m_daily.py sha256 364ee37d...) gan cung
  JAR = '01cfbb43' (dong 44) => moi dong TOM TAT cua golive_monitor (jar=55fe7e20) bi tinh VI_PHAM K2.
- D=2026-11-30: VANG (K1 restart + K2 doi jar) - DUNG, giu nguyen (11c97ad5).
- D=2026-12-01: cham chinh thuc bang v5 = VANG chi vi K2 720/720 (moi dong latch=NONE, deadman=OK) - la loi hang so, khong phai su co.
  Giu nguyen ban chinh thuc (prereg muc 0: khong ghi de lan cham). Cham lai thong tin bang v6: XANH (docs/result/pilot_m/info/D_20261201_v6.*).
  Dong "Hai ngay VANG lien tiep cung muc K2 => xem nhu DO" KHONG ap dung: ca hai ngay deu do doi jar co chu dich da ghi su kien.
- Cong cu v6: chi doi DUNG 1 dong 44 JAR = '55fe7e20' (git diff 1+/1-); sha256 pilot_m_daily.py v6 =
  ca3bcd73930c8e0bf49494b1cce9aa3e2b1fe7bcd242fe6dd04f639bf8105a40. A1: MASTER doc diff (1 hang so). Ap dung tu D=2026-12-02.
- Luat moi: moi lan doi jar co chu dich phai kem ERRATA cap nhat JAR TRUOC ngay cham dau tien sau doi (neu rollback ve 01cfbb43 thi cung vay).
