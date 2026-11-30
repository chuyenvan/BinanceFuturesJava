# A1_NET1 - audit doc lap hotfix-net1 (C3LiveClient GET retry + script doi jar) - 2026-11-29

Doi tuong: worktree ~/claude_master/w3/c3_net1, nhanh v1.2/hotfix-net1, 7f5458d0 (code+test), 944dbcbd (script), goc fd0a2718.
Pham vi audit: doc code/test/script, tu chay mvn -o test, 9 dot bien tren ban copy (/tmp, da xoa), parity class vs jar live.
KHONG vao 242, KHONG chay build_net1_jar.sh / golive_*, KHONG mvn package.

## PHAN QUYET
- CODE  : PASS-WITH-MINOR (khong co loi NGHIEM TRONG / VUA; 4 NHO, khong chan).
- SCRIPT: FAIL (sua nho): test_swap_jar_net1.sh tu chay = TEST FAIL 7/9 (loi cua test, khong phai cua wrapper) +
          2 viec chan da biet (m1, NJ_MD5) - trong do m1 CHAN CA viec swap, NJ_MD5 chan ca cong cu giam rui ro (boot_undrain, pilot_down).
- CHO BUILD (build_net1_jar.sh tren Oracle): CO - class tai lap duoc, md5 khop, khong thieu class long.
- CHO DUA OWNER (swap 242): KHONG - cho dieu kien o muc "VIEC CON LAI".

## A. Toan ven
- git status --short: sach. log: 944dbcbd, 7f5458d0, fd0a2718. diff --stat fd0a2718..HEAD: dung 5 file (+339/-45):
  3 script ops/c3live/hotfix_net1/*, C3LiveClient.java, C3LiveClientTest.java. Khong file ngoai pham vi.

## B. Code C3LiveClient.java (git diff -w)
1. Dieu kien retry (C3LiveClient.java:526-579): vong for(attempt=0; resp==null; attempt++); chi nhanh catch(IOException) (:567)
   co `!mutating && getRetry && attempt == 0` => continue. Thu tu catch: HttpConnectTimeoutException (:560, OTHER, khong retry),
   ConnectException (:562, OTHER), HttpTimeoutException (:564, TIMEOUT_UNKNOWN_STATE, khong retry), IOException (:567),
   InterruptedException (:574, giu co interrupt, khong retry - nhu cu). => "timeout" = HttpTimeoutException + HttpConnectTimeoutException
   (+ ConnectException khong retry). SocketTimeoutException / InterruptedIOException KHONG duoc loai rieng, nhung JDK11 HttpClient
   bao timeout bang HttpTimeoutException; neu IOException con lai xay ra muon thi lan 2 van bi chan boi requestTimeout.
   Toi da 2 lan gui (attempt==0 moi retry). Khong lap vo han voi HttpClient that (send khong bao gio tra null).
   Thoi gian toi da 1 GET: truoc = rateMaxWait (mac dinh 2 s) + [sync /time] + requestTimeout (mac dinh 10 s);
   sau = ~2 lan nhu vay (~24 s xau nhat neu IOException den muon roi lan 2 timeout). Ca su co thuc te: IOException den ngay (ket noi cu).
2. POST / DELETE / PUT: mutating = !"GET" (:520); retry yeu cau !mutating => khong co duong gui lai. Test net1PostIoNoRetryUnknownState,
   net1PutDeleteIoNoRetry (PUT keepAlive + DELETE cancel, flag BAT) kiem 1 lan gui + TIMEOUT_UNKNOWN_STATE. Dot bien M1 bi bat.
3. Lan 2: lap lai TOAN BO than vong: rate.acquire (tinh weight lan 2 - dung, vi request that su gui), maybeSyncTime (chi sync neu het han;
   /time la Sec.NONE nen khong de quy sau hon), dung lai query, recvWindow, timestamp moi, ky lai. Bien moi: getRetry (final),
   firstIo / t0 / attempt (bien cuc bo) => KHONG co trang thai dung chung moi giua cac luong.
4. Lan 2 loi: IOException => OTHER, notExecuted=true (y nhu cu, message moi "IO <Lop>: <msg>"). "Lech nho" cua DEV: lan 2 timeout =>
   TIMEOUT_UNKNOWN_STATE notExecuted=true; ConnectException => OTHER; HTTP loi => ErrorMapper; rate.acquire het cho => loai cu.
   Tat ca deu la ket qua GET DA CO THE gap o lan goi dau trong code cu => caller khong gap loai ket qua moi. Chap nhan.
5. Flag: env LIVE_C3_HTTP_GET_RETRY doc 1 lan trong constructor 4 tham so (:98-100, System.getenv); getRetryEnabled (:631):
   null/""/khac => BAT; "0"/"false"/"off" (trim, khong phan biet hoa thuong) => TAT. TAT => nhanh retry khong vao, luong giong cu
   (khac duy nhat: message IO co them ": <msg>" da lam sach, va dong INFO luc tao client). Production tao 1 client
   (GatewayFactory:95 qua create) => INFO 1 dong / lan khoi dong.
6. Log: SLF4J (LOG.info / LOG.warn), khong System.out. WARN "[C3-HTTP] GET retry OK path={} cause={}" - path khong co query;
   cause = ioDetail: thay apiKey => <KEY>, "?..." => ?<Q>, signature=/timestamp= => <X>, bo xuong dong, cat 200 ky tu.
   Secret khong bao gio nam trong message. Tan suat ~1 / 3 h => ~8 dong / ngay.
7. Ngoai pham vi: chi them 1 dong INFO (DEV da khai); t0 dat lai moi lan (latMs debug chi do lan cuoi). Khong doi timeout / ten / thu tu.
   javap -p cu vs moi: chi THEM field ENV_GET_RETRY, getRetry, constructor 5 tham so, getRetryEnabled, ioDetail; khong xoa / doi chu ky
   nao => tuong thich nhi phan voi cac class khac trong jar.

### Phat hien CODE
- NHO-C1 C3LiveClient.java:526 dieu kien vong dua vao `resp == null`; neu send() tra null (khong xay ra voi JDK HttpClient) se gui lai
  khong gioi han, ca POST. De xuat cung hoa: `for (int attempt = 0; resp == null && attempt < 2; attempt++)` + kiem resp != null sau vong.
- NHO-C2 :568-573 khi lan 2 cung loi, chi tiet IOException lan 1 bi mat (message chi co loi lan 2) - giam gia tri chan doan.
  De xuat (tuy chon): them ioDetail(firstIo) vao message khi firstIo != null.
- NHO-C3 Thoi gian GET xau nhat ~gap doi (muc B1). Chua kiem duoc anh huong toi chu ky kill-switch equity poll / entry tick.
- NHO-C4 Test chi phu HTTP/1.1 (HttpServer cuc bo); duong HTTP/2 GOAWAY that (gia thuyet su co) khong tai hien duoc.

## C. Test (tu chay, Oracle JDK 11.0.33; live chay JDK 11.0.22)
- LIVE_IS_SHADOW_HOST=true mvn -o test -Dtest='com/binance/chuyennd/c3live/**/*Test*': Tests run 414, Failures 0, Errors 0, EXIT 0.
  C3LiveClientTest 21/21. (Khop bao cao DEV.)
- 7 test moi doc ky: transport = com.sun HttpServer cuc bo that, Resp.broken() gui Content-Length 100 roi 2 byte va dong => IOException
  that cua HttpClient (khong mock). Kiem so lan gui theo path/method, chu ky doc lap (javax.crypto), timestamp tang, chu ky khac, log sach.
- Dot bien (ban copy /tmp, mvn -o test -Dtest=C3LiveClientTest):
  | # | Dot bien                                              | Bi bat? | Test fail                                          |
  | 1 | retry ca POST/DELETE/PUT (bo !mutating)               | CO      | net1PostIoNoRetryUnknownState, net1PutDeleteIoNoRetry |
  | 2 | retry ca khi HttpTimeoutException (GET)                | CO      | net1GetTimeoutNoRetry                              |
  | 3 | retry 2 lan (attempt < 2)                              | CO      | net1GetIoTwiceSameAsOld                            |
  | 4 | khong ky lai (timestamp co dinh truoc vong)            | CO      | net1GetIoThenOkRetriesOnceResigned, signedMarketOrderRoundTrip |
  | 5 | co TAT van retry                                       | CO      | net1FlagOffSameAsOld                               |
  | 6 | ioDetail khong lam sach (in nguyen message)            | CO      | net1FlagParsingAndIoDetailSanitized                |
  | 7 | env null => TAT (doi mac dinh)                         | CO      | net1FlagParsingAndIoDetailSanitized                |
  | 8 | WARN in URI day du (co query/signature) thay path      | CO      | net1GetIoThenOkRetriesOnceResigned                 |
  | 9 | lan 2 loi => TIMEOUT_UNKNOWN_STATE / notExecuted=false | CO      | net1GetIoTwiceSameAsOld, net1FlagOffSameAsOld      |
  9/9 dot bien bi bat.

## D. Parity jar (DIEM NGHIEM TRONG neu sai) - DAT
- Jar live goc: /home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks md5 01cfbb4324fb4a10b615dc3c976ddc73 (khop).
- Bien dich lai fd0a2718 (ban copy /tmp, mvn -o compile): C3LiveClient.class a132c35d..., C3LiveClient$Sec.class 4ca49440...,
  C3LiveClientConfig.class 2799b629..., C3LiveClientConfig$Builder.class 945b43ab... = GIONG HET entry trong jar (unzip -p | md5sum).
- Sau sua (worktree, mvn -o test): C3LiveClient.class 89a07f39ab31c0160dfcf6064c9ee641 (= CLS_MD5 ghim trong build_net1_jar.sh:13),
  $Sec / Config / Builder khong doi. Jar chi co 4 entry C3LiveClient* ; ban moi sinh dung 4 class do: KHONG co lop long / an danh moi
  (lambda IN_WRITE co tu truoc, javac dung invokedynamic, khong sinh file). => thay DUNG 1 entry la du; khong thieu class luc chay.
- Chua kiem: patch_jar.py / cmp_jar.py (hotfix_ks, da qua A1 HOTFIX-KS) - khong doc lai lan nay.

## E. Script
- bash -n: OK ca 3 script moi + golive_swap_jar.sh + golive_lib.sh.
- build_net1_jar.sh: set -euo pipefail; ghim md5 jar cu + md5 class; khong ghi de jar dich; umask 077 + chmod 600; chi thay 1 entry. OK.
- golive_swap_jar_net1.sh: vo mong, `exec env SJ_OLD_MD5/SJ_NEW_MD5/SJ_OLD_JAR/SJ_NEW_JAR MODE` vao golive_swap_jar.sh goc
  (goc doc dung cac bien SJ_* :38-41). KHONG lam yeu kiem tra nao cua goc: m1 (:31-35), manifest M5 (:37), khung :10-:44 (gl_time :114/:117),
  DRY=1 (:113, DRY duoc giu qua exec env), YES, KILL_SWITCH token, PAUSE, backup, rollback tu dong, SIGHUP / ssh dut (gl_once_resume)
  deu la cua goc. NET1_MD5 phai la 32 hex (:32) => placeholder TU CHOI truoc moi ssh. MODE ngoai swap|rollback TU CHOI (:33).
  Kiem tk con phang (:34-40, chi MODE=swap): gl_api242 scope (python tren 242, key chi trong process, in KEY=VAL), loc
  API_OK/POS_TOTAL/POS_LIST/ORD_TOTAL/ALGO_TOTAL/ERR - chi dem + ten symbol, khong in bi mat. Can END_API, khong ERR, API_OK=1, 3 tong = 0.
  Rollback bo qua kiem phang (hop ly: phai quay lai duoc bat ky luc nao).
- Khong co rm -rf / kill moi trong 3 script moi.

### Phat hien SCRIPT
- VUA-S1 test_swap_jar_net1.sh:9 + golive_swap_jar_net1.sh:14: test SOURCE wrapper => thua ke `set -uo pipefail`; dong :18 va :19
  `bash wrapper ... | grep -q ...` co pipefail => rc pipeline = rc wrapper (1) du grep khop => FAIL. Tu chay: "TEST FAIL 7/9"
  (FAIL "NET1_MD5 placeholder => exit 1", FAIL "MODE sai => exit 1"). Da xac nhan co che bang pipeline vo hai
  (pipefail rc=1, khong pipefail rc=0). Hau qua: buoc 2 trong lenh owner cua DEV_NET1.md ("=> TEST PASS 9/9") se KHONG dat.
  Sua: them `set +o pipefail` ngay sau dong 9 cua test (hoac bat output vao bien roi grep). Logic wrapper :32/:33 doc thay dung.
  Ghi chu: lenh chay truc tiep wrapper (de doi chung) bi he thong quyen CHAN nguyen van: "Permission for this action was denied by the
  Claude Code auto mode classifier. Reason: [Destructive or Unwanted Actions]." - toi dung, khong tim cach khac.
- VUA-S2 (viec con thieu a) NJ_MD5: golive_swap_jar.sh KHONG dung NJ_MD5 (dung SJ_*) => KHONG chan swap. NHUNG sau swap, voi
  jar dang chay != NJ_MD5 (golive_lib.sh:12 va GL_NJ_PIN :23 - ca hai ghim 01cfbb43, khong ghi de duoc neu khong GL_TEST=1) se TU CHOI:
  golive_boot_undrain.sh:48 (bot restart ngoai y => boot guard drain => KHONG mo lai duoc), golive_pilot_down.sh:50 (HA VON - cong cu
  giam rui ro), golive_pilot_on.sh:71, golive_micro_on.sh:168, golive_make_gate.sh:126, golive_make_gate_pilot.sh:111, gl_gate :337/:417,
  dry_enable_grid_sizing.sh:47. DEV chi liet ke make_gate/pilot_on/micro_on - thieu boot_undrain + pilot_down.
  (golive_live_off drain / golive_monitor khong phu thuoc NJ_MD5 - drain khan van dung duoc.)
- VUA-S3 (viec con thieu b) m1: golive_swap_jar.sh:31-35 doi HEAD cua worktree chua script nam trong deploy/gates/A1_APPROVED_OPS.commit
  VA ops/c3live khong co sua chua commit => CHAN CA DRY=1 lan swap. Cung vi ly do nay KHONG duoc sua NET1_MD5 trong file ma khong commit
  (dung env NET1_MD5=<md5> nhu DEV ghi, hoac commit gia tri that roi duyet lai).
- NHO-S4 golive_swap_jar_net1.sh:34-40 kiem phang chi 1 lan TRUOC YES (TOCTOU: bot co the mo lenh giua luc kiem va luc stop; script goc
  van an toan voi vi the mo - chi la lop bao thu them). Kiem phang chi dua tren san, khong xet so c3 (C3_UNRESOLVED / C3_BOOK_LIST cung co
  trong output scope) - de xuat them `C3_UNRESOLVED` bat dau bang "0" vao net1_flat_ok.
- NHO-S5 wrapper goi ssh doc 242 (gl_api242) TRUOC khi script goc kiem m1/manifest => ca khi se bi TU CHOI van co 1 lan doc san (chi doc).
- NHO-S6 golive_swap_jar.sh:252 chi kiem KILLSW_EQ_POLL_UNLOCKED khi CHK_JAR = SJ_NEW_MD5 => khi rollback (tu dong hoac MODE=rollback)
  ve hfks in "INFO jar r4u3fin2 khong co ban va" (sai chu, bo qua kiem co ban va deadlock cho jar hfks). DIRTXT / ten .hfks_ van ghi "hotfix-ks".
- NHO-S7 net1_flat_ok dinh nghia ham long `v()` (toan cuc khi goi) - vo hai vi sau do exec; luu y neu tai su dung lib.

## De xuat thay doi TOI THIEU (thu tu)
1. DEV: test_swap_jar_net1.sh - them dong sau dong 9: `set +o pipefail`. Chay lai => TEST PASS 9/9. (Tuy chon NHO-C1, NHO-S4.)
2. Owner/DEV: build (Oracle) => NET1 md5 (tat dinh vi patch_jar chep nguyen byte).
3. DEV, CUNG nhanh v1.2/hotfix-net1, 1 commit "bump pin jar net1":
   - ops/c3live/golive_lib.sh:12  NJ_MD5=${NJ_MD5:-<NET1_MD5>}   va  :23  GL_NJ_PIN=<NET1_MD5>   (CA HAI, khong thi :28-31 ep ve pin cu)
     + cap nhat chu thich :12-14 (01cfbb43 thanh "jar truoc").
   - ops/c3live/GOLIVE_MANIFEST.md5: dong golive_lib.sh = md5 moi (md5sum -c --strict phai sach).
   - ops/c3live/hotfix_net1/golive_swap_jar_net1.sh:16 NET1_MD5=${NET1_MD5:-<NET1_MD5>} (bo placeholder).
   - ops/c3live/test/{test_ops5,test_ops6,test_fake242,test_swap_jar,test_deploy_chain}.sh co tham chieu 01cfbb43/NJ_MD5: chay lai, sua neu do.
4. A1 audit delta commit (3) => MASTER them HEAD moi vao deploy/gates/A1_APPROVED_OPS.commit.
5. Owner (Oracle, tu worktree c3_net1): DRY=1 bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh => "DRY PASS"; roi chay that trong khung.
6. Sau swap: MOI script go-live owner chay tu worktree c3_net1 (pin net1). Neu MODE=rollback ve hfks: quay ve dung worktree ops cu
   (pin 01cfbb43) cho boot_undrain / pilot_down. MASTER ghi D_20261129/30 "doi jar giua pilot" + md5 moi.

## F. Rui ro van hanh
- Restart: bot nap run/c3live_book.json + recon khoi dong (leg PENDING huy, SENDING/UNKNOWN tra san), run/KILL_SWITCH; dang 0 vi the
  => rui ro thap. Script goc: KILL_SWITCH token truoc stop, chi go sau hau kiem DAT; bot tat ~20-90 s.
- Thoi diem: phut :10-:44 (gl_time), tranh 07/19h, 00:50-01:20, 12:50-13:20; tk con phang; khong ngay co su kien pilot.
- Xac nhan sau deploy (242 logs/full.log, chi doc): 1 dong "[C3-HTTP] GET thu lai 1 lan khi IOException (khong phai timeout): BAT
  (LIVE_C3_HTTP_GET_RETRY)"; hau kiem goc OK jar_PROCESS_dang_mo=<NET1>; trong ~3 h: "[C3-HTTP] GET retry OK path=... cause=<Lop>: ..."
  hoac loi "IO <Lop>: <msg>" (chan doan). Khong duoc thay TIMEOUT_UNKNOWN_STATE tang bat thuong.
- Quay lai: MODE=rollback bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh (khong can phang) - hoac tat bang env
  LIVE_C3_HTTP_GET_RETRY=0 (can sua env.sh + restart => nang hon rollback jar).
- Ho so pilot: md5 jar doi => moi gate cu jar_md5=01cfbb43 vo hieu voi jar moi; restart lam moi tuoi ket noi (moc ~3 h dich theo).

## KHONG kiem duoc
- Hanh vi that HTTP/2 GOAWAY tren JDK 11.0.22 (live); test chay JDK 11.0.33, HTTP/1.1.
- Chay truc tiep wrapper voi placeholder / MODE sai (bi he thong quyen chan); RUN_BASE=1 (test_swap_jar.sh goc) khong chay.
- patch_jar.py / cmp_jar.py; jar net1 that (khong build); trang thai 242; chu ky kill-switch / entry tick voi GET cham gap doi.

# VONG 2 - 2026-11-29 (fb5f13e2 code v2, 8ad4b31f script v2, ac508dcf ghim md5; HEAD ac508dcf88d7a750a504da67154b818273209604)

## PHAN QUYET VONG 2
- CODE: PASS. SCRIPT: PASS-WITH-MINOR. JAR NET1: PASS.
- CHO DUA OWNER: CO, sau 3 dieu kien: (1) test_ops5 + test_ops6 chay THAT (tmp trong /tmp) va PASS, test_fake242 + test_deploy_chain PASS;
  (2) MASTER them ac508dcf vao A1_APPROVED_OPS.commit (lenh o muc 4); (3) owner dung DUNG muc "(ii) Lenh MOT DONG" cua DEV_NET1.md
  (khoi cu dong 4-8 + 32-38 da LOI THOI - xem muc 6).

## 1. Diff 944dbcbd..ac508dcf (7 file, +66/-18) - git status sach
- Code v2 (C3LiveClient.java): vong "resp == null && attempt < 2"; sau vong resp == null => GatewayException (OTHER cho GET /
  TIMEOUT_UNKNOWN_STATE cho ghi, khong gui them); why1 = " (lan 1: " + cut(ioDetail(firstIo),120) + ")" gan vao 5 thong diep loi
  (connect timeout / khong ket noi / timeout / IO / interrupted). Phan loai + notExecuted KHONG doi; ioDetail da lam sach key / query /
  signature / timestamp nen why1 khong lo. Them static cut(). Khong hanh vi moi khac. Test +1 (net1IoThenTimeoutKeepsTimeoutKindWithCause1)
  + kiem them. NHO: neu rate.acquire nem o lan 2 thi thong diep khong kem why1 (chi anh huong chan doan).
- Script v2: test "set +o pipefail" sau source (sua VUA-S1); net1_flat_ok them truong dau C3_UNRESOLVED = 0 (thieu dong => TU CHOI);
  in C3_UNRESOLVED; ghi chu TOCTOU. Test placeholder doi sang NET1_MD5=CHUA_DIEN (khong roi ve md5 that => khong ssh). Dung.
- Ghim md5: golive_lib.sh:12 NJ_MD5 va :23 GL_NJ_PIN = 55fe7e20... (CA HAI); GOLIVE_MANIFEST.md5 dong golive_lib.sh = 2d0d058f;
  md5sum -c --strict (tu chay, chi doc): sach, rc 0. wrapper:16 NET1_MD5=55fe7e20; build:13 CLS_MD5=e63439e9.
- git grep 01cfbb43 ac508dcf -- ops deploy (deploy: 0 dong), phan loai:
  golive_lib.sh:12, :23 = chi chu thich "truoc: 01cfbb43" | golive_swap_jar.sh:3 chu thich, :39 SJ_NEW_MD5 mac dinh (wrapper ghi de
  bang SJ_NEW=NET1; script goc chay tran = huong cu r4u3fin2->hfks) | build_net1_jar.sh:2 chu thich, :12 OLD_MD5 (jar nguon de va) |
  wrapper :3, :10 chu thich, :17 HFKS_MD5 (jar rollback). => KHONG con cho nao ghim 01cfbb43 voi vai tro "jar dang chay".
  ops/c3live/test/* khong chua 01cfbb43 (dung GL_TEST=1 + NJ_MD5 rieng).
- Cron golive_monitor chay ban ghim deploy/pinned/golive_monitor_d60882c1b872: KHONG goi gl_gate / NJ_MD5 => khong bi anh huong.

## 2. Jar NET1 - DAT
- md5 55fe7e20516da9655e13a71104e68964, quyen 600 ubuntu. 8972 / 8972 entry; so ten + crc + kich thuoc (unzip -lv):
  DUNG 1 entry khac = com/binance/chuyennd/c3live/client/C3LiveClient.class.
- unzip -p NET1 <entry do> | md5sum = e63439e9b3e1545979f9719741065bb6 = CLS_MD5 = md5 class toi bien dich tu ac508dcf.
  $Sec / Config / Builder giu md5 jar cu; khong class long moi.

## 3. Test (tu chay)
- mvn -o test goi c3live: 415 / 0 fail / 0 error, EXIT 0; C3LiveClientTest 22/22.
- test_swap_jar_net1.sh (doc lai: :33 return khi LIB_ONLY; :35 / :36 exit truoc moi ssh) => TEST PASS 11/11.
- 5 bo ops cua DEV (~/claude_master/w3/net1_a/ops_t, doc ~20:30):
  test_swap_jar: TEST PASS 36/36 (RC 0, 629 s).
  test_ops6: KHONG CHAY - "TEST FAIL: thu muc tam phai trong /tmp" RC 1 SEC 0 (DEV dat tmp ngoai /tmp).
  test_ops5: KHONG CHAY - cung ly do (test_ops5.sh:11 chi nhan /tmp/* hoac /home/ubuntu/claude_master/tmp/*).
  test_fake242: DANG CHAY (95 PASS, 0 FAIL luc doc; dong cuoi: -- 15d v_t_m bi doi giua phien (env.sh doi trong K3) => DUNG).
  test_deploy_chain: CHUA BAT DAU (tuan tu sau fake242).
  => DEV chay lai ops5 + ops6 voi thu muc /tmp/... ; doc ket qua cuoi fake242 / deploy_chain.

## 4. Co che m1 (A1_APPROVED_OPS.commit)
- File: /home/ubuntu/claude_master/deploy/gates/A1_APPROVED_OPS.commit - file thuong, KHONG thuoc repo git nao (/home/ubuntu/claude_master
  khong phai repo). 0664 ubuntu, 5 dong, ket thuc bang newline, mtime 26/11 11:14.
- Dinh dang: "<sha 40 ky tu>  # <nhanh> A1 <phan quyet> <ngay> (<bao cao>)", 1 dong / commit.
- Kiem (golive_swap_jar.sh:31-35; giong cac script ops khac, vd golive_boot_undrain.sh:21-25): _HC = git -C <thu muc script>
  rev-parse --verify -q HEAD (SHA DAY DU); grep -qE "^$_HC([[:space:]]|$)" <file> => khop CHINH XAC dau dong, KHONG xet to tien;
  them git diff --quiet HEAD -- . (ops/c3live khong co sua da theo doi chua commit; file untracked khong tinh).
- Tien le: dong 2 = "76134a52359d38ee037dd914b64d6d04abaf70a9  # v1.2/hotfix-ks vong 2 A1 PASS-WITH-MINOR 2026-11-20
  (v12/A1_HOTFIX_KS.md VONG 2)"; dong 4 co ghi "MASTER pin 2026-11-22". Khong co lich su git => nguoi ghi chi biet qua chu thich.
- Khong vong lap: them dong vao file KHONG tao commit, HEAD c3_net1 khong doi. Neu nhanh co commit moi => HEAD doi => A1 lai + dong moi.
- Lenh cho MASTER (sau dieu kien (1)):
  F=/home/ubuntu/claude_master/deploy/gates/A1_APPROVED_OPS.commit; cp -p $F $F.bak_20261129 && printf '%s  # v1.2/hotfix-net1 ac508dcf A1 PASS-WITH-MINOR 2026-11-29 (v12/pilot_m/A1_NET1.md VONG 2)\n' ac508dcf88d7a750a504da67154b818273209604 >> $F && grep -c '^ac508dcf88d7a750a504da67154b818273209604 ' $F && git -C /home/ubuntu/claude_master/w3/c3_net1 rev-parse HEAD
  => ky vong "1" va HEAD = ac508dcf88d7a750a504da67154b818273209604. GIU dong fd0a2718 (c3_ops7 can cho rollback).

## 5. Tre entry tick khi GET cham (doc code)
- Duong: DetectEntrySignal2TradeNormal.java:1372 -> C3LiveHook.onLeg (C3LiveHook.java:93-118, DONG BO trong vong tin hieu; chup
  sizingPx TRUOC) -> C3LiveEntry.java:254 capital.capital() -> C3MainEquity.capital() (synchronized :163) -> c3Equity() (:122,
  gw.positions() khi cache het ttl) + available() (:182, gw.accountRaw()) => toi da 2 GET duoi cung khoa, moi GET nay toi ~2x cu.
- KHONG co deadline cung: khong kiem tuoi tin hieu sau capital(); cid theo barStartMs (C3LiveEntry.java:277, chong trung trong nen);
  dat lenh exec.submit (:285, bat dong bo).
- He qua tre them ~12 s / GET (ly thuyet ~24 s neu ca positions + account cung ca xau): lenh MARKET vao TRE, qty tu sizingPx cu
  (lech notional ~ bien dong gia 12-24 s); symbol sau trong cung vong cho theo (cache ttl giup). Khong lo / trung tin hieu.
  So voi cu: IOException => NO_EQUITY (C3LiveEntry.java:255) = MAT tin hieu; nay vao tre. Chap nhan (hiem; IOException
  thuong den ngay => tre thuc te ~1 RTT).

## 6. Doi chieu DEV_NET1.md
- Muc (i) dong 86-92, (ii) 94-101, boot guard 104-106: DUNG voi script (c3_ops7 HEAD fd0a2718 sach, pin 01cfbb43 - da kiem;
  rollback tu c3_net1 roi chuyen c3_ops7).
- LOI THOI / mau thuan: dong 4-8 ("NJ_MD5=01cfbb43 ... DEV KHONG sua", "NET1_MD5 placeholder") va dong 32-38 ("TEST PASS 9/9",
  truyen NET1_MD5=<md5>). DEV gach / xoa 2 khoi do de owner chi thay muc (ii). Owner KHONG can truyen NET1_MD5.
- Buoc hau kiem nen them: hau kiem goc in "OK jar_PROCESS_dang_mo=55fe7e20...".

## KHONG kiem duoc (vong 2)
- Ket qua cuoi test_fake242 / test_deploy_chain; test_ops5 / test_ops6 chua chay that. HTTP/2 that, JDK 11.0.22. Trang thai 242.
- Su co trong luc ghi muc nay: lan ghi dau dung heredoc khong trich dan => cac doan trong dau backtick bi shell thuc thi (chi lenh doc:
  md5sum -c doc stdin, grep, git diff) - khong ghi / xoa gi; muc nay da duoc ghi lai sach.

# VONG 3 - 2026-11-30 ~21:15 +07 - phan xu test_ops6 FAIL #6 #7 #133

## PHAN QUYET VONG 3
- Test ops KHONG chan NET1: CO (khong chan). Ban GOC fd0a2718 chay MOT MINH cho DUNG cung ket qua "TEST FAIL #6 #7 #133 178/181";
  danh sach PASS/FAIL tung ca (1..181) cua goc va net1 (test_ops6_r2.log) GIONG HET (diff rong). 3 ca do phu thuoc dong ho that.
- CHO DUA OWNER: CO, con 2 dieu kien: (a) MASTER them ac508dcf88d7a750a504da67154b818273209604 vao A1_APPROVED_OPS.commit (lenh muc 4
  vong 2); (b) DEV xoa / gach khoi loi thoi DEV_NET1.md dong 4-8 + 32-38. Bo test ops: swap_jar 36/36, deploy_chain 38/38, ops5 128/128,
  fake242 637/637 (SKIP 3), ops6 178/181 (3 ca ngay, co san o goc) - theo log DEV, ops6 toi tu chay lai tren goc.

## 1. Ban chat 3 ca
- Lop micro 7 ngay: golive_make_gate_pilot.sh:90-94 tinh MS = date -d "$GL_MICRO_START", so voi date +%s THAT; < 7 ngay => need
  "micro moi N ngay < 7 ke tu 2026-11-19 09:31:00 +07 ...". GL_MICRO_START ghim 2026-11-19 09:31 (golive_lib.sh:26 / :28), ghi de chi khi
  GL_TEST=1. Moc +7 ngay = 2026-11-26 09:31 +07 => tu do micro DA DU 7 ngay.
- #6 (test_ops6.sh:251-252): ky vong make_gate TU CHOI vi micro < 7 ngay (khong MIEN_MICRO7). Nay du 7 ngay => make_gate XONG, ghi gate
  (log: "=== XONG: .../GOLIVE_GATE_PILOT.ok") => FAIL. Hanh vi dung cua script theo ngay that.
- #7 (:253-254): ky vong out co "micro7=MIEN_OWNER" khi micro < 7 ngay + MIEN_MICRO7; nay du ngay => script ghi micro7=DU => FAIL.
- #133 (:614-615): GL_TEST=0, ky vong rc 1 + "bo qua ghi de GL_MICRO_START" + "bo qua ghi de NJ_MD5" + "ke tu 2026-11-19 09:31:00 +07".
  rc 1 van dung (TU CHOI vi ly do khac: MIEN_* ref khong phai commit OWNER_DECISION that); 2 canh bao "bo qua ghi de" van in;
  grep thu 3 (thong diep micro < 7 ngay) KHONG con => FAIL. NJ_MD5 trong test = $JM (md5 jar gia, test_ops6.sh:202) khac ca 01cfbb43
  lan 55fe7e20 => canh bao NJ_MD5 in o ca goc lan net1; FAIL KHONG do md5 moi. Bang chung: goc (pin 01cfbb43) FAIL y het.
- Khong lien quan NET1: 3 ca thuoc make_gate_pilot / moc micro; NET1 chi doi C3LiveClient + NJ_MD5/GL_NJ_PIN/manifest/wrapper.

## 2. Chay lai goc mot minh
- /tmp/net1_base_YTRm HEAD fd0a27185f3c6d6beb0c60884b6ad5d4694ab928, sach; khong bo test nao khac chay song song (pgrep rong);
  tmp /tmp/a1net1c.*; ~10 phut. Ket qua: TEST FAIL #6 #7 #133 178/181; #49 #51 PASS.
  => #49 #51 FAIL trong test_ops6_base.log cua DEV la do chay SONG SONG fake242 (log: "FAIL khong canary/soak" - pgrep thay canary gia
  cua fake242), khong phai loi goc / NET1.
## 3. Gia lap ngay: KHONG lam duoc ma khong sua file - "hom nay" lay tu date +%s; khong co bien NOW; faketime khong cai.
   GL_MICRO_START ghi de chi doi moc (va voi GL_TEST=0 bi bo qua theo thiet ke) - khong du de tai hien #6/#7/#133 khong sua test.
## 4. Don dep: git worktree remove /tmp/net1_base_YTRm + prune OK; worktree list grep net1_base = 0; c3_net1 HEAD ac508dcf, sach.
   Thu muc tam cua toi da xoa (can chmod u+w vi test dat pinned/ chi doc).
## 5. Ghi chu rieng (KHONG thuoc NET1): test_ops6.sh #6 #7 #133 da loi thoi theo ngay tu 2026-11-26 09:31 +07 - se FAIL mai mai voi
   dong ho that. Sua (viec rieng): cho test chay voi GL_TEST=1 + GL_MICRO_START gan day cho #6/#7, va bo / doi grep thu 3 cua #133
   sang kiem "micro_start=2026-11-19 09:31:00 +07" hoac them bien NOW gia lap trong make_gate_pilot (can A1 rieng).
