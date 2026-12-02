# WAVE_GATE P0 - KET QUA (prereg 19669f6d) - MASTER 02/12/2026 - DONG HUONG

## 1. Claw P0 (~/claude_master/w3/wave/WG0_REPORT.md)
- P0.0 tai lap gate offline goi K24+skipFull+X14, 8 seed: tong pass khop (vd S21 2224/2228, S777 2131/2131), seen <= 0,37 %/quy;
  lech pass > 1 % CHI o 2021Q4..2022Q3 (cua so bo dem 90 ngay dau tien sau 2021-07-01; 21Q4/22Q1 la lech da biet tu GATE_QUOTA_DIAG).
  2022Q4..2024Q2: 8/8 seed khop (<= 0,9 %). Theo luat chu "moi quy DEV" => 0/8 => claw DUNG dung luat.
- Ghi nhan MASTER: luat P0.0 do MASTER dat qua chat (khong tru cua so khoi dong bo dem) - loi thiet ke cua MASTER, khong phai loi may offline.
  Khong sua luat sau khi thay so; ket luan duoi KHONG phu thuoc P0.0.
- P0.1 / P0.2 (claw chay truoc khi dung, danh dau chan doan): S-A = 3,2-3,7 % so gio co duoi q_t tu <= 3 dot (nguong 50 %);
  trung vi 13 dot / duoi (k ~ 139-149 gia tri). S-B = 14,4 % dot sau nhat bi 0 PASS (nguong 15 %); 0/8 seed co >= 2 dot day q_t x1,5.

## 2. Kiem doc lap MASTER (/tmp/mau_idle.PVwp/wgchk*.py, ham goc gate_offline.py, 40 gio ngau nhien DEV, cum theo khoang lang 15')
- KHONG bo coin dang giu: duoi q_t den tu trung vi 2 cum, 82 % so gio <= 3 cum (dung voi tien de cua owner).
- CO bo coin dang giu (dung nhu gate that - GateRatioBuffer khong nap r cua coin he dang giu): trung vi 14 cum, p90 23, 0 % so gio <= 3.
  => khop claw (13). Ly do: trong mot dot sap he vao lenh nhieu coin, cac coin do bi khoa nen KHONG con nap r vao bo dem;
  co che "bo coin dang giu" (+ skipFull khi so day) da tu chia nho anh huong cua tung dot. Tien de "1 dot 30' chiem het duoi" KHONG dung
  voi gate that tren DEV.

## 3. Ket luan
- S-A FALSE (claw + MASTER doc lap) => theo muc 4 prereg: DONG huong WAVE_GATE o P0. Khong chay P0.3/P0.4/P1.
- Bai hoc: phan tich co che gate phai mo phong ca loai coin dang giu va skipFull; dem tren r tho se ra ket luan nguoc.
