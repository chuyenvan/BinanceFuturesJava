"""SW_ENTRY_P0 - hang so + duong dan dung chung. Theo PREREG_SW_ENTRY_P0_1205.md (80b9f12d, sha256 e07ce322).
CHI DEV: chan start < 2024-07-01 00:00 +07 (= 2024-06-30 17:00 UTC). Khong doc gia >= C."""
import os
import hashlib

REPO = "/home/ubuntu/claude_master/vz_e1_wt"
CODE = REPO + "/research/sw_entry_p0"
OUT = REPO + "/docs/result/sw_entry_p0"
WORK = "/home/ubuntu/claude_master/w3/sw_entry_p0"
OHLC = WORK + "/ohlc"
FUND = WORK + "/funding"
PREREG = REPO + "/docs/prereg/PREREG_SW_ENTRY_P0_1205.md"
PREREG_SHA = "e07ce322ce7106a716476561cc5d4bba1cf04bca948185895d4b01129fcb7604"
ENGINE_DIR = "/home/ubuntu/claude_master/w3/opt/b/code"
SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
M = 60000
H = 3600000
DAY = 86400000
TZ = 7 * H
CUT = 1719766800000          # 2024-06-30 17:00 UTC = 2024-07-01 00:00 +07 (C)
WIN = 22 * DAY               # cua so engine nhu SW0
E1_MAX = 120                 # phut
E2_MAX = 240                 # phut
S_SIZE = 0.25
F_LEG0 = 0.0225
CELLS = [(e, x) for e in ("E0", "E1", "E2") for x in ("X0", "X1", "X2")]
TS_H = {"X0": 168, "X1": 48, "X2": 24}
DISK_MIN_GB = 7.0
TMP_MAX_GB = 2.5


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def disk_free_gb(path="/home/ubuntu"):
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize / 2 ** 30


def du_gb(path):
    tot = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                tot += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return tot / 2 ** 30


def guard(log):
    f = disk_free_gb()
    u = du_gb(WORK) if os.path.isdir(WORK) else 0.0
    log.info("GUARD df=%.2f GB, tmp cua toi=%.2f GB", f, u)
    if f < DISK_MIN_GB:
        log.error("df < %.1f GB -> DUNG", DISK_MIN_GB)
        raise SystemExit(4)
    if u > TMP_MAX_GB:
        log.error("file tam > %.1f GB -> DUNG", TMP_MAX_GB)
        raise SystemExit(5)
