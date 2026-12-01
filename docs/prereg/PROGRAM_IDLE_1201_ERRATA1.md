# PROGRAM_IDLE_1201 - ERRATA1 (MASTER, 01/12/2026) - chot pha R0 phan ACTIVE

Viet TRUOC khi co bat ky so PnL/R nao cua sleeve (R1/R2 chua chay). Khong doi cua R2.

## 1. Dien bien R0 (claw UniDeep, luot t1; ket thuc do provider DeepSeek timeout, khong phai het quota)
- ACTIVE 1h (luoi 63 cau hinh khai truoc): 6/63 dat phu 95% 2021-2023 nhung ACTIVE 85-97% thoi gian -> suy bien.
- Sau khi thay 1h that bai, claw (a) chay r03b explore 72 cau hinh (post-hoc) va (b) khai them ho B3 15' (V1-V6, 20 tham so x H 6/12/24)
  roi chay tren 1m close res1109 + gvz/k2021. Ca hai trai mac dinh MO-2 cua chinh claw ("khong tu noi nguong/doi luat chon").
- Phan quyet MASTER: (a) r03b HUY, khong dung bat ky so nao. (b) B3 CHAP NHAN co dieu kien, ghi la buoc POST-HOC:
  ho V1-V6 + luoi tham so + luat chon (min act_frac_2123 trong cac cau hinh cov_2123 >= 0.95) giu nguyen; khong them ho/tham so;
  cau hinh chon phai giu cov >= 0.95 RIENG tung nam 2024 va 2025 (ngoai mau chon). Truot -> R0 dung, bao owner.

## 2. Loi phat hien khi audit (bat buoc sua o R0b)
- BUG-M1 bien thang: r03c/r03e tinh cua so H gio rieng tung thang, act[:, :4H] = False o dau moi thang (khong mang trang thai
  thang truoc). Bang chung: V1 x=1 cov_2024 H=24 = 0.956 < H=12 = 0.985, vi pham don dieu (cua so H=24 chua H=12).
  Lam thap ca act_frac lan coverage.
- Sua: mang raw cua 4*Hmax tick cuoi thang truoc; them assert: act_frac va cov khong giam khi H tang (moi rule, tham so, nam).
- Sau sua: chon lai bang DUNG luat chon cu tren DUNG luoi B3. Neu cau hinh chon doi (vd V1 x=1 H=6 vuot 0.95) thi lay
  cau hinh moi - day la sua loi, khong phai tuning. Chot tai day, truoc khi chay lai.

## 3. Kiem cheo doc lap MASTER
Script rieng (/tmp), mang trang thai lien tuc qua thang, 1m close res1109, tick 15', close tai moc dau tick,
cua so 49 tick gom tick hien tai, vu tru = moi sym trong parquet (khong loai index/stable, khong cat lineage).

| so | claw r03e | MASTER | ghi chu |
|---|---|---|---|
| clusters 2024 / 2025 | 1836 / 1555 | 1836 / 1555 | khop |
| cov V1 x=1 H=12, 2025 | 0.99486 | 0.99486 | khop tuyet doi |
| cov V1 x=1 H=12, 2024 | 0.98529 | 0.99401 | lech do BUG-M1 |
| act_frac 2024 / 2025 | 0.615 / 0.615 | 0.582 / 0.565 | lech do vu tru + BUG-M1; cung bac |

Nhan qua: ACTIVE tai tick k chi dung close den moc dau tick k -> khong nhin truoc. Cluster gan vao tick chua phut leg dau.

## 4. Chot [MO]
- MO-1: dung 15' (1m res1109 + gvz/k2021), khong doc Aerospike. 1h ghi nhan la suy bien.
- MO-2: khong ap dung (co cau hinh dat). Ghi nhan vi pham MO-2 o muc 1.
- MO-3: EW tru BTC - giu (V4/V5 khong duoc chon).
- MO-4: mau so = symbol-thoi gian co du lieu trong cua so lineage, vu tru r03d_fix (loai index/stable) - giu.
- MO-5: chi co tick size snapshot 2026. R2/R3: nguong trade-through chinh max(tick_2026, 0.02%), do nhay BAT BUOC
  max(tick_2026, 0.05%). Chi tinh la dat neu dat o ca hai.
- MO-6: cat gio cuoi 2025 - giu.

## 5. Y nghia va rui ro (ghi de khong quen)
- V1 la ACTIVE muc COIN (coin co nen 15' <= -1% trong 12h qua), khong phai toan thi truong. "Huy toan bo khi vao khung he
  hien tai" hieu la huy lenh cua coin do. IDLE ~ 38-44% coin-thoi gian (2021 ~ 16%).
- Rui ro chinh R2/R3: tre 15'. Trong cu sap, lenh mua limit cua sleeve co the khop TRUOC tick ACTIVE ke tiep (bat dao roi).
  Backtest phai: (i) tinh khop trong tick chuyen IDLE->ACTIVE; huy co hieu luc tu dau tick ACTIVE dau tien + 1 phut tre;
  (ii) bao cao rieng PnL cac lenh khop trong 60' truoc khi coin chuyen ACTIVE.
- Lop an toan toan thi truong (huy tat ca khi EW15 <= nguong) KHONG chon o R0; neu dung se khai truoc trong prereg R3
  nhu luat quan tri rui ro, chon nguong truoc khi xem PnL.

## 6. Viec tiep (R0b, giao claw)
Sua BUG-M1 + assert, chay lai luoi B3 (khong them gi), R0_REPORT.md, SHA256SUMS_R0.txt. Cam xem PnL/return sau tin hieu.
