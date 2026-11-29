# PROGRAM_OPT_1128 - ERRATA5A (29/11/2026): dinh chinh chu cua ERRATA5 K2, TRUOC khi chay that A2

Audit code (A1_A2.md, phat hien VUA-0) thay ERRATA5 K2 ghi "vao tai close cua nen dong dung luc quyet dinh" khong khop code
va dac ta goc. Loi o cau chu cua MASTER, khong phai o code. Dinh chinh theo ERRATA2 F8 va CHOICES_A2.md muc 1.4 (viet truoc
ERRATA5): gia vao / ra that = close cua nen 1 PHUT dau tien co thoi diem >= moc quyet dinh va volume > 0 (tre toi da ~1 phut
so voi moc; khong nhin truoc), cong truot gia 0,02 % va phi 0,07 % moi chieu. Khong doi code, khong doi tieu chi.

Ghi nhan them tu audit (khong doi code): (1) nhan dung de tinh dau IC train cham gia phut 00:01 cua nam kiem (ro 1 phut,
anh huong khong dang ke); (2) tieu chi tuong quan chi kiem alpha qua p bootstrap mot phia, khong kiem dau alpha tuong minh;
(3) bao cao tu dong khong in cong suat (K6) va cach doc (K7) - MASTER phai ghi kem khi bao cao; (4) viec chon dac trung dua
tren A1 cua CUNG giai doan 2021-2025 la thien lech chon, phai neu khi bao cao.
Chua co lan chay nao cua A2 tren loi suat that tai thoi diem commit nay.
