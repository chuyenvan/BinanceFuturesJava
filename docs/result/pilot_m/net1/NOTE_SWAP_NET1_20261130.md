# NOTE_SWAP_NET1_20261130 - agent giam sat 2026-11-30 ~21:55 +07 (chi doc; chua MASTER duyet)

## 1. Hau kiem doc lap 242 (luc 21:47:56 +07)
- ps: java 17606 etime 03:17 (moi), 27717 ingestor 16-09:20. 1 process bot.
- md5 jar target/binance-java-sdk-1.2.4.jar = 55fe7e20516da9655e13a71104e68964 (NET1).
- Khoi dong 21:44:39-21:44:53: [C3-HTTP] GET thu lai 1 lan khi IOException: BAT (LIVE_C3_HTTP_GET_RETRY); MINUTE-GUARD BAT; MINUTE-FIN BAT;
  LIVE-SIZING LIVE_APPLY_GRID_RATIO=true F_BASE=0.015; LIVE_PROFILE=c3_live BAT; C3-LIVE adapter=LIVE cum=0 leg_treo=0 c3_capital=5000.0
  killSwitchArmed=true X14=true stream=ws; RECON khoi dong ok=true (moi list rong); RECON HOURLY 21:44:53 khop lech 0.0000% streak=1 (bat dau lai);
  C3-LIVE-STREAM ket noi #1 -> da ket noi 21:44:51; PUSH -> ON 21:45:50 (KILL_SWITCH exists=false).
- Khong thay dong "[LIVE-DCA-GRID] ... BAT" trong log khoi dong moi (grep) - khong xac dinh duoc trang thai tu log.
- 21:44 -> 21:48: ERROR=0; WARN exception=0; c3-/c3x-/c3s- = 0; GATE 21:46/21:47 n_rej=24 n_pass=0 u=0.0000.
- KILLSW HOURLY: chua co dong nao sau swap (dong dau du kien ~22:00) - CHUA kiem.
- golive_monitor_cron.log (Oracle deploy/): 21:44:14 jar=01cfbb43; 21:46:13 jar=55fe7e20 pause=1; 21:48:11 jar=55fe7e20 pause=0 push=ON latch=NONE
  so_c3=0cum tk=SUB key=43820b5b deadman=OK; c3sub_mismatch n=0, c3sub_monitor_fail n=0. Khong KHAN.

## 2. Lenh rollback DUNG (55fe7e20 -> 01cfbb43)
- Script GOC chay tran (MODE=rollback bash .../ops/c3live/golive_swap_jar.sh): SJ_NEW_MD5 mac dinh 01cfbb43, SJ_OLD_MD5 mac dinh 64180356 (r4u3fin2)
  => rollback: FROM=01cfbb43 TO=64180356 (dong 38-48). Kiem dong 83 "jar dang chay = nguon FROM" => jar dang chay 55fe7e20 != 01cfbb43 => TU CHOI.
  => SAI (an toan vi tu choi, nhung khong rollback duoc; va dich la r4u3fin2, KHONG phai hotfix-ks). Dong "Quay lai" in o cuoi (dong 336) sai khi goi qua vo boc vi khong mang SJ_*.
- Vo boc golive_swap_jar_net1.sh (c3_net1 ac508dcf dong 16-20, 44-45): exec env SJ_OLD_MD5=01cfbb43 SJ_NEW_MD5=55fe7e20 SJ_OLD_JAR=<hotfixks jar> SJ_NEW_JAR=<net1 jar> MODE=rollback
  => FROM=55fe7e20 TO=01cfbb43 TO_JAR=/home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks (md5 kiem 21:5x = 01cfbb43, khop pin).
  MODE=rollback bo qua kiem "tk con phang" (chi swap moi kiem). => DUNG.
- Lenh mot dong (chay tren Oracle; DRY=1 truoc de chi kiem):
  cd /home/ubuntu/claude_master/w3/c3_net1 && MODE=rollback bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh

## 3. tai_khoan=CHINH(pham vi c3)
- C3LiveRuntime.java:435 (c3_net1 HEAD): chuoi HARD-CODE "tai_khoan=CHINH(pham vi c3)" - khong doc cau hinh nao => khong noi gi ve tk chinh/sub (nhan cu, gay hieu nham).
- Bang chung SUB: LegacySymbols.java ~131-160 forceReason: adapter=live va LIVE_C3_KEYS_FILE vang hoac ten chinh tac != keys_sub.env => ep C3_EXCLUDE_LEGACY_HELD=true + ly do "coi la tk CHINH".
  Log 21:44:39.528: C3_EXCLUDE_LEGACY_HELD=false (khong bi ep) => jar thay key file ten keys_sub.env. golive_monitor: tk=SUB key=43820b5b.
- Ket luan: CO - dang giao dich tren tk SUB dung thiet ke (2 nguon doc lap). De xuat P3: sua nhan log 435 in ten tk thuc.
