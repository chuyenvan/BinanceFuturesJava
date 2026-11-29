#!/usr/bin/env bash
# =============================================================================
# golive_swap_jar_net1.sh - [HOTFIX-NET1 2026-11-29] DOI JAR v_t_m: hotfix-ks (01cfbb43) -> hotfix-net1 (NET1_MD5).
#   VO MONG quanh ../golive_swap_jar.sh (da qua A1 HOTFIX-KS): chi GHIM cap jar moi (SJ_*) + THEM kiem "tk con PHANG"
#   (0 vi the, 0 lenh, 0 algo) truoc khi swap. Moi buoc con lai (m1 A1_APPROVED_OPS, manifest M5, khung :10-:44, KILL_SWITCH token,
#   PAUSE watchdog, stop/start, hau kiem, ROLLBACK TU DONG) = script goc, KHONG sua.
#   Chay tren ORACLE, NGUOI (owner), tu worktree/nhanh da duoc A1 duyet:
#     DRY=1 bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh          # chi kiem, khong ghi 242
#     bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh                # go YES => doi jar
#     MODE=rollback bash ops/c3live/hotfix_net1/golive_swap_jar_net1.sh  # quay ve hotfix-ks 01cfbb43 (khong doi kiem phang)
#   NET1_MD5 = md5 jar build_net1_jar.sh (ghim duoi; gia tri khong phai 32 hex => TU CHOI).
#   Luu y: DIRTXT / ten file tam tren 242 cua script goc van ghi "hotfix-ks" (chi la chu, khong anh huong logic).
# =============================================================================
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); OPS=$(cd "$H/.." && pwd)
NET1_MD5=${NET1_MD5:-55fe7e20516da9655e13a71104e68964}   # jar NET1 (build_net1_jar.sh 29/11, CLS e63439e9)
HFKS_MD5=01cfbb4324fb4a10b615dc3c976ddc73
HFKS_JAR=/home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks
NET1_JAR=${NET1_JAR:-/home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks_net1}
MODE=${MODE:-swap}

# net1_flat_ok <API> : 0 neu doc san OK va tk con 0 vi the + 0 lenh + 0 algo + so c3 0 leg/cum chua giai quyet (C3_UNRESOLVED=0)
#   Gioi han (TOCTOU): kiem 1 lan TRUOC script goc; script goc khong co diem chen truoc buoc stop => owner chi swap khi
#   KILLSW HOURLY open=0 va dong [GATE] vua in n_pass=0 (xem DEV_NET1.md). Script goc van an toan voi vi the mo.
net1_flat_ok() {
  local a=$1 v
  v() { echo "$a" | sed -n "s/^$1=//p" | head -1; }
  echo "$a" | grep -qx END_API || return 1
  echo "$a" | grep -q '^ERR=' && return 1
  [ "$(v API_OK)" = 1 ] && [ "$(v POS_TOTAL)" = 0 ] && [ "$(v ORD_TOTAL)" = 0 ] && [ "$(v ALGO_TOTAL)" = 0 ] \
    && [ "$(v C3_UNRESOLVED | cut -d' ' -f1)" = 0 ]
}
[ "${NET1_LIB_ONLY:-0}" = 1 ] && return 0 2>/dev/null

[[ "$NET1_MD5" =~ ^[0-9a-f]{32}$ ]] || { echo "TU CHOI: NET1_MD5 chua dien (chay build_net1_jar.sh truoc)"; exit 1; }
case "$MODE" in swap|rollback) ;; *) echo "MODE phai la swap | rollback"; exit 1 ;; esac
if [ "$MODE" = swap ]; then
  . "$OPS/golive_lib.sh"
  API=$(gl_api242 scope) || { echo "TU CHOI: ssh 242 loi (doc san)"; exit 1; }
  echo "$API" | grep -E '^(API_OK|POS_TOTAL|POS_LIST|ORD_TOTAL|ALGO_TOTAL|C3_UNRESOLVED|ERR)' | sed 's/^/   san tk con: /'
  net1_flat_ok "$API" || { echo "TU CHOI: tk con KHONG phang (vi the / lenh / algo / C3_UNRESOLVED != 0 hoac doc loi) - cho phang roi chay lai"; exit 1; }
  echo "OK tk con phang (0 vi the, 0 lenh, 0 algo)"
fi
exec env SJ_OLD_MD5=$HFKS_MD5 SJ_NEW_MD5=$NET1_MD5 SJ_OLD_JAR=$HFKS_JAR SJ_NEW_JAR=$NET1_JAR MODE=$MODE \
  bash "$OPS/golive_swap_jar.sh"
