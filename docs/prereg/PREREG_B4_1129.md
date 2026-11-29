# PREREG_B4 (29/11/2026) - xac nhan bang SIM JAVA TOAN HE hai thay doi tu PROGRAM_OPT (MASTER commit TRUOC moi kernel)

## 0. Boi canh
PROGRAM_OPT ERRATA4 J7: ho WFO muc cum co 2 / 2 phep BAC-1 (docs/result/opt/an/A1_AN_RESULT.md, MASTER_NOTE_OPT_1129.md):
trailing arm 15 % gap 2 % (+1,64 diem % moi cum ngoai mau) va DCA nong -10 % (+1,10). Muc cum KHONG mo phong von, so vi
the dong thoi, vao lai cung coin; arm 15 % giu cum lau gap doi. B4 kiem o muc he bang sim Java (jar sha cc0f9d11, nguon
a8690d46 - chua doi chieu jar voi nguon), chay tren Kaggle, cung nen va cung cach nhu FAMILY2B. Scoping:
docs/result/opt/b4/SCOPING_B4_1129.md (sha256 1c90bf63db7702d5b74c385a905e378f165563c664788897e5a4876ad70e64c7).
Toan bo la IN-SAMPLE 2021-07..2025-12; 2026 van la holdout chua mo. DAT o B4 KHONG phai quyet dinh doi he live.

## 1. Cac o (moi o x 2 seed A1, S7)
- NEN: cau hinh r1-a3 nhu FAMILY2B (cong parity: md5 printDone trung ban r1-a3 da co, tung seed).
- T15G2: NEN + arm trailing 0,15 (khoa SIM_RATE_PROFIT_STOP_MARKET) + gap 0,02 (SIM_TS_MAX_GAP, SIM_TS_MAX_GAP_WEAK). Khong doi
  buoc lam tron 0,005, time-stop, X14, DCA, sizing.
- D10J: NEN + them MOT muc DCA tai -10 % TRUOC cac muc -50 / -75 / -90 % (toi da 5 leg), trong so deu, he so SCALE dat sao cho
  kich co moi leg GIU 2,25 % nhu NEN (7.5 neu co FIX_B2 bat, 9.375 neu tat - doc tu log kernel smoke TRUOC khi chay luoi, ghi
  vao nhat ky; kiem: notional leg dau cua cung mot lenh vao trung NEN). DAY LA BIEN THE JAVA: sim chi xet DCA o tick co tin hieu
  thi truong va khop CLOSE nen tin hieu, KHAC phep muc cum (xet moi nen, khop OPEN nen ke, cung USDT leg dau). Ket qua D10J khong
  duoc goi la xac nhan hay bac bo cua phep muc cum; phai bao ti le cum co muc -10 % duoc kich.
- T15G2D10J: ket hop hai thay doi. CHI doc khi ca T15G2 va D10J deu DAT (tranh chon sau); neu khong thi chi liet ke mo ta.
Khong o nao khac. Khong doi o / seed / khoang thoi gian sau khi thay so.

## 2. Tieu chi (chot truoc) - so voi NEN CUNG seed, o CA 2 seed
Mot o DAT <=> (1) Calmar > NEN; (2) CAGR > NEN; (3) maxDD (chuoi equity MTM cuoi ngay) khong sau hon NEN qua 2 diem %;
(4) loi suat nam cua o > NEN o >= 3 / 4 nam 2022-2025.
Mot o DAT-MANH <=> DAT va Calmar cua o o seed KEM hon > Calmar NEN o seed TOT hon, va tuong tu cho CAGR (cai tien lon hon
chenh lech giua hai seed cua chinh NEN: NEN FAMILY2B CAGR 37,2 / 35,7 %, Calmar 2,21 / 2,02).
Chi 2 seed => day la sang loc, khong phai kiem dinh thong ke; phai noi ro khi bao cao.

## 3. Bao kem bat buoc (mo ta, khong cham)
U trung binh / toi da; so cum, so lenh; ti le ly do thoat (trailing / time-stop / X14 / khac); thoi gian giu trung binh;
so lan bi chan vao lenh do het von / het slot (neu log co); funding; PnL theo nam; voi D10J: so cum co muc -10 % duoc kich /
so cum co gia giam <= -10 %; von trung binh moi cum.

## 4. Thuc hien
- Driver moi research/r1_s1/b4_driver.py (chep tu f2b_driver, sua toi thieu: danh sach khoa duoc phep, bang o, tien to b4-,
  thu muc trang thai rieng, con tro prereg) + test; A1 (agent khac) audit truoc khi day kernel; khong sua f2b_driver.
- Thu tu: smoke 1 kernel (kiem log: jar cc0f9d11, arm 0.15, gap 0.02, 4 muc DCA, kich co leg) -> parity NEN 2 seed (phai trung
  md5) -> 6 kernel luoi -> cham -> A1 ket qua -> bao owner. java_rc = 1 kem ok = True doc nhu FAMILY2B (binh thuong).
- Kaggle: kernel + dataset private; khong gan dataset 2026; agent chi day kernel MOI (khong --repush, khong xoa); >= 6 giay giua
  cac lenh goi API; moi vong luoi goi driver MOT lan (khong vong lap bash).
- Loi ky thuat => ERRATA, khong sua tieu chi.

## 5. Sau B4
- T15G2 DAT: de nghi owner buoc ke (vi du kiem tren holdout 2026H1 - can owner duyet mo niem phong; KHONG tu dong).
- D10J DAT hoac ti le kich thap: MASTER trinh owner co lam bien the Java "khop OPEN nen ke" (can sua Java + owner build jar) khong.
- Khong o nao DAT: bao so thuc; ket luan "loi muc cum khong chuyen thanh loi muc he trong sim nay".
