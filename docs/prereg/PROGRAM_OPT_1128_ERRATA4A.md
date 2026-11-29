# PROGRAM_OPT_1128 - ERRATA4A (29/11/2026): dinh chinh chu cua J5, TRUOC khi chay that phan tich B2 / B3

Audit code (A1_AN.md, phat hien P1) thay ERRATA4 J5 ghi "ho WFO dao dau roi lam lai ca quy trinh" KHONG khop voi phep
da duoc do dung co va da cai dat. Loi nam o cau chu cua MASTER khi viet J5, khong phai o code: dac ta goc
(CHOICES_AN.md muc 2, viet truoc ERRATA4) ghi ro voi phep flipwk_t ho WFO dung suy dien CO DIEU KIEN.

Dinh chinh: voi ho WFO, phep flipwk_t = giu nguyen bo c*_Y da chon (viec chon chi dung cac ngay TRUOC nam kiem), dao dau
theo TUAN lich chuoi D_d(c*_Y) cua 139 ngay kiem, thong ke t HAC 5 ngay; KHONG chon lai c* trong moi luot. Day dung la
phep da do dung co (ti le lan chay null co >= 1 BAC-1 te nhat: DEV 8,7 %; A1 tu do tren duong chinh xac 7,8 % o kich ban
AR(0,5) va 1,0 % o kich ban phu thuoc so cum ngay). Khong doi code thong ke, khong doi q, khong doi ho.
Chua co lan chay that nao cua phan tich B2 / B3 tai thoi diem commit nay.

Ghi nhan them tu audit: ho U o kich ban AR(0,5), A1 do duoc 11,7 % (600 lan chay; DEV bao 9,7 %) - sat nguong 12 %; ho U
la ho KHAM PHA nen cach doc khong doi, nhung phai neu con so nay khi bao cao.
