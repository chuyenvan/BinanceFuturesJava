# PROGRAM_OPT_1128 - ERRATA5 (29/11/2026): cu the hoa A2 (he long / short BTC), TRUOC khi chay tren loi suat that

Viet boi MASTER. Trang thai luc commit: ket qua quet A1 da biet (docs/result/opt/scan/A1_SCAN_RESULT.md): ho chinh BTC co 7 BAC-1
= BTC_f17_dvol_chg24 (h 4 / 24 / 72 / 168), BTC_f01_dvol (h 4 / 24), BTC_f06_skew_m (h 4); BAC-2 trong ho chinh dung cho to hop:
BTC_f08_vrp30. Code A2 (~/claude_master/w3/opt/a2/, da dong bang) moi chi chay tren LOI SUAT GIA (bien dong gia gan voi DVOL
that, chieu ngau nhien); CHUA co phep tinh nao cua he tren loi suat BTC / ETH that. Khuon A2 trong PROGRAM_OPT_1128 muc A
GIU NGUYEN (vi the -1 / 0 / +1; vao khi |diem| vuot phan vi truot q trong {0,80; 0,90; 0,95} cua so 365 ngay; giu H trong
{24, 72, 168} gio; SL trong {khong, 5 %, 10 %}; khong chong lenh; WFO nam kiem 2022-2025; phi 0,07 % moi chieu; funding that;
tieu chi DAT). Errata nay chi dien cac cho khuon goc de mo va THEM dieu kien chat hon. Dac ta chi tiet de doi chieu code:
CHOICES_A2.md (sha256 b37ac8014350d7bf98163a9da412fe3a28197165a4c03fe107e9cbe0ea5d78cc).

## K1. Cac he va da kiem dinh
4 he: ba he DON (BTC_f17_dvol_chg24, BTC_f01_dvol, BTC_f06_skew_m; moi dac trung mot he du dat o nhieu horizon) va mot TO HOP
= trung binh cong z90 co dau cua {f17, f01, f06, f08_vrp30}. Tieu chi "p dich vong <= 0,05" cua khuon goc duoc THAY bang
chat hon: p phai qua BH q <= 0,05 tren 4 he.

## K2. Cac cho khuon goc de mo (chot)
- Thoi diem quyet dinh: moc 00 / 08 / 16 UTC; vao tai close cua nen dong dung luc quyet dinh; truot gia 0,02 % moi chieu
  CONG THEM vao phi.
- Chieu vi the: he don = dau(diem) x dau(IC train cua dac trung voi loi suat H gio, chi du lieu truoc nam kiem); to hop = dau
  cua diem (thanh phan da mang dau train).
- Chon cau hinh trong fold: theo Sharpe ngay train; cau hinh du dieu kien khi tong train > 0, >= 60 % hang xom duong (hang xom =
  lech 1 bac tren 1 truc, khong tinh chinh no) va >= 10 lenh train. Khong cau hinh nao du dieu kien => dung ngoai ca nam (loi
  suat 0, KHONG tinh la nam duong).
- Phep dich vong CA quy trinh: dich vong dac trung, giu nguyen gia; lam lai toan bo WFO moi luot; p mot phia tren Sharpe ngay
  ngoai mau; B = 2 000; seed 20261202.
- Tieu chi "bo 5 % lenh loi nhat van > 0": bo ceil(5 %) lenh co loi suat CAO nhat, tong con lai > 0.
- Tieu chi tuong quan: rho va alpha voi mua-va-giu luon bao; chi dung de xep DAT khi |rho| > 0,5 (khi do can alpha > 0, p <= 0,05,
  OLS + bootstrap khoi 7 ngay).
- Nam tinh theo ngay danh gia theo thi truong. Nam kiem 2022 chi co ~5 thang train va cua so phan vi chua du 365 ngay: GIU theo
  khuon goc, ghi ro han che khi bao cao. Khong doc du lieu >= 2026-01-01 (lenh cuoi 2025 dong truoc 2026).

## K3. Doi chung CHI-DUNG-GIA (bat buoc, moi)
"He sinh doi" cung khuon, cung WFO, cung phep kiem, nhung dac trung chi tu gia BTC, qua cung phep z90 truot: P1 = thay doi 24 gio
cua bien dong thuc 7 ngay; P2 = bien dong thuc 30 ngay; P3 = loi suat 24 gio qua (dao dau). Sinh doi cua to hop = {P1, P2, P3}.
Chi duoc noi "options THEM thong tin" khi: he options DAT toan bo tieu chi VA hoi quy loi suat ngay ngoai mau cua he options len
loi suat ngay cua he sinh doi co alpha > 0 voi p <= 0,05 (bootstrap khoi 7 ngay). He options DAT ma dieu kien nay khong dat =>
bao la "tin hieu co the lay tu gia".

## K4. ETH = kiem ngoai tai san, KHONG chinh
Ap dung dau va cau hinh WFO chon tren BTC (tung nam) cho ETHUSDT voi dac trung ETH tuong ung. Mo ta, khong xep DAT.

## K5. Do dung co (ket qua GIA; 100 lan chay moi kich ban, B = 200)
Luat dat truoc: o moi kich ban null, (i) ti le lan chay co >= 1 he DAT toan bo <= 5 %; (ii) ti le lan chay co >= 1 he p_BH <= 0,05
<= 7 %; vi pham thi thu dung mot bien the. Kich ban: N1 khong xu huong; N2 xu huong +0,5 log / nam; N3 tu tuong quan nhe; N4 xu
huong theo nam giong BTC; N5 xu huong gan voi che do bien dong chi thay qua gia (null cho options).
Ket qua (i) / (ii): N1 0 / 5 %; N2 0 / 7 % (dung bien); N3 1 / 4 %; N4 0 / 3 %; N5 1 / 1 % => DAT, khong can bien the. p tho tung
he rieng le hoi long (toi 10 %) - vi vay chi doc p_BH. Dieu kien "options them thong tin" duoi null: 0-1 %.

## K6. CONG SUAT (phai noi kem moi ket luan)
Cay hieu ung vao f17 (IC 24 gio thuc do duoc) -> ti le he f17 DAT toan bo: IC 0,026: 0 %; IC ~0,053: 0 % (29 lan); IC ~0,059: 7 %
(40 lan); IC ~0,076: 18 % (22 lan). Nut that: maxDD <= 25 % va tieu chi bo 5 % lenh loi nhat, sau do la p va Sharpe >= 0,7.
A1 do duoc IC cua f17 la 0,034-0,078 tuy horizon. Nghia la voi tin hieu co nay, khuon goc GAN NHU KHONG THE DAT ngay ca khi
tin hieu co that. Tieu chi KHONG duoc noi sau khi thay so.

## K7. Cach doc ket qua
- Co he DAT: ung vien; buoc ke (thu forward bang collector C0, hoac mo holdout 2026) do owner quyet; KHONG tu dong.
- Khong he nao DAT: bao so thuc tung tieu chi + he sinh doi + ETH. Do cong suat thap, "khong DAT" KHONG bac bo tin hieu A1; no
  chi noi tin hieu khong du lon de thanh mot he dung rieng theo khuon nay.
- Khong them he, dac trung, cau hinh, tieu chi hay phep kiem sau khi thay so that.
