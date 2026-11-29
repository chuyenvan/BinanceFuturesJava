#!/usr/bin/env bash
# test_swap_jar_net1.sh - [HOTFIX-NET1] test KHONG ssh, KHONG 242: (1) kiem phang net1_flat_ok tren chuoi API gia;
#   (2) NET1_MD5 placeholder => TU CHOI; (3) MODE sai => TU CHOI; (4) chay lai ../test/test_swap_jar.sh (script goc, 242 GIA) voi
#   SJ_* = cap jar net1 neu dat RUN_BASE=1 (can thu muc tam: RUN_BASE=1 bash test_swap_jar_net1.sh <tmp>).
#   In "TEST PASS n/n" | "TEST FAIL ...".
set -u
H=$(cd "$(dirname "$0")" && pwd); P=0; N=0
ok() { N=$((N+1)); if eval "$2"; then P=$((P+1)); echo "PASS $1"; else echo "FAIL $1"; fi; }
NET1_LIB_ONLY=1 . "$H/golive_swap_jar_net1.sh"
set +o pipefail   # [A1 VUA-S1] wrapper dat pipefail; test dung 'cmd | grep -q' => tat lai
A_FLAT=$'API_OK=1\nC3_UNRESOLVED=0 \nPOS_TOTAL=0\nORD_TOTAL=0\nALGO_TOTAL=0\nEND_API'
ok "phang => OK" "net1_flat_ok \"\$A_FLAT\""
ok "1 vi the => TU CHOI" "! net1_flat_ok \"\${A_FLAT/POS_TOTAL=0/POS_TOTAL=1}\""
ok "1 lenh => TU CHOI" "! net1_flat_ok \"\${A_FLAT/ORD_TOTAL=0/ORD_TOTAL=1}\""
ok "1 algo => TU CHOI" "! net1_flat_ok \"\${A_FLAT/ALGO_TOTAL=0/ALGO_TOTAL=2}\""
ok "thieu END_API => TU CHOI" "! net1_flat_ok \"\${A_FLAT%END_API}\""
ok "ERR => TU CHOI" "! net1_flat_ok \"ERR=ssh_api\"\$'\n'\"\$A_FLAT\""
ok "C3_UNRESOLVED=1 => TU CHOI" "! net1_flat_ok \"\${A_FLAT/C3_UNRESOLVED=0 /C3_UNRESOLVED=1 BTCUSDT}\""
ok "thieu C3_UNRESOLVED => TU CHOI" "! net1_flat_ok \"\${A_FLAT/C3_UNRESOLVED=0 /X=0}\""
ok "API_OK=0 => TU CHOI" "! net1_flat_ok \"\${A_FLAT/API_OK=1/API_OK=0}\""
ok "NET1_MD5 khong hop le => exit 1 (truoc moi ssh)" "NET1_MD5=CHUA_DIEN bash $H/golive_swap_jar_net1.sh 2>&1 | grep -q 'NET1_MD5 chua dien'"
ok "MODE sai => exit 1" "NET1_MD5=0123456789abcdef0123456789abcdef MODE=xx bash $H/golive_swap_jar_net1.sh 2>&1 | grep -q 'MODE phai'"
if [ "${RUN_BASE:-0}" = 1 ]; then
  ok "script goc test_swap_jar.sh PASS" "bash $H/../test/test_swap_jar.sh ${1:?thu_muc_tam} 2>&1 | tail -n 1 | grep -q 'TEST PASS'"
fi
[ "$P" = "$N" ] && echo "TEST PASS $P/$N" || echo "TEST FAIL $P/$N"
