# MASTER note 29/11/2026 - B4 (PREREG_B4_1129 @609921f4): KHONG o nao DAT

Luoi sim Java toan he (jar cc0f9d11, 8 kernel, in-sample 2021-07..2025-12, seed A1 / S7). A1_B4_RESULT.md tinh lai doc lap
trung B4_SCORE.json tuyet doi; parity NEN trung r1-a3; overlay dung o tung o; arm 15 % co hieu luc that.

| o | seed | CAGR % | maxDD % | Calmar |
|---|---|---|---|---|
| NEN | A1 / S7 | 37,24 / 35,67 | -16,85 / -17,69 | 2,211 / 2,016 |
| T15G2 | A1 / S7 | 37,84 / 37,77 | -20,04 / -19,95 | 1,888 / 1,893 |
| D10J (bien the Java) | A1 / S7 | 42,73 / 39,45 | -20,44 / -20,84 | 2,090 / 1,893 |
| T15G2D10J (KHONG DOC theo luat; chi mo ta) | A1 / S7 | 40,08 / 37,75 | -22,55 / -22,53 | 1,777 / 1,675 |

- T15G2 KHONG DAT: rot (1) Calmar ca 2 seed, (3) maxDD sau hon NEN 3,19 / 2,26 diem, (4) so nam hon NEN 1 / 4 va 2 / 4; chi qua (2)
  CAGR (+0,6 / +2,1 diem - ngang do nhieu giua hai seed cua NEN 1,57 diem).
- D10J KHONG DAT: rot (1), (3) (sau hon 3,59 / 3,15 diem), (4) (2 / 4 ca hai seed); qua (2) CAGR (+5,5 / +3,8 diem - vuot nhieu).
  Loi cua D10J don vao 2023-2024; thua NEN o 2022 va 2025. Muc -10 % kich o 24 % so cum; leg do dong gop 20-25 % PnL; von TB moi cum
  tang 18-23 %.
- Ket luan theo PREREG muc 5: loi muc cum (ERRATA4, +1,64 / +1,10 diem % moi cum) KHONG chuyen thanh cai tien co dieu chinh rui ro
  o muc he trong sim nay. T15G2: giu lenh gap doi (51 -> 106 gio), so cum giam 7-8 %, U TB 0,061 -> 0,107; CAGR gan nhu khong doi,
  DD sau hon. D10J: doi CAGR lay DD (them von vao cum dang lo) - khong phai cai tien theo tieu chi da dat.
- Khong chinh tiep (khong thu arm 10 %, khong thu muc DCA khac) - do la chinh sau khi thay so. D10J la bien the Java, khong xac
  nhan cung khong bac bo phep muc cum "khop OPEN nen ke"; viec co lam bien the Java dung nghia (sua Java + owner build jar) hay
  khong la quyet dinh cua owner, voi ghi chu: bien the Java hien co da cho thay huong doi CAGR lay DD.
- Gioi han: in-sample; 2 seed = sang loc; khong tach duoc X14, khong co mau so "cum co gia <= -10 %", khong dem duoc so lan bi
  chan do het slot; U la proxy; jar chua doi chieu voi nguon; sim khop SL bi quan, TP lac quan.
