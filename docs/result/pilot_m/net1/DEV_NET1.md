# DEV_NET1 - hotfix-net1 (C3LiveClient: GET thu lai 1 lan khi IOException + chan doan) - 2026-11-29 (ban don lan 3)

## TOM TAT CHO OWNER (5 dong)
1. Doi jar bot 242: CU hotfix-ks 01cfbb4324fb4a10b615dc3c976ddc73 -> MOI NET1 55fe7e20516da9655e13a71104e68964 (chi khac C3LiveClient.class).
2. Moi lenh chay tren ORACLE, trong worktree ~/claude_master/w3/c3_net1 (nhanh v1.2/hotfix-net1, HEAD ac508dcf). KHONG can truyen NET1_MD5.
3. Chi swap trong phut :10-:44, khi KILLSW HOURLY gan nhat open=0 va dong [GATE] vua in n_pass=0; script tu kiem tk con phang + C3_UNRESOLVED=0.
4. Sau swap: moi script go-live (boot_undrain, pilot_down, pilot_on, make_gate...) chay tu ~/claude_master/w3/c3_net1; neu rollback => tu ~/claude_master/w3/c3_ops7.
5. Dieu kien: MASTER da them ac508dcf vao deploy/gates/A1_APPROVED_OPS.commit (thieu => script TU CHOI ca DRY).

## LENH (theo thu tu, ORACLE, moi lenh 1 dong)
(1) Test offline:  cd ~/claude_master/w3/c3_net1 && git rev-parse --short HEAD && bash ops/c3live/hotfix_net1/test_swap_jar_net1.sh      => ac508dcf + "TEST PASS 11/11"
(2) DRY:           cd ~/claude_master/w3/c3_net1 && DRY=1 bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh      => "DRY PASS"
(3) Swap that:     cd ~/claude_master/w3/c3_net1 && bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh      => go YES; ket thuc rc 0
(4) Hau kiem:      ssh -p 2222 -o BatchMode=yes -i <SSH_KEY_PATH> root@<PROD_IP> "ps -C java -o pid,etime,comm; grep -a -E 'C3-HTTP\] GET thu lai 1 lan|KILLSW\] HOURLY|C3-LIVE-RECON\] HOURLY' /home/chuyennd/java/v_t_m/logs/full.log | tail -n 4 | cut -c1-220"
                   => co dong "...(khong phai timeout): BAT (LIVE_C3_HTTP_GET_RETRY)" sau gio swap; PID bot moi (etime nho); KILLSW C1..C6/A40 0/0; RECON khop.
                   Trong ~3 h tiep: "[C3-HTTP] GET retry OK path=..." hoac thong diep "IO <Lop>: <msg>" (chan doan). Khong duoc thay TIMEOUT_UNKNOWN_STATE.
(5) Rollback:      cd ~/claude_master/w3/c3_net1 && MODE=rollback bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh      => ve 01cfbb43; sau do dung worktree ~/claude_master/w3/c3_ops7
Bot restart ngoai y sau swap: cd ~/claude_master/w3/c3_net1 && DRY=1 bash ops/c3live/golive_boot_undrain.sh  roi  cd ~/claude_master/w3/c3_net1 && bash ops/c3live/golive_boot_undrain.sh  (go 'YES MO LAI').

## Code (v1.2/hotfix-net1; khong push)
Commit: 7f5458d0 code v1, 944dbcbd script v1, fb5f13e2 code v2, 8ad4b31f script v2, ac508dcf ghim md5. Goc fd0a2718 (src/main = jar live).
- C3LiveClient.call(): toi da 2 lan gui (attempt < 2). GET + IOException (khong phai HttpConnectTimeout / Connect / HttpTimeout / Interrupted)
  => gui lai 1 lan: rate.acquire, maybeSyncTime, timestamp moi, ky lai. Thanh cong => WARN "[C3-HTTP] GET retry OK path=<path> cause=<Lop>: <msg>".
  Lan 2 loi => phan loai cua loi do (IOException: OTHER notExecuted=true nhu cu) + " (lan 1: <Lop>: <msg cat 120>)". POST/DELETE/PUT khong thu lai.
- Chan doan (luon): "<M> <path>: IO <Lop>: <message cat 200, bo ?query / signature / timestamp / api key>".
- Co: env LIVE_C3_HTTP_GET_RETRY (constructor, System.getenv); mac dinh BAT; 0/false/off = TAT. INFO khoi dong "[C3-HTTP] GET thu lai 1 lan ...: BAT|TAT".
- Test Java: C3LiveClientTest 22/22; goi c3live 415/415 (mvn -o test, LIVE_IS_SHADOW_HOST=true, PrivateConfig STUB).

## Jar
- Cu (live): /home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks  md5 01cfbb4324fb4a10b615dc3c976ddc73
- Moi: /home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks_net1  md5 55fe7e20516da9655e13a71104e68964 (600)
- 8972/8972 entry cung thu tu; duy nhat com/binance/chuyennd/c3live/client/C3LiveClient.class khac (md5 e63439e9b3e1545979f9719741065bb6).
- Ghim (ac508dcf): golive_lib.sh NJ_MD5 + GL_NJ_PIN = 55fe7e20; GOLIVE_MANIFEST.md5; golive_swap_jar_net1.sh NET1_MD5. Giu 01cfbb43 cho rollback.

## Script ops/c3live/hotfix_net1/
- build_net1_jar.sh (da chay 29/11 20:12) | golive_swap_jar_net1.sh (vo mong quanh golive_swap_jar.sh goc + kiem phang:
  POS_TOTAL=ORD_TOTAL=ALGO_TOTAL=0, C3_UNRESOLVED=0, API_OK=1) | test_swap_jar_net1.sh (offline, 11/11).
- Gioi han TOCTOU: kiem phang 1 lan truoc script goc (khong chen duoc truoc buoc stop ma khong sua goc) => dieu kien o TOM TAT muc 3.

## Thoi gian GET + anh huong
- Truoc: <= ~12 s (rate 2 s + timeout 10 s; ~24 s neu kem sync /time). Sau: xau nhat ~gap doi, chi khi lan 1 IOException den muon va lan 2 treo.
  Su co thuc te (ket noi cu bi dong): loi den ngay => them < 1 s.
- KS periodic 15 s (OpsHooks.java:42), poll equity ngoai khoa engine (KSE 4fdda6f8 trong jar live); C5 = 300 s => khong kich nham.
- Entry tick :06 dung chung khoa C3MainEquity voi KS => co the tre them <= ~12 s (van trong phut). Chua xac nhan deadline cung trong duong entry.
- RECON / LegacyRefresher hourly: khong anh huong.

## Rui ro con lai
- POST/DELETE va PUT keepAlive trung nhip 3 h van nhu cu (UNKNOWN -> reconcile co test; keepAlive tu ket noi lai ~1 s).
- Doi jar giua pilot: MASTER ghi vao D_ ngay swap; gate PILOT cu (jar_md5=01cfbb43) khong dung voi jar moi.
- Chua tai hien HTTP/2 GOAWAY that (test HTTP/1.1 cuc bo; live JDK 11.0.22).

## Test ops offline (worktree c3_net1 @ ac508dcf)
(cap nhat o duoi khi xong)
