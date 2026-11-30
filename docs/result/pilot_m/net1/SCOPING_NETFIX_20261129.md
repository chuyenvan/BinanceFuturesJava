# SCOPING_NETFIX_20261129 - duong UNKNOWN + ban sua loi mang 3h (CHI DOC, chua sua gi)
Nguon: nhanh v1.2/ops-micro7 fd0a2718 (worktree ~/claude_master/w3/c3_ops7). GIA DINH = jar live (chua doi md5).
Live JDK: /usr/lib/jvm/java-11-openjdk-11.0.22 (readlink /proc/9680/exe). Log 242 tu 21/11: 0 dong UNKNOWN / TIMEOUT_UNKNOWN_STATE / "trang thai khong ro".

## P1. Duong UNKNOWN (C3LiveClient.java:500 mutating = method != GET; :542 IOException tren mutating => TIMEOUT_UNKNOWN_STATE)
| Lenh | file:dong | cid truoc khi gui / on dinh | Khi UNKNOWN | Khoang ho | Muc |
|---|---|---|---|---|---|
| Vao lenh / DCA MARKET BUY | exec/C3LiveOrderExecutor.java:290 | co, book.markSending persist TRUOC (:280), resend CUNG cid | markUnknown -> resolve(): cho safeRetry 10 s (:49) -> queryOrder(cid); CO => apply; ABSENT => gui lai cung cid, toi da 3 lan (:50) roi huy; sweep :548-565 cho leg ton | <= ~10-30 s tre vao lenh; khong trung lenh (cid trung bi san tu choi) | THAP |
| Dat stop / trailing (algo STOP_MARKET) | exit/TrailingStopManager.java:300-366 | co, C3LiveCids.stop(sym,phut,seq) + setPendingStop persist truoc | giu pending; resolvePending :371-411 sau safeRetry: queryStop(cid) CO => promote, KHONG => clear, dat lai nhip sau | Lan arm DAU: vi the chua co stop ~10 s + 1 nhip trailing. Doi stop: stop CU van con (chi huy khi stop moi xac nhan NEW :420-446) => khong ho | TB (chi arm dau) |
| Dong MARKET reduceOnly (time-stop / flatten) | risk/C3LiveFlattener.java:171 | co, C3LiveCids.close(sym,phut,attempt), markClosing persist truoc | giu closeCid; luot sau checkPrevClose :197+ queryOrder(cid) | tre dong 1 luot; reduceOnly => khong dong qua | THAP |
| Huy stop (orphan / retired) | recon/OwnStopGuard.java:133 | cid cua stop | CANCEL_ERROR -> thu lai sau | thua 1 stop reduceOnly/closePosition (vo hai) | THAP |
| Huy stop closePosition MERGED | scope/C3MergedGuard.java:507 | cid cu | catch -> ERROR, thu lai nhip sau | neu stillCp: alert KHAN "TAM KHONG co stop" (:516) | TB (chi khi MERGED) |
| setLeverage / setMarginType / dualSide | guard/AccountModeGuard.java:176,215,220 | n/a (idempotent theo gia tri) | ghi action loi; checkSymbol lan sau kiem lai; MODE_GUARD chan vao | khong | THAP |
| listenKey PUT keepAlive | fill/UserStream.java:201-210; client :489 | n/a | markDown -> ket noi lai listenKey moi + bu REST (:296) | ~1 s | THAP (dang xay ra 8 lan/ngay) |
Test co phu: C3LiveClientTest.timeoutOnOrderIsUnknownState(:317); C3LiveOrderExecutorTest.ackThenTimeoutQueriesBeforeRetryNoDuplicate(:152),
absentAfterTimeoutResendsSameCidThenGivesUp(:175); TrailingStopManagerTest.unknownStopPlacementResolvedByQueryNoDuplicate(:225);
C3LiveFlattenerTest.closeTimeoutQueriesInsteadOfResendThenCancelsStop(:55); ReconcilerTest.restartWithPendingStopAlreadyOnExchangeNoDuplicate(:151).
Canary MO-5 (CanaryGateway.java:138,630) gia lap mat response 1 lan. CHUA tung chay tren live that.
Khoang ho nguy hiem nhat: POST stop LAN ARM DAU roi UNKNOWN -> ~10 s + 1 nhip khong stop; neu queryStop sau 10 s tra "khong co" ma lenh
den san tre => 2 stop reduceOnly (vo hai). Phat hien: resolvePending (nhip trailing), RECON hourly doi qty. Gia truoc arm von khong co stop (thiet ke C3).

## P2. Ban sua
Client: C3LiveClient.java:101-102 tao 1 HttpClient (khong set version => JDK11 uu tien HTTP/2 qua ALPN); :524-548 send + catch.
Moi request REST (ke ca keepAlive PUT, funding, time) di qua client nay; websocket user stream la OkHttp rieng (khong lien quan).
- P1 retry GET 1 lan khi IOException: ~10-15 dong o :542 (chi khi !mutating, chi IOException khong phai HttpTimeoutException), khong sleep / sleep 200 ms.
  Rui ro rat thap; trong so weight rate +1 request/3h. Test: C3LiveClientTest them ca GET IOException -> thanh cong lan 2; POST IOException -> KHONG retry.
  KHONG cho PUT keepAlive (da tu phuc hoi ~1 s, khong can).
- P2 ep HTTP_1_1 (.version(HTTP_1_1) :101, 1 dong): JDK HTTP/1.1 co co che ConnectionExpiredException + tu thu lai GET tren ket noi pool cu;
  NHUNG doi transport cho MOI request (so ket noi/latency/handshake), chua chung minh live dang dung h2 (log chi co ten lop IOException).
  POST van co the UNKNOWN neu ket noi bi dong giua chung. LOAI lam buoc dau.
- P3a tham so JVM: jdk.httpclient.keepalive.timeout chi la IDLE timeout (JDK11 ap HTTP/1.1; h2 khong co tren 11); ket noi o day khong bao gio idle
  => KHONG giai quyet. Khong co thuoc tinh "max lifetime". LOAI.
- P3b tao lai HttpClient moi ~2h30 (truoc moc 3h): ~25 dong trong C3LiveClient (volatile http + doi o dau send khi het tuoi; JDK11 khong co close(),
  client cu tu giai phong khi het tham chieu). Loai bo nguyen nhan cho CA POST. Rui ro: thread selector client cu ton den GC; can test doi client giua request.
- P4 phan loai POST notExecuted khi IOException: KHONG phan biet an toan duoc byte da toi san hay chua (truoc ghi / sau ghi deu ra IOException). LOAI.
De xuat: Dot 1 = P1 (GET) + them e.getMessage() vao thong diep :543-544 (chan doan h2/GOAWAY). Dot 2 (neu MASTER muon xoa ca rui ro POST) = P3b.
Ca hai sau co env (mac dinh BAT o live, TAT => byte-identical hanh vi cu), Javadoc, test don vi.

## P3. Quy trinh (tien le HOTFIX-KS 19/11: v1.2/hotfix-ks 76134a52, worktree w3/c3_hotfix)
- DEV: worktree + nhanh moi tu v1.2/ops-micro7 (vd v1.2/hotfix-net); sua NHO 1 muc dich (docs/rules/code.md); mvn compile/test voi
  LIVE_IS_SHADOW_HOST=true + stub PrivateConfig (nhu build_hotfix_jar.sh dong 4); commit, KHONG push (AGENT_RUNBOOK muc 6).
- Jar: ops/c3live/hotfix_ks/build_hotfix_jar.sh = jar live + CHI thay class sua (patch_jar.py, chep nguyen byte entry khac, khong dung key) -> md5 ghim.
- Owner: ops/c3live/golive_swap_jar.sh (DRY=1 truoc; khung :10-:44; KILL_SWITCH token, stop/start, hau kiem, rollback tu dong; MODE=rollback).
  Script hien ghim cap jar hfks; can ban moi cho cap jar moi + test/test_swap_jar.sh.
- Ho so pilot: ~/claude_master/v12/pilot_m chi co D_2026112x.md + 2 note; KHONG tim thay prereg PILOT-M quy dinh doi jar giua pilot => MASTER chot va ghi D_ ngay doi jar.

## Khong xac dinh duoc
md5 jar live vs ops-micro7; live co dung HTTP/2 thuc khong; JDK11 retry GET tren ket noi h2 bi GOAWAY (tin la khong) - can e.getMessage();
nhip chay TrailingStopManager / sweep executor (khong tim thay schedule trong c3live/runtime).

## [MASTER CHOT 29/11]
Lam DOT 1 = P1 (GET retry 1 lan khi IOException khong phai timeout) + 1 dong chan doan (ten lop + message). KHONG lam P3b luc nay (xet lai khi co bang chung tu dong chan doan). P2 / P3a / P4 loai. DEV-NET1 thuc hien tren nhanh v1.2/hotfix-net1.
