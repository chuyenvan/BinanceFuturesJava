# TAIL_BASKET T0 - ket qua + audit MASTER (02/12/2026)

Prereg: docs/prereg/PREREG_TAIL_BASKET.md (eec149c2). Claw chay ~/claude_master/w3/tail (BRIEF_T0 sha 06fbc4a5). Chi DEV (CUT 2024-07-01, su kien <= 2024-06-16).

## So claw
- Su kien: E_s1g 10 757 (451 phut PASS), E_s1n 23 385, E_sys 19 241 (8 seed; A1 2 411 start<CUT == printDone), C_vol 34 142.
- T-A: P(MFE14 >= +100 %) E_s1g 0,0516 vs C_vol 0,0372; ratio 1,39 CI90 [1,06; 1,71] < 1,5 -> **SAI**.
- T-B (A1): 420/2 370 lenh "cat som" (MFE14 >= +50 % va ROI < +15 %) = 17,7 %; Sum (MFE14-ROI) x margin = 283 081 USD = 4,89 x PnL DEV 57 922 -> **DAT** (8/8 seed dat).
- Ket luan theo prereg: mo T1 nhanh F2 (runner); KHONG mo F1 (ro) vi T-A sai.

## MASTER tinh lai doc lap (script rieng /tmp, doc printDone + kline1m truc tiep)
1. A1 printDone: 2 411 lenh start<CUT, 2 370 lenh t <= 2024-06-16 -> khop. side = BUY 100 % (MFE chieu long dung).
2. MFE14 2 370 lenh A1: lech toi da 2,8e-7 so voi claw; cat som 420, lost 283 081,25 -> khop tuyet doi.
3. 2023, E_s1g vs doi chung cung phut: P(MFE14 >= 100 %) 0,0285 vs 0,0308 (C khop E_s1g) -> nam 2023 KHONG co du thua duoi (T-A sai la dung). MFE 12 986 dong lech toi da 3,4e-7.
4. Kiem truoc: moc DEV dung; GMT+7 -> UTC dung (tru 7h); huong sp khong dung o T0 (lay ca top-24); gia vao = close phut t (E_sys = fill thuc); vol24 dung 25 diem gio truoc t (strict).

## Rui ro / han che (doc truoc khi tin T-B)
- "lost" dung DINH sau (hindsight MFE) -> la tran tren, khong the bat duoc. Tap "cat som" cung chon bang hindsight.
- Phan doi chung khong hindsight: giu MOI lenh A1 toi 14 ngay thay vi thoat X14: tong +45 408 USD (so voi PnL 57 922), nhung theo nam:
  2021 +9 997 | 2022 **-9 335** | 2023 +24 747 | 2024H1 +19 998. 53,7 % lenh co ret14 < ROI thuc. Runner 25 % ~ 1/4 cac so tren.
  -> Du bao truoc T1: ky 2022 (bear) co kha nang truot cua -> F2 nhieu kha nang SAI. Van chay vi re va da prereg.
- Tap trung: top-10 lenh = 15 % lost, top-30 = 29 % (khong chi do UNFI). 2024H1 (song meme 02-03/2024) chiem 43 % lost.
- Replay bo qua khoa von: runner giu 25 % margin toi 14 ngay -> it slot hon cho lenh moi. Chi Java sim tinh duoc.
