# PILOT-M - su kien van hanh 2026-11-30: DOI JAR bot live giua pilot (HOTFIX-NET1)

- Gio: owner chay `golive_swap_jar_net1.sh` 21:44:17 -> XONG 21:46:52 +07. Bot tat 2 giay (stop 21:44:36 -> start 21:44:38);
  khong mo lenh moi tong ~136 giay (KILL_SWITCH dat truoc stop, go sau hau kiem DAT 21:45:50). Luc swap: tk con phang
  (0 vi the, 0 lenh, 0 algo, C3_UNRESOLVED=0), latch NONE, gate n_pass=0.
- Jar: 01cfbb4324fb4a10b615dc3c976ddc73 (hotfix-ks) -> 55fe7e20516da9655e13a71104e68964 (hotfix-net1; chi khac
  c3live/client/C3LiveClient.class). PID 9680 -> 17606. Von C3_CAPITAL 5000, key file keys_sub.env sha8 43820b5b, adapter LIVE: khong doi.
- Ly do + audit: docs/result/pilot_m/net1/ (MASTER_NOTE_NET1_1130.md, A1_NET1.md, DEV_NET1.md, NOTE_SWAP_NET1_20261130.md).
- Hau kiem doc lap 21:47:56: PID 17606 song, md5 jar dang chay 55fe7e20, dong khoi dong `[C3-HTTP] ... BAT`, ERROR 0, GATE n_pass=0,
  RECON 21:44:53 khop lech 0 (streak dem lai tu 1), user stream ket noi, golive_monitor: tk=SUB key=43820b5b latch NONE mismatch 0.
- Anh huong toi cham PILOT-M: ngay 2026-11-30 co mot lan restart co chu dich (2 giay) - cac muc dem theo gio / streak RECON phai doc
  voi su kien nay; khong phai vi pham. Cac buoc gate ve sau doc md5 jar moi tu golive_lib.sh cua worktree c3_net1.
- Rollback DUNG (neu can): `cd /home/ubuntu/claude_master/w3/c3_net1 && MODE=rollback bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh`
  (DRY=1 truoc). KHONG dung dong "Quay lai: MODE=rollback bash .../golive_swap_jar.sh" ma script in ra: chay tran script goc se tu choi.
