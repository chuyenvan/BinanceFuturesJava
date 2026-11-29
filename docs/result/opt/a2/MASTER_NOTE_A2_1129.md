# MASTER note 29/11/2026 - A2 (he long / short BTC theo dac trung options): KHONG he nao DAT

Luat: PROGRAM_OPT_1128 muc A + ERRATA5 (f80df76a) + ERRATA5A (7864b8d4). Chay that 29/11 17:23-17:28 (B = 2 000). A1_A2_RESULT.md
tai lap doc lap (engine tham chieu tren gia 1 phut that): cau hinh chon 16 / 16 trung, danh sach lenh trung, Sharpe / maxDD trung.

| he | loi suat log 2022 / 23 / 24 / 25 | tong | Sharpe ngay | maxDD | so lenh | p / p_BH |
|---|---|---|---|---|---|---|
| f17 dvol_chg24 | -0,463 / dung ngoai / dung ngoai / -0,211 | -0,674 | -0,60 | 0,605 | 71 | 0,637 / 0,798 |
| f01 dvol | +0,030 / +0,247 / +0,013 / -0,109 | +0,181 | 0,15 | 0,461 | 193 | 0,184 / 0,521 |
| f06 skew_m | -0,437 / +0,000 / dung ngoai / -0,255 | -0,692 | -0,76 | 0,519 | 140 | 0,798 / 0,798 |
| TO HOP | -0,453 / +0,444 / dung ngoai / dung ngoai | -0,009 | -0,01 | 0,515 | 78 | 0,260 / 0,521 |
| mua-va-giu BTC | -1,028 / +0,940 / +0,793 / -0,066 | +0,639 | 0,31 | 0,670 | - | - |

- Khong he nao qua p_BH <= 0,05; khong he nao dat Sharpe >= 0,7 hay maxDD <= 25 %; alpha so voi mua-va-giu khong co y nghia.
- Doi chung chi-dung-gia: he sinh doi cua f01 (bien dong thuc 30 ngay) co Sharpe 0,23 > 0,15 cua he options; alpha options-vs-sinh-doi
  p = 0,94 / 0,39 / 0,87 / 0,165 => KHONG co bang chung options them thong tin so voi gia.
- ETH (khong chinh): Sharpe -0,80 / 0,03 / -0,78 / -0,39.
- CONG SUAT (ERRATA5 K6, phai doc kem): voi tin hieu co IC 0,05-0,06 khuon nay chi DAT 0-7 % so lan ngay ca khi tin hieu co that;
  "khong DAT" vi vay KHONG bac bo tuong quan A1, chi noi no khong du lon de thanh mot he dung rieng. Nhung ket qua that con duoi
  muc "khong du": 3 / 4 he lo, he tot nhat (f01) Sharpe 0,15 va thua he sinh doi dung gia.
- Thien lech chon: 4 dac trung duoc chon tu A1 tren CUNG giai doan 2021-2025 (co loi cho he) - van khong dat.
- Bat thuong da soi: 5 / 16 nam-he dung ngoai; nam 2022 (train ~5 thang) lo nang o 3 he; nam duong duy nhat cua to hop (2023) don
  vao 1 lenh (~60 % lai nam); cau hinh nhay giua cac nam tru f01.
- Khong chinh tiep (khong doi q / H / SL, khong them dac trung, khong bo nam 2022) - do la chinh sau khi thay so.
