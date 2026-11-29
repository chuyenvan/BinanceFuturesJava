#!/usr/bin/env bash
# build_net1_jar.sh - [HOTFIX-NET1 2026-11-29] jar net1 = jar live hotfix-ks (01cfbb43) + DUY NHAT C3LiveClient.class (commit v1.2/hotfix-net1).
#   Mau: ../hotfix_ks/build_hotfix_jar.sh. KHONG doc / chep file key: moi entry khac cua jar live chep NGUYEN BYTE NEN (patch_jar.py).
#   Dau vao: CLS = target/classes/com/binance/chuyennd/c3live/client/C3LiveClient.class bien dich bang
#     LIVE_IS_SHADOW_HOST=true mvn -o -q compile trong worktree ~/claude_master/w3/c3_net1 (PrivateConfig STUB; CAM package).
#   DEV da kiem: o fd0a2718 (chua sua) C3LiveClient*.class + C3LiveClientConfig*.class bien dich lai GIONG HET byte jar live;
#     sau sua CHI C3LiveClient.class khac (C3LiveClient$Sec.class giong) => thay 1 entry.
#   Chay: ORACLE, DEV hoac owner:  bash build_net1_jar.sh <CLS>   => in NEW md5 (DIEN vao NET1_MD5 cua golive_swap_jar_net1.sh)
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd)
OLD=${OLD:-/home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks}
OLD_MD5=01cfbb4324fb4a10b615dc3c976ddc73
CLS_MD5=${CLS_MD5:-89a07f39ab31c0160dfcf6064c9ee641}   # C3LiveClient.class tu commit 7f5458d0 (kiem lai neu bien dich lai)
NEW=${NEW:-/home/ubuntu/claude_master/v12/jar/binance-java-sdk-1.2.4.jar_v12_r4u3fin2_hotfixks_net1}
E='com/binance/chuyennd/c3live/client/C3LiveClient.class'
[ $# = 1 ] || { echo "dung: bash $0 <C3LiveClient.class>"; exit 1; }
[ "$(md5sum < "$OLD" | cut -c1-32)" = "$OLD_MD5" ] || { echo "jar cu md5 sai"; exit 1; }
[ "$(md5sum < "$1" | cut -c1-32)" = "$CLS_MD5" ] || { echo "C3LiveClient.class md5 khac $CLS_MD5"; exit 1; }
[ ! -e "$NEW" ] || { echo "da co $NEW - khong ghi de"; exit 1; }
umask 077
python3 -I "$H/../hotfix_ks/patch_jar.py" "$OLD" "$NEW" "$E" "$1"
chmod 600 "$NEW"
echo "NEW=$NEW md5=$(md5sum < "$NEW" | cut -c1-32)"
python3 -I "$H/../hotfix_ks/cmp_jar.py" "$OLD" "$NEW"
