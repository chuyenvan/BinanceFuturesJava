# TAIL_BASKET B1 - mo ta dot + doi chung tat dinh (03/12/2026) - audit MASTER

Spec: PREREG_TAIL_BASKET_ERRATA2.md (902f101f) muc 1-2. Claw ~/claude_master/w3/tail (BRIEF_B1 sha 75428911). Khong chon cau hinh.

## So chinh (ro deu, CHUA phi/funding, giu 14 ngay)
- 112 dot: 2021H2 23 | 2022 31 | 2023 39 | 2024H1 19 (451 phut PASS, dot = PASS dau cach PASS truoc >= 6h).
- Ro top-10: ret14 TB +5,42 % / median +3,22 %; p5 -28 %, p95 +43 %; 88 % dot cham +5 %, 71 % cham +10 % (median 0,87 ngay), 40 % cham +20 %.
- Theo nam ro top-10 ret14 TB: 2021H2 +12,2 % | 2022 -0,3 % | 2023 +7,4 % | 2024H1 +2,6 %.
- Doi chung top-10 ret14 TB: C-SEL (vol gan nhat, ngoai S1) +3,43 % | C-TIME (12:00 ngay khong gate) +0,23 % | BTC +1,89 %.
  Chenh tung dot: RO - C-TIME +5,2 % (71 % dot RO hon) -> THOI DIEM la nguon chinh; RO - C-SEL +2,0 % (54 % dot) -> S1 gop it.
- X14 that tren cung 112 dot: 2 039 lenh (84,6 % lenh A1), PnL 53 524 USD = 91,8 % PnL DEV; ROI/margin 3,61 % (DA gom phi/funding); 2022 chi 0,93 %.

## MASTER tinh lai doc lap (/tmp/mau_idle.PVwp/b1chk.py)
1. Tu 451 phut PASS -> 112 dot, thoi diem trung 100 %, theo nam 23/31/39/19 - khop.
2. Ret14 ro top-10 ba dot dau 2022 tu kline1m: -10,04 % | +9,81 % | +40,68 % - khop claw tuyet doi (gia vao = close nen ts = t).
3. X14 tu printDone: dot 23 (24 lenh, PnL 667,71), dot 60 (22 lenh, 821,80), dot 100 (1 lenh, 90,23) - khop.
4. grep random/rng/choice/shuffle/sample trong code/b1_*: 0 -> khong dung so ngau nhien.

## Rui ro / han che
- Ro gop hau het tu EDGE THOI DIEM da co cua he; S1 chi them ~2 %/dot so voi coin vol khop -> ro khong phai alpha doc lap.
- 2022 ro ~0; median nho hon TB nhieu (duoi phai keo TB). 112 dot -> CI rong.
- C-SEL trung coin nhieu (N=20 TB 6,4 trung/dot); C-TIME lech thoi diem median 0,83 ngay (max 4,1).
- B1 chua phi/funding/luat thoat; X14 da gom -> chua phai so sanh cuoi. B2 moi so sanh.
