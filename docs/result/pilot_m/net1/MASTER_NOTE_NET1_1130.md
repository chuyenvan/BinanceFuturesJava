# MASTER note 30/11/2026 - HOTFIX-NET1 (bot live c3): san sang cho owner deploy

- Ly do: tu 26/11, cu ~3 gio co dung mot request HTTP toi san bi IOException (26 lan tinh den 29/11 18:23; 21 keepAlive, 4 GET
  positionRisk [2 lan thanh "khong co equity c3"], 1 GET time); request ke tiep luon thanh cong; chua lo tin hieu nao.
- Sua: `c3live/client/C3LiveClient.java` - GET gap IOException khong phai timeout thi gui lai dung MOT lan (ky lai); POST / DELETE / PUT
  KHONG doi (van TIMEOUT_UNKNOWN_STATE + duong reconcile); them ten lop + message exception vao thong diep loi (da lam sach); co env
  LIVE_C3_HTTP_GET_RETRY mac dinh BAT (0 / false / off = TAT = hanh vi cu).
- Nhanh `v1.2/hotfix-net1` tu `v1.2/ops-micro7` fd0a2718; HEAD ac508dcf88d7a750a504da67154b818273209604 (da push 30/11). Jar moi md5
  55fe7e20516da9655e13a71104e68964 (jar dang chay 01cfbb43...; 8 972 entry, chi C3LiveClient.class khac).
- Audit A1_NET1.md (3 vong): CODE PASS, SCRIPT PASS-WITH-MINOR, JAR PASS; Java 415 / 415; 9 / 9 dot bien bi bat. Test ops offline tai
  HEAD: swap_jar 36 / 36, deploy_chain 38 / 38, ops5 128 / 128, fake242 637 / 637 (skip 3); test_ops6 178 / 181 - 3 ca FAIL (#6 #7 #133)
  la test phu thuoc dong ho that (ky vong "micro < 7 ngay ke tu 19/11 09:31"), ban goc fd0a2718 chay mot minh cung FAIL dung 3 ca do
  (diff danh sach PASS / FAIL goc vs net1 = rong) => khong chan NET1; sua test_ops6 la viec rieng.
- MASTER da ghim ac508dcf vao deploy/gates/A1_APPROVED_OPS.commit ngay 30/11 (giu dong fd0a2718 cho rollback).
- Ho so pilot: doi jar giua pilot = su kien phai ghi vao D_ cua ngay owner swap (md5 cu -> moi, gio, PID moi); PILOT-M khong co quy
  dinh cam doi jar; cac buoc gate ve sau doc md5 jar moi tu golive_lib.sh cua worktree c3_net1.
- Rui ro con lai: POST / PUT trung nhip 3 gio van UNKNOWN (rat hiem; reconcile co test nhung chua tung chay tien that; khoang ho xau
  nhat: stop lan arm dau ~10 giay + 1 nhip); khi GET cham, lenh co the vao tre them 12-24 giay (truoc day mat han tin hieu).
