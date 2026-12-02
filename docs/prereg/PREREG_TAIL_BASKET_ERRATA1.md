# PREREG_TAIL_BASKET ERRATA1 (02/12/2026) - T0 xong, mo T1 chi nhanh F2 runner - MASTER

Viet TRUOC khi chay T1. Khong them cau hinh. Ket qua T0 + audit: docs/result/TAIL_BASKET_T0.md.

## 1. Quyet dinh theo prereg
- T-A SAI -> nhanh F1 (ro 54 cau hinh) KHONG mo. Dong.
- T-B DAT -> mo F2 runner, dung 3 cau hinh: trailing tu dinh {20; 30; 40 %}, giu 25 % moi chan, tran 14 ngay.

## 2. Lam ro cach do F2 (dien giai, khong doi luat)
- Nguon: printDone 8 seed tsx-x14-*; seed chinh A1 (cua tinh tren A1; 7 seed kia chi bao cao).
- Moi lenh (ca lenh lo) sau khi X14 thoat: thoi diem thoat = cot end (GMT+7 -> UTC), gia thoat = entry x (1 + profit/100).
  Runner = 25 % margin lenh do, bat dau tu gia thoat; dinh = max close 1m tu thoat; thoat runner khi close <= dinh x (1 - trail)
  tai CLOSE CUA PHUT KE TIEP (tre 1 phut, bao thu) hoac khi het 14 ngay ke tu thoat X14; coin delist -> close cuoi cung.
- Chi lenh co (thoat X14 + 14 ngay) < 2024-07-01. Lenh bi cat cua so: loai, dem rieng.
- Loi nhuan gia tang / chan = 0,25 x margin x (gia thoat runner / gia thoat X14 - 1) - phi 0,05 % x 0,25 x margin x 2 (them 1 lan khop ra + phan phi vao da tinh trong X14 coi nhu khong doi -> tinh 2 chieu cho bao thu) - funding long tren 0,25 x margin trong thoi gian giu (~/vz/out/funding, rate > 0 la tra).
- Cua (moi cau hinh, Holm tren 3): TB loi nhuan gia tang / chan > 0 va can duoi CI90 (bootstrap cum theo ngay thoat, 2 000 lan, seed 20261202) > 0 o MOI ky 2022, 2023, 2024H1.
- Placebo 200 lan: cung luat runner tren coin vol khop ngau nhien (ngu phan vi vol24 cat ngang tai phut thoat, khac coin goc), cung thoi diem; p = ti le placebo co tong gia tang >= that; can p <= 0,05.
- BTC: runner cung luat tren BTCUSDT cung thoi diem; tong gia tang that phai > BTC.
- maxDD: duong cong tich luy loi nhuan gia tang (theo thoi gian thoat runner, A1) co maxDD <= 30 % x PnL DEV A1 (57 922 USD) = 17 377 USD.
- Bao cao them (khong phai cua): margin runner dong thoi lon nhat, so ngay giu TB, phan bo theo nam (ca 2021H2).
- Dat -> KHONG duoc coi la chien luoc: BAT BUOC cham lai bang Java sim (khoa von / slot that) truoc VALIDATION. Truot -> dong nhanh.

## 3. Du bao MASTER ghi truoc (de doi chieu, khong anh huong cua)
Giu-14-ngay khong hindsight o 2022 la -9 335 USD -> nhieu kha nang F2 truot ky 2022.
