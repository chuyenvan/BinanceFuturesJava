# TAIL_BASKET B2 - luoi F1 54 cau hinh (03/12/2026) - KET LUAN: F1 FAIL 0/54 -> DONG HUONG TAIL_BASKET (ca F1 va F2)

Luat: PREREG_TAIL_BASKET.md muc 3 + ERRATA2 + ERRATA3 (c67a4917, co dinh truoc khi chay). Claw ~/claude_master/w3/tail (BRIEF_B2 sha 937b3174). 112 dot, 1 ro mot luc, 4 230 ro (cau hinh x dot).

## Ket qua
| dieu kien | dat |
|---|---|
| (a) TB > 0 va CI90 duoi > 0 o MOI ky 2022 / 2023 / 2024H1 | 0/54 (2023: 51/54; 2022: 1/54; 2024H1: 1/54 - hai cau hinh khac nhau) |
| (b) thang X14 tren cung dot | 0/54 - chenh TB AM ca 54 (-2,45 % .. -0,39 %/dot) |
| (c) thang ro luc khong co gate | 54/54 (+2,3 % .. +8,7 %) |
| (d) thang BTC giu cung khoang | 54/54 (+1,5 % .. +3,3 %) |
| (e) maxDD <= 30 % | 2/54 (median 53,9 %) |
- Cau hinh tot nhat N20_TP20_T14: TB +3,85 %/ro nhung X14 cung dot +4,24 % (chenh -0,39 %), maxDD 54 %; 2024H1 -1,65 %.
- Thoat: TP 58 %, het gio 37 %, SL 5 %. Funding TB -0,22 %/ro (long nhan rong; FTT 11/2022 cuc tri -47 % tren 1 coin, du lieu that).

## MASTER tinh lai doc lap (/tmp/mau_idle.PVwp/b2chk.py, tu viet mo phong tu kline1m)
1. 3 ro 2023 - TP (N10_TP5_T7_SL-25, dot 83): mtm_ra 0,047246; het gio (N10_TP20_T3_SL-25, dot 66): 0,034363; SL (N5_TP20_T14_SL-25, dot 59): -0,249443 - khop tuyet doi ca gia tri lan thoi diem ra; r_b = mtm - phi - funding dung.
2. N20_TP20_T14 nam 2022 (13 ro): TB mtm +2,4521 % - khop.
3. x14_roi dot 23 = roi_pnl B1 (0,044227) - khop.
(Lan dau MASTER co loi script: doc SL_pct = 0 la SL 0 % thay vi "khong SL" -> sua, khop.)

## Ket luan
- Du bao ERRATA3 dung: (b) la cua kho nhat. Ro mua cung luc gate mo khong thang cach X14 dang ban tren CUNG dot (X14 +4,0 %/dot sau phi vs ro +2,2 % TB toan luoi), lai sut sau hon nhieu (maxDD ~54 % vi bo 2022 va 2024H1).
- Edge thoi diem cua gate la that (thang C-TIME 54/54) nhung X14 da khai thac tot hon. Ro + thoat ROI tong khong them gia tri.
- F1 FAIL + F2 FAIL (T1) -> DONG HUONG TAIL_BASKET. Khong Java sim, khong VALIDATION.
