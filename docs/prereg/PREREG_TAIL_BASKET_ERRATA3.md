# PREREG_TAIL_BASKET ERRATA3 (03/12/2026) - lam ro cach do B2 TRUOC khi chay - MASTER

Khong doi luoi (54) va khong doi cua cua ERRATA2 muc 3; chi co dinh cach do. Viet sau B1 (da thay so mo ta), truoc B2.
- Vao: close nen ts = t_dot (nhu B1), ro deu top-N S1 (thu tu sym_top24 cua b1_waves). 1 ro mot luc: dot roi vao luc ro dang mo -> BO (dem rieng).
- MTM ro = TB deu (close/entry - 1) cac coin; coin delist giu close cuoi. TP/SL kich hoat khi MTM tai close nen i >= TP (<= SL) -> thoat TOAN ro o close nen i+1 (tre 1 phut). Het T ngay -> thoat close cuoi <= t+T.
- Phi 0,05 %/chieu (2 chieu). Funding that ~/vz/out/funding (long tra khi rate > 0), tren tung coin theo thoi gian giu. Khong doc >= 2024-07-01.
- Loi nhuan ro r_b = MTM thoat - phi - funding (theo % von ro).
- Cua (moi cau hinh, Holm tren 54, alpha 0,10 mot phia): (a) TB r_b > 0 va can duoi CI90 (bootstrap theo dot, 2 000, seed 20261202) > 0 o MOI ky 2022, 2023, 2024H1;
  (b) chenh cap (r_b - ROI/margin X14 cung dot, roi_pnl trong b1_x14) TB > 0 tren toan DEV VA can duoi CI90 > 0;
  (c) cung luat tren C-TIME (thoi diem ctime_t cua tung dot): TB r_b ro that > TB C-TIME tren toan DEV;
  (d) BTC giu cung khoang [vao, thoat] cua tung ro: TB r_b > TB BTC;
  (e) maxDD chuoi ro (von gop, 100 % von moi ro) <= 30 %.
  C-SEL: bao cao, khong phai cua. Bao cao them: so dot bo do ro dang mo, ngay giu TB, ti le thoat TP/SL/het gio, theo nam ca 2021H2.
- Dat -> chua phai chien luoc: prereg rieng cho Java sim (chung von / sleeve) -> VALIDATION may -> HOLDOUT 2026.
- Du bao MASTER ghi truoc: (b) la cua kho nhat - X14 tren cung dot da 3,61 %/dot sau phi; ky 2022 cung kho (ro ret14 ~0).
