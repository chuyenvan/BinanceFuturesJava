# A1_AN - kiem toan code phan tich B2/B3 (A1-B, 29/11/2026). Chi ket qua GIA; khong doc hieu qua that.
PHAN QUYET: PASS-WITH-MINOR. CHO RUN: KHONG - chi sau khi sua P1 + P2 (nho, ~30 phut).

## Phat hien (muc do, file:dong)
P1 VUA - WFO flipwk_t KHONG lam lai quy trinh chon c* (run_an.py:87-92): chi cW=='flipwk' dung inf.flip_proc; flipwk_t
   (phep da chot) di nhanh else = dao dau tuan CHI chuoi ngay kiem s, giu nguyen c*_Y. Trai chu J5 "ho WFO dao dau roi lam
   lai ca quy trinh". Dung co do DEV (8.7 %) va cua toi (duoi) la cua chinh nhanh co dieu kien nay nen van <= 12 %; vi du
   gia: p co dieu kien 0.679 / 0.938 vs lam lai ca quy trinh 0.659 / 0.932. Sua: hoac code
   inf.flip_proc(xf, lambda z: A.t_hac(A.wfo_series(F, z)[0][:, None])) + do lai co, hoac MASTER ghi errata doi chu J5.
P2 VUA - test_an2.py:120 test_fake_path_and_lock FAIL tren ban hien tai (ky vong exit 2 vi an_family chua chot; nay da
   chot) => bo test do. Phai sua test.
P3 NHE - dot bien khong bi test bat: Delta = ret tho (khong tru G0) (run_an.py:56), dao dau theo NGAY (anlib.py:220),
   nhat quan need=1 (anlib.py:271). Code hien tai dung o ca 3 (doc + tham chieu), chi thieu test.
P4 NHE - manifest chi assert 8 ky tu dau cf_rows + feat_hourly (run_an.py:206); cf_flags, clusters_unique, an_family,
   dayperm chi ghi, khong assert. out_an/REPORT_AN.json ghi de im lang.
P5 NHE - REPORT khong in do lech chuan ngay that cua D (J8) va khong co nhan "in-sample / muc cum khong phai loi nhuan
   he" (J7); CLOSE, CW, descriptive_pnl da co nhan dung.

## Khop ERRATA4 (dung tru P1): A sha 22/22, an_family = J5; J1 tap 6817 cum / 196 ngay / 139 ngay kiem, ret TB qua seed,
Delta tru G0 trong cf_rows, loc ok, khong dung ledger; 14 trail + 3 DCA OPEN, CLOSE ngoai ho; WFO train nam < Y (khong
nhin truoc), nhat quan >= 2/3; U TB deu ngay, >= 3/4 nam; R C_arm 6 vs 6, C_gap 5 vs 5, C_dca 3; F_d tu 6896 cum (gio cum
som nhat), NaN loai trong spearman; P3 B 2000 seed 20261130; flipwk_t dau theo tuan chung moi bo, t HAC 5, p=(1+#)/(B+1),
B 2000 seed 20261201; BH dung ho/q; J6 gan phan vi 5/95 % cung bo, U/WFO huong bat loi, R ca hai, p <= 0.05.
Khoa: --real sai / thieu -> exit 2 truoc khi doc.

## D tham chieu doc lap (gia n2_sameday seed 7, B 500): T(c) 17 bo lech 6e-17; p flipwk_t U lech 0; WFO T + c*_Y trung;
p WFO khac theo P1. CHUA kiem doc lap: IC/P3, BH, do nhay (chi doc code).
## E dung co tren stats_core that (bang chinh, chua ap do nhay => can tren): AR(0.5) 600 lan (200 B300 + 400 B500):
U 11.7 %, WFO 7.8 %, R 6.2 %; phu thuoc so cum ngay 200 lan: U 2.5 %, WFO 1.0 %, R 5.5 %. U sat nguong 12 % (DEV 9.7 %).
## F dot bien (test DEV): WFO dung ca nam kiem BAT; khong bo du 79 BAT; F_d +24h BAT (assert); Delta khong tru G0 KHONG;
dao dau ngay KHONG; nhat quan need=1 KHONG; quen lam lai WFO = hanh vi hien tai (P1).

## RUN (sau khi sua P1, P2, test xanh, A1 kiem lai diff):
cd ~/claude_master/w3/opt/b/an && test ! -e out_an && sha256sum ../out/cf_rows.parquet ../out/cf_flags.parquet ../out/clusters_unique.parquet /home/ubuntu/claude_master/w3/opt/feat/out/feat_hourly.parquet test/an_family.json code/*.py /home/ubuntu/claude_master/w3/opt/scan/code/dayperm.py > logs/real_inputs_sha.txt && nohup nice -n 15 python3 code/run_an.py --real I_HAVE_A1_PASS > logs/run_real.log 2>&1 &
Dung neu: bat ky AssertionError / Traceback; sha cf_rows != ed84a9fc...; cf_flags != 7885f145...; clusters_unique != 9d7fde6b...; an_family != 65f18298...

## BO SUNG R3 (A1-B, 29/11/2026)
PHAN QUYET: CHO RUN.
1 sha 26/26 = SHA256SUMS_AN.txt; run_an b642f290, anlib e78d3493 (= anlib_r2, diff rong), test_an2 9c7de2ff, an_family 65f18298.
  ERRATA4A (e460d101) = hanh vi code WFO (giu c*_Y, dao dau tuan chuoi 139 ngay kiem, t HAC) => P1 dong.
2 diff run_an_r2 -> r3: chi EXPECT 4 sha 64 ky tu (= sha file hien tai: cf_rows ed84a9fc..., cf_flags 7885f145...,
  clusters_unique 9d7fde6b..., feat_hourly dc3d22d5...), out_guard, delta_from_cf (tach ham, cung phep tinh), annotate (chi
  them khoa label/sd_day/labels/bang_do_nhay_J6). Khong dong nao trong stats_core/analyze/Infer/BH/nhat quan/do nhay.
3 Ban sao tam: test_an OK, test_an2 OK; gia n8_mix seed 3 B 300 r2 vs r3: main / sens_q05 / sens_q95 / final trung tung byte;
  --real WRONG -> exit 2, khong tao out_an. LUU Y: an_family khong nam trong EXPECT (chi ghi manifest) => kiem tay o log.
RUN: cd ~/claude_master/w3/opt/b/an && test ! -e out_an && sha256sum ../out/cf_rows.parquet ../out/cf_flags.parquet ../out/clusters_unique.parquet /home/ubuntu/claude_master/w3/opt/feat/out/feat_hourly.parquet test/an_family.json code/run_an.py code/anlib.py /home/ubuntu/claude_master/w3/opt/scan/code/dayperm.py /home/ubuntu/claude_master/w3/opt/scan/code/scanlib.py > logs/real_inputs_sha.txt && nohup nice -n 15 python3 code/run_an.py --real I_HAVE_A1_PASS > logs/run_real.log 2>&1 &
Dung / huy neu: AssertionError hoac Traceback; FileExistsError (out_an); an_family != 65f18298...; run_an != b642f290...; anlib != e78d3493...; dayperm != 080c5dd5... trong real_inputs_sha.txt.
