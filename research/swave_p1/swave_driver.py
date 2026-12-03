#!/usr/bin/env python3
"""SMALL_WAVE P1 driver Kaggle (PREREG_SMALL_WAVE_1203 + ERRATA1 + ERRATA2 @ vz_e1_wt d751142a).

Kernel = run.py GOC cua run nen tsx-x14-<seed> (~/kaggle_sim/tsx-x14-<seed>/, sinh boi tsx_driver/burst_cooldown_driver,
jar sim-jar-tsx cc0f9d11 = code a8690d46) + DUNG 3 thay doi:
  (1) CFG: tag moi, jar_ds=sim-jar-swave-p1, code_sha moi, overrides THEM khoa SIM_SW_* cua arm (OFF: khong them gi);
  (2) overlay ho5 (ho5_k2.patch + ho5_k3.fpatch, sha ghim): snapshot mapper + funding thay Aerospike Oracle 3222 (cong dong
      tu 2026-11-11) — y nhu b4_driver; dataset_sources them ho5-a3-mapper-snap, ho5-a3-funding-snap;
  (3) dataset jar sim-jar-tsx -> sim-jar-swave-p1 (PRIVATE; sim.jar + prof_r4_kg0_k16_f015_g155.properties md5 trung ban tsx);
  (4) X14FUND: bundle sim-x1-2021-bundle bi tao lai RUT GON 2026-11-27 (README_REDUCED: THIEU funding.bin md5 8e57d900)
      => kernel dung lai funding.bin byte-faithful bang s3_funding.py (md5 94a0e83f, ban nhung r1-a3) tu 16 bins bundle
      + 2 bins 2021 (dataset s3-moc-2021bins) + market.bin bundle; KIEM md5 == manifest md5_funding truoc khi chay sim
      (kiem tren Oracle 03/12: md5 8e57d900, binsSha256 407e2aba trung manifest). manifest/market/pred GIU NGUYEN.
Arm: OFF (khong khoa moi) | VA (SIM_SW_ADMIT=1) | VB (SIM_SW_FIRST_ONLY=1) | VAB (ca hai).

Usage (cwd bat ky; export PATH=$HOME/.local/bin:$PATH):
  jards                      tao dataset PRIVATE sim-jar-swave-p1 (1 lan; tu choi neu da co)
  dry ARM SEED [--smoke]     sinh kernel vao kern/<slug>/ + kiem (khong goi mang)
  push ARM SEED [--smoke]    push 1 kernel (OFF a1 = PARITY; --smoke VA/VB a1 = SMOKE); <= 3 kernel swp1 dang chay
  fetch TAG                  tai CHON LOC (result.json, printDone.csv, sim.out.gz, prof_run.properties, log) -> ~/kaggle_sim/out/<tag>
  parity                     so printDone swp1-off-a1 vs tsx-x14-a1 (md5 + so dong) -> state/PARITY_OK_A1.json | PARITY_FAIL_A1.json
  smoke TAG                  kiem ky thuat smoke (chi so dem, KHONG PnL)
  [ERRATA3] --jar A|B: VA=A (480c9ea0), VB/VAB=B (sim-jar-swave-p1b, jards --jar B --code <sha>); tag jar B = swp1b-*.
  grid [--max-running 3] [--go]  luoi 24 run (VA/VB/VAB x 8 seed). CAN state/PARITY_OK_A1.json + state/A1_CODE_PASS.json
                             (MASTER ghi sau audit A1). Khong --go => chi in ke hoach. --go: tai o COMPLETE roi push
                             toi da 3 kernel dang chay; goi lai (vd moi 30-45') toi khi 24/24 fetched.
  status                     bang trang thai kernel swp1
Exit: 0 ok | 2 tham so/cau hinh | 3 parity lech | 4 het slot | 5 bi chan (guard) | 6 smoke FAIL | 7 kernel loi.
"""
import argparse
import ast
import gzip
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout)
log = logging.getLogger("swp1")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/ubuntu/src/BinanceFuturesJava"
W = os.environ.get("SWP1_HOME", "/home/ubuntu/claude_master/w3/swave_p1")
STATE = os.path.join(W, "state")
KERN = os.path.join(W, "kern")
DS_DIR = os.path.join(W, "ds_sim-jar-swave-p1")
JAR_SRC = "/home/ubuntu/src_wt_swave/target/binance-java-sdk-1.2.4.jar"
JAR_DS = "sim-jar-swave-p1"
OLD_JAR_DS = "sim-jar-tsx"
OLD_JAR_SHA = "cc0f9d11ef6b865e9070e79b3111f6786ca7008a8c4a3a28571f54322e1b1dfe"
JAR_SHA = "4aa1f8ad838e49fc34c60c8eafc55dee8b08424d43efa590f8900eeec014d5f9"   # ~/src_wt_swave @ 265458b6
CODE_SHA = "265458b6"
JAR_MD5_A = "480c9ea0c9c3c1c58ea33ec1e9cbf8b9"
# ERRATA3 (94cebdb3): o VA chay jar A (480c9ea0, A1_CODE PASS); OFF-B / VB / VAB chay jar B (sua V-B blocked_held),
# dataset RIENG sim-jar-swave-p1b (khong ghi de jar A dang dung). Thong tin jar B doc tu state/jar_ds_b.json (lenh jards --jar B).
JARS = {"A": dict(ds="sim-jar-swave-p1", state="jar_ds.json", parity="PARITY_OK_A1.json", prefix="swp1-"),
        "B": dict(ds="sim-jar-swave-p1b", state="jar_ds_b.json", parity="PARITY_OK_A1_B.json", prefix="swp1b-")}
ARM_JAR = {"VA": "A", "VB": "B", "VAB": "B"}
PROF_SRC = "/home/ubuntu/claude_master/tsx/ds_sim-jar-tsx/prof_r4_kg0_k16_f015_g155.properties"
SEEDS = ("a1", "s7", "s13", "s21", "s99", "s123", "s777", "s2024")
BASE = "tsx-x14-%s"
ARMS = {"OFF": {}, "VA": {"SIM_SW_ADMIT": "1"}, "VB": {"SIM_SW_FIRST_ONLY": "1"},
        "VAB": {"SIM_SW_ADMIT": "1", "SIM_SW_FIRST_ONLY": "1"}}
GRID_ARMS = ("VA", "VB", "VAB")
MAX_RUNNING = 3
CUT = "20240701"          # DEV: start < 2024-07-01 +07 (dem smoke chi phan DEV)

HO5_DIR = "/home/ubuntu/claude_master/w3/ho5"
HO5_FILE_SHA = {"ho5_k2.py": "e13a449b5bf3c93c915a1efd70a8a2811c900b856fb02b11e86984ffafc94841",
                "ho5_k3.py": "5539c193da422266c4f36aac3fbb5dd01fab955232ee8cf93785cf132d96e3be"}
SNAP_DS, FSNAP_DS = "ho5-a3-mapper-snap", "ho5-a3-funding-snap"
HO5_CFG = {"want_snap_sha": "5c436e65a1314118ba9e19e79185f9f22e11d1d76e3f8bf1ebf898d782de665d",
           "want_ovl_sha": "6143fa754a1f595ed1c4810289ed4882d7f8e17d1ea3ce01854ea2c2d347a96b",
           "want_fsnap_sha": "fb024c404c840a786742bacb3e6b46075ed8c057db9a425ac8550b62aff8491c",
           "want_fovl_sha": "207e7c60388dca1f48cfd578c97c50eaec311c6c49e0a92581a948c89a39f300"}
OVERLAY_MARKERS = ('LOG.info("HO5 mapper snapshot OK', 'LOG.info("HO5 funding snapshot OK',
                   '"-cp", HO5_FOVL + ":" + HO5_OVL + ":" + jar,', '"SYMBOL_MAPPER_SNAPSHOT": HO5_SNAP,',
                   '"FUNDING_SNAPSHOT": HO5_FSNAP,')
OVERLAY_GONE = ("import socket as _socket\n", 'LOG.info("PREFLIGHT mapper host %s:%s TCP OK"')
MOC21_DS = "s3-moc-2021bins"
X14F_S3 = os.path.join(W, "x14fund", "s3_funding.py")
X14F_S3_MD5 = "94a0e83fdcd190dfbfc2a70fb133dc98"
X14F_WANT_MD5 = "8e57d900d5c54c744bfcaf5c9b27fc93"
X14F_ANCHOR = "PREDWF = os.path.dirname(_cand[0])\n"
X14F_RES_ANCHOR = 'res["ho5_funding"] = HO5_FUND\n'
X14F_CFG_KEYS = ("x14fund_moc21_ds", "x14fund_want_md5", "x14fund_s3_md5")
X14F_BLOCK = '''# [SWAVE_P1 X14FUND 2026-12-03] bundle RUT GON (2026-11-27) khong con funding.bin => dung lai byte-faithful bang
#   s3_funding.py tu 16 bins bundle + 2 bins 2021 (moc21) + market.bin bundle; md5 PHAI == manifest md5_funding.
import atexit as _x14ax
import base64 as _x14b64
import hashlib as _x14h
_X14 = {}
def _x14_clean():
    for _p in (os.path.join(WORK, "x14_ds"), os.path.join(WORK, "x14_bins"), os.path.join(WORK, "x14_helpers")):
        shutil.rmtree(_p, ignore_errors=True)
_x14ax.register(_x14_clean)
_x14src = _x14b64.b64decode(X14_S3_B64)
if _x14h.md5(_x14src).hexdigest() != CFG["x14fund_s3_md5"]:
    LOG.error("X14FUND_FAIL md5 s3_funding.py nhung sai")
    sys.exit(7)
_XH = os.path.join(WORK, "x14_helpers")
os.makedirs(_XH, exist_ok=True)
with open(os.path.join(_XH, "s3_funding.py"), "wb") as _f:
    _f.write(_x14src)
_xb = sorted(glob.glob(PREDWF + "/predict_wf_*.bin"))
_xm = sorted(c for c in glob.glob(IN + "/**/predict_wf_2021*.bin", recursive=True) if ("/" + CFG["x14fund_moc21_ds"] + "/") in c)
if len(_xb) != 16 or len(_xm) != 2:
    LOG.error("X14FUND_FAIL so bins: bundle=%d (can 16) moc21=%d (can 2)", len(_xb), len(_xm))
    sys.exit(7)
_XB = os.path.join(WORK, "x14_bins")
_XD = os.path.join(WORK, "x14_ds")
os.makedirs(_XB, exist_ok=True)
os.makedirs(_XD, exist_ok=True)
for _p in _xb + _xm:
    os.symlink(_p, os.path.join(_XB, os.path.basename(_p)))
for _nm in ("market.bin", "pred.bin"):
    os.symlink(os.path.join(DS, _nm), os.path.join(_XD, _nm))
shutil.copy(os.path.join(DS, "manifest.txt"), os.path.join(_XD, "manifest.txt"))
_xj = os.path.join(WORK, "x14_funding.json")
_t0 = time.time()
_rc = subprocess.call([sys.executable, os.path.join(_XH, "s3_funding.py"), "--bins", _XB, "--data", DS,
                       "--out", os.path.join(_XD, "funding.bin"), "--json", _xj])
_XF = json.load(open(_xj)) if os.path.exists(_xj) else {}
_mman = [l.split("=", 1)[1].strip() for l in open(os.path.join(DS, "manifest.txt")) if l.startswith("md5_funding=")]
_X14.update(rc=_rc, secs=round(time.time() - _t0, 1), md5=_XF.get("md5_funding"), manifest_md5=_mman,
            bins_sha256=_XF.get("binsSha256"), n_bins=len(_xb) + len(_xm))
LOG.info("X14FUND %s", json.dumps(_X14))
if _rc != 0 or _mman != [CFG["x14fund_want_md5"]] or _XF.get("md5_funding") != CFG["x14fund_want_md5"]:
    LOG.error("X14FUND_FAIL funding.bin khong trung manifest -> DUNG")
    sys.exit(7)
DS = _XD
'''
FETCH_WANT = ("result.json", "printDone.csv", "sim.out.gz", "sim.out", "full.log", "error.log", "prof_run.properties")
FETCH_MAX = 300 * 1024 * 1024


class Stop(Exception):
    def __init__(self, msg, code=2):
        super().__init__(msg)
        self.code = code


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


_KS = {}


def ks_mod():
    if "ks" not in _KS:
        sys.path.insert(0, REPO)
        sys.path.insert(0, os.path.join(REPO, "research/analysis"))
        import gate_ablation_driver as GA  # noqa: E402  (ghim md5 tools/kaggle_sim.py)
        _KS["ks"] = GA.ks_mod()
    return _KS["ks"]


def ho5_mods():
    if "ho5" not in _KS:
        for fn, want in HO5_FILE_SHA.items():
            got = sha256f(os.path.join(HO5_DIR, fn))
            if got != want:
                raise Stop("%s sha256 %s != ghim" % (fn, got))
        sys.path.insert(0, HO5_DIR)
        lv = logging.getLogger().level
        import ho5_k2 as K2  # noqa: E402
        import ho5_k3 as K3  # noqa: E402
        logging.getLogger().setLevel(lv)
        if (K2.SNAP_SHA, K2.OVL_SHA, K3.FOVL_SHA) != (HO5_CFG["want_snap_sha"], HO5_CFG["want_ovl_sha"],
                                                      HO5_CFG["want_fovl_sha"]):
            raise Stop("ho5 sha snapshot/overlay khac ghim")
        _KS["ho5"] = (K2, K3)
    return _KS["ho5"]


def overlay_patch(code):
    K2, K3 = ho5_mods()
    return K3.fpatch(K2.patch(code))


def x14fund_patch(code):
    """Chen khoi dung lai funding.bin (X14F_BLOCK) ngay sau PREDWF; s3_funding.py nhung base64 (md5 ghim)."""
    import base64
    b = open(X14F_S3, "rb").read()
    if hashlib.md5(b).hexdigest() != X14F_S3_MD5:
        raise Stop("s3_funding.py md5 khac ghim")
    if code.count(X14F_ANCHOR) != 1 or code.count(X14F_RES_ANCHOR) != 1:
        raise Stop("anchor X14FUND khong duy nhat")
    blk = "X14_S3_B64 = %r\n" % base64.b64encode(b).decode() + X14F_BLOCK
    code = code.replace(X14F_ANCHOR, X14F_ANCHOR + blk)
    return code.replace(X14F_RES_ANCHOR, X14F_RES_ANCHOR + 'res["x14fund"] = _X14\n')


def jar_of(arm, jar=None):
    j = jar or ARM_JAR.get(arm) or "A"
    if j not in JARS:
        raise Stop("jar %r khong hop le" % j)
    if arm in ARM_JAR and jar and jar != ARM_JAR[arm]:
        raise Stop("arm %s phai dung jar %s (ERRATA3)" % (arm, ARM_JAR[arm]))
    return j


def jar_info(j):
    """{ds, sha, md5, code} cua jar set j tu state/<jar_ds*.json> (A con kiem them hang so ghim)."""
    p = os.path.join(STATE, JARS[j]["state"])
    if not os.path.exists(p):
        raise Stop("chua tao dataset jar %s (lenh jards --jar %s)" % (JARS[j]["ds"], j), 5)
    d = json.load(open(p))
    if d.get("ds", "").split("/")[-1] != JARS[j]["ds"]:
        raise Stop("state %s ds khac %s" % (p, JARS[j]["ds"]), 5)
    if j == "A" and (d.get("jar_sha256") != JAR_SHA or d.get("jar_md5") != JAR_MD5_A):
        raise Stop("jar A khac ghim", 5)
    return dict(ds=JARS[j]["ds"], sha=d["jar_sha256"], md5=d["jar_md5"], code=d["code_sha"])


def a1_allowed(arm, j):
    """O luoi arm duoc phep <=> co state/A1_CODE_PASS*.json liet ke arm trong "cells" VA jar_md5 == md5 jar cua arm."""
    md5 = jar_info(j)["md5"]
    for fn in sorted(os.listdir(STATE)):
        if fn.startswith("A1_CODE_PASS") and fn.endswith(".json"):
            try:
                d = json.load(open(os.path.join(STATE, fn)))
            except ValueError:
                continue
            if arm in (d.get("cells") or []) and d.get("jar_md5") == md5:
                return fn
    return None


def tag_of(arm, seed, smoke=False, jar=None):
    j = jar_of(arm, jar)
    if arm not in ARMS:
        raise Stop("arm %r khong hop le %s" % (arm, list(ARMS)))
    if seed not in SEEDS:
        raise Stop("seed %r khong hop le %s" % (seed, SEEDS))
    if smoke and arm not in ("VA", "VB"):
        raise Stop("smoke chi VA/VB")
    return JARS[j]["prefix"] + ("smk-" if smoke else "") + arm.lower() + "-" + seed


RX_CFG = re.compile(r"^CFG = json\.loads\((.+)\)$", re.M)


def base_kernel(seed):
    ks = ks_mod()
    d = os.path.join(ks.WORKDIR, ks.slug(BASE % seed))
    code = open(os.path.join(d, "run.py")).read()
    md = json.load(open(os.path.join(d, "kernel-metadata.json")))
    m = RX_CFG.findall(code)
    if len(m) != 1:
        raise Stop("run.py nen %s: %d dong CFG" % (seed, len(m)))
    cfg = json.loads(ast.literal_eval(m[0]))
    if cfg.get("tag") != BASE % seed or cfg.get("jar_ds") != OLD_JAR_DS or cfg.get("code_sha") != "a8690d46":
        raise Stop("CFG nen %s khong phai tsx-x14 / sim-jar-tsx / a8690d46: %s" % (seed, {k: cfg.get(k) for k in
                                                                                            ("tag", "jar_ds", "code_sha")}))
    rj = json.load(open(os.path.join(ks.OUTDIR, ks.slug(BASE % seed), "result.json")))
    if rj.get("jar_sha256") != OLD_JAR_SHA or rj.get("overrides") != cfg["overrides"]:
        raise Stop("result.json nen %s khong khop CFG/jar" % seed)
    return code, md, cfg


def build(arm, seed, smoke=False, write=True, jar=None):
    ks = ks_mod()
    j = jar_of(arm, jar)
    ji = jar_info(j)
    tag = tag_of(arm, seed, smoke, j)
    code0, md0, cfg0 = base_kernel(seed)
    add = ARMS[arm]
    clash = set(add) & set(cfg0["overrides"])
    if clash:
        raise Stop("khoa moi da co trong overrides nen: %s" % sorted(clash))
    cfg = dict(cfg0)
    cfg["tag"] = tag
    cfg["jar_ds"] = ji["ds"]
    cfg["code_sha"] = ji["code"]
    ov = dict(cfg0["overrides"])
    ov.update(add)
    cfg["overrides"] = ov
    cfg.update(HO5_CFG)
    cfg.update(x14fund_moc21_ds=MOC21_DS, x14fund_want_md5=X14F_WANT_MD5, x14fund_s3_md5=X14F_S3_MD5)
    line0 = "CFG = json.loads(%s)" % RX_CFG.findall(code0)[0]
    line1 = "CFG = json.loads(%s)" % repr(json.dumps(cfg))
    if code0.count(line0) != 1:
        raise Stop("dong CFG khong duy nhat")
    code = x14fund_patch(overlay_patch(code0.replace(line0, line1)))
    ref = ks.kernel_ref(tag)
    md = dict(md0)
    md["id"] = ref
    md["title"] = ref.split("/")[1]
    dss = list(md0["dataset_sources"])
    old = ks.USER + "/" + OLD_JAR_DS
    if dss.count(old) != 1:
        raise Stop("dataset_sources nen khong co dung 1 %s" % old)
    dss[dss.index(old)] = ks.USER + "/" + ji["ds"]
    dss += [ks.USER + "/" + SNAP_DS, ks.USER + "/" + FSNAP_DS, ks.USER + "/" + MOC21_DS]
    md["dataset_sources"] = dss
    check(tag, code0, code, cfg0, cfg, md0, md, add)
    folder = os.path.join(KERN, ks.slug(tag))
    if write:
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "run.py"), "w") as f:
            f.write(code)
        with open(os.path.join(folder, "kernel-metadata.json"), "w") as f:
            json.dump(md, f, indent=1)
        for fn in os.listdir(folder):
            if any(x in fn.lower() for x in ("env", "key", "privateconfig", "kaggle.json")):
                raise Stop("file cam trong kernel folder: %s" % fn)
    return dict(tag=tag, ref=ref, folder=folder, cfg=cfg, md=md, code=code, arm=arm, seed=seed, smoke=smoke, jar=j, ji=ji)


def check(tag, code0, code, cfg0, cfg, md0, md, add):
    err = []
    rest0 = {k: v for k, v in cfg0.items() if k not in ("tag", "jar_ds", "code_sha", "overrides")}
    rest1 = {k: v for k, v in cfg.items() if k not in ("tag", "jar_ds", "code_sha", "overrides") and k not in HO5_CFG
             and k not in X14F_CFG_KEYS}
    if rest0 != rest1:
        err.append("cfg ngoai tag/jar_ds/code_sha/overrides/want_* khac nen")
    if {k: v for k, v in cfg["overrides"].items() if k not in add} != cfg0["overrides"]:
        err.append("overrides nen bi doi")
    if any(k.startswith("SIM_SW_") for k in cfg0["overrides"]):
        err.append("nen da co SIM_SW_*")
    for m in OVERLAY_MARKERS:
        if code.count(m) != 1:
            err.append("thieu dau overlay %r" % m)
    for m in OVERLAY_GONE:
        if m in code:
            err.append("con PREFLIGHT TCP 3222: %r" % m)
    for m in ("X14FUND_FAIL funding.bin", "DS = _XD\n", 'res["x14fund"] = _X14\n'):
        if code.count(m) != 1:
            err.append("thieu dau X14FUND %r" % m)
    m0 = {k: v for k, v in md0.items() if k not in ("id", "title", "dataset_sources")}
    m1 = {k: v for k, v in md.items() if k not in ("id", "title", "dataset_sources")}
    if m0 != m1:
        err.append("kernel-metadata khac nen ngoai id/title/dataset_sources")
    if md.get("is_private") is not True:
        err.append("kernel khong private")
    if any(re.search(r"(2026|26$|-l26|data26)", d.split("/")[-1]) for d in md["dataset_sources"]):
        err.append("dataset 2026 trong nguon")
    if err:
        raise Stop("check %s: %s" % (tag, "; ".join(err)))
    log.info("CHECK_OK %s add=%s datasets=%d", tag, json.dumps(add, sort_keys=True), len(md["dataset_sources"]))


# ---------------- guard ----------------
GUARD = ("swave_driver.py", "score_p1.py")


def git_guard():
    top = subprocess.check_output(["git", "-C", HERE, "rev-parse", "--show-toplevel"], text=True).strip()
    head = subprocess.check_output(["git", "-C", top, "rev-parse", "HEAD"], text=True).strip()
    rel = [os.path.relpath(os.path.join(HERE, f), top) for f in GUARD]
    por = subprocess.check_output(["git", "-C", top, "status", "--porcelain", "--"] + rel, text=True)
    if por.strip():
        raise Stop("driver/score chua commit -> CAM push:\n" + por, 5)
    return {"git_head": head, "driver_sha256": sha256f(os.path.join(HERE, "swave_driver.py"))}


def marker_path(tag):
    return os.path.join(STATE, "pushed", tag + ".json")


def marker(tag):
    p = marker_path(tag)
    return json.load(open(p)) if os.path.exists(p) else None


def save_marker(tag, j):
    os.makedirs(os.path.dirname(marker_path(tag)), exist_ok=True)
    with open(marker_path(tag), "w") as f:
        json.dump(j, f, indent=1)


def running_tags():
    ks = ks_mod()
    out = []
    d = os.path.join(STATE, "pushed")
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        m = json.load(open(os.path.join(d, fn)))
        if m.get("ts_fetch") or m.get("error"):
            continue
        try:
            st = ks._status(m["ref"])
        except Exception as e:  # noqa: BLE001
            st = "STATUS_ERR %s" % e
        if st not in ("COMPLETE", "ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED"):
            out.append((m["tag"], st))
    return out


def jar_ds_ok():
    p = os.path.join(STATE, "jar_ds.json")
    if not os.path.exists(p):
        raise Stop("chua tao dataset %s (lenh jards)" % JAR_DS, 5)
    j = json.load(open(p))
    if j.get("jar_sha256") != JAR_SHA:
        raise Stop("jar dataset sha %s != ghim %s" % (j.get("jar_sha256"), JAR_SHA), 5)
    return j


def push(arm, seed, smoke=False, repush=False, jar=None):
    ks = ks_mod()
    b = build(arm, seed, smoke, jar=jar)
    grid_cell = (arm != "OFF") and not smoke
    if grid_cell:
        if not os.path.exists(os.path.join(STATE, JARS[b["jar"]]["parity"])):
            raise Stop("o luoi %s can state/%s" % (b["tag"], JARS[b["jar"]]["parity"]), 5)
        if not a1_allowed(arm, b["jar"]):
            raise Stop("o luoi %s: khong co A1_CODE_PASS*.json cho arm %s + jar md5 %s" % (b["tag"], arm, b["ji"]["md5"]), 5)
    if marker(b["tag"]) and not repush:
        raise Stop("%s da push" % b["tag"], 5)
    g = git_guard()
    run = running_tags()
    if len(run) >= MAX_RUNNING:
        raise Stop("da co %d kernel swp1 dang chay %s" % (len(run), run), 4)
    free = ks.free_slots()
    log.info("free_slots=%d running_swp1=%s", free, run)
    if free <= 0:
        raise Stop("FREE=0", 4)
    r = ks._api().kernels_push(b["folder"])
    log.info("PUSHED %s -> %s", b["ref"], getattr(r, "url", r))
    j = dict(tag=b["tag"], ref=b["ref"], arm=arm, seed=seed, smoke=smoke, ts_push=time.time(),
             overrides_add=ARMS[arm], jar=b["jar"], jar_sha256=b["ji"]["sha"], jar_md5=b["ji"]["md5"],
             code_sha=b["ji"]["code"])
    j.update(g)
    save_marker(b["tag"], j)
    return b["ref"]


# ---------------- fetch ----------------
def select_files(files):
    pick, skip = [], []
    for it in files:
        fn = it.get("fileName") or ""
        base = os.path.basename(fn)
        try:
            nb = int(it.get("totalBytes") or it.get("size") or 0)
        except (TypeError, ValueError):
            nb = 0
        bad = (base not in FETCH_WANT and not base.endswith(".log")) or fn.endswith(".bin") or "funding" in base \
            or ".." in fn.split("/") or fn.startswith("/") or nb > FETCH_MAX
        (skip if bad else pick).append(it)
    return pick, skip


def fetch(tag):
    import requests
    ks = ks_mod()
    m = marker(tag)
    if m is None:
        raise Stop("chua push %s" % tag, 5)
    st = ks._status(m["ref"])
    if st != "COMPLETE":
        log.info("%s status=%s", tag, st)
        if st in ("ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED"):
            m["error"] = st
            save_marker(tag, m)
            raise Stop("kernel %s %s" % (tag, st), 7)
        return None
    dest = os.path.join(ks.OUTDIR, ks.slug(tag))
    if os.path.exists(dest):
        stale = os.path.join(ks.OUTDIR, "_stale", "%s.%d" % (ks.slug(tag), int(time.time())))
        os.makedirs(os.path.dirname(stale), exist_ok=True)
        os.rename(dest, stale)
    api = ks._api()
    owner, kslug = m["ref"].split("/")
    resp = api.process_response(api.kernel_output_with_http_info(owner, kslug))
    pick, skip = select_files(resp.get("files") or [])
    log.info("output: tai %s ; BO %d file", [p["fileName"] for p in pick], len(skip))
    os.makedirs(dest, exist_ok=True)
    for it in pick:
        p = os.path.join(dest, it["fileName"])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        r = requests.get(it["url"], timeout=600)
        r.raise_for_status()
        with open(p, "wb") as f:
            f.write(r.content)
        if p.endswith("sim.out.gz") and not os.path.exists(p[:-3]):
            with gzip.open(p, "rb") as fi, open(p[:-3], "wb") as fo:
                shutil.copyfileobj(fi, fo)
    if resp.get("log"):
        with open(os.path.join(dest, kslug + ".log"), "w") as f:
            f.write(resp["log"])
    rj = os.path.join(dest, "result.json")
    res = json.load(open(rj)) if os.path.exists(rj) else {}
    m.update(ts_fetch=time.time(), ok=res.get("ok"), java_rc=res.get("java_rc"), dest=dest,
             jar_ok=res.get("jar_sha256") == m.get("jar_sha256", JAR_SHA), mapper=res.get("symbol_mapper"),
             ho5_mapper=res.get("ho5_mapper"), ho5_funding=res.get("ho5_funding"))
    save_marker(tag, m)
    log.info("FETCH %s ok=%s jar_ok=%s mapper=%s", tag, res.get("ok"), m["jar_ok"], res.get("symbol_mapper"))
    return dest


def overlay_errs(res):
    e = []
    hm, hf = res.get("ho5_mapper") or {}, res.get("ho5_funding") or {}
    if (hm.get("snap_sha256"), hm.get("overlay_sha256")) != (HO5_CFG["want_snap_sha"], HO5_CFG["want_ovl_sha"]):
        e.append("ho5_mapper sha")
    if (hf.get("snap_sha256"), hf.get("overlay_sha256")) != (HO5_CFG["want_fsnap_sha"], HO5_CFG["want_fovl_sha"]):
        e.append("ho5_funding sha")
    return e


def tech_errs(dest, res, want_sha=JAR_SHA):
    e = overlay_errs(res)
    if res.get("ok") is not True:
        e.append("result.ok != true")
    if res.get("jar_sha256") != want_sha:
        e.append("jar_sha256 != ghim")
    if not isinstance(res.get("symbol_mapper"), int) or res["symbol_mapper"] < 800:
        e.append("mapper < 800")
    if not os.path.exists(os.path.join(dest, "storage", "printDone.csv")):
        e.append("thieu printDone.csv")
    xf = res.get("x14fund") or {}
    if xf.get("md5") != X14F_WANT_MD5 or xf.get("rc") != 0:
        e.append("x14fund md5/rc sai")
    return e


def nlines(p):
    with open(p, "rb") as f:
        return sum(1 for _ in f)


def cmd_parity(jar="A"):
    ks = ks_mod()
    ji = jar_info(jar)
    tag = tag_of("OFF", "a1", jar=jar)
    dest = os.path.join(ks.OUTDIR, ks.slug(tag))
    ref = os.path.join(ks.OUTDIR, ks.slug(BASE % "a1"))
    res = json.load(open(os.path.join(dest, "result.json")))
    errs = tech_errs(dest, res, ji["sha"])
    pa, pb = os.path.join(dest, "storage", "printDone.csv"), os.path.join(ref, "storage", "printDone.csv")
    info = dict(tag=tag, ref=BASE % "a1", md5_new=md5f(pa), md5_ref=md5f(pb), lines_new=nlines(pa), lines_ref=nlines(pb),
                n_trades_new=res.get("n_trades"), jar_sha256=res.get("jar_sha256"), jar_md5=ji["md5"], code_sha=ji["code"],
                tech_errs=errs)
    if info["md5_new"] != info["md5_ref"]:
        a, b = open(pa, "rb").read().splitlines(), open(pb, "rb").read().splitlines()
        first = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        info["first_diff_line"] = first
        log.info("so dong khac (tren min) = %d", sum(1 for x, y in zip(a, b) if x != y))
    ok = not errs and info["md5_new"] == info["md5_ref"] and info["lines_new"] == info["lines_ref"]
    okf = JARS[jar]["parity"]
    failf = okf.replace("PARITY_OK", "PARITY_FAIL")
    for f in (okf, failf):
        p = os.path.join(STATE, f)
        if os.path.exists(p):
            os.remove(p)
    out = os.path.join(STATE, okf if ok else failf)
    with open(out, "w") as f:
        json.dump(info, f, indent=1)
    log.info("PARITY %s %s", "OK" if ok else "FAIL", json.dumps(info))
    if not ok:
        raise Stop("parity lech", 3)


RX_T = re.compile(r"t=(\d{8}) (\d\d:\d\d)")


def cmd_smoke(tag):
    ks = ks_mod()
    m = marker(tag) or {}
    dest = os.path.join(ks.OUTDIR, ks.slug(tag))
    res = json.load(open(os.path.join(dest, "result.json")))
    errs = tech_errs(dest, res, m.get("jar_sha256", JAR_SHA))
    prof = {}
    pp = os.path.join(dest, "prof_run.properties")
    if os.path.exists(pp):
        for ln in open(pp):
            if "=" in ln and not ln.startswith("#"):
                k, v = ln.strip().split("=", 1)
                prof[k] = v
    for k, v in (m.get("overrides_add") or {}).items():
        if prof.get(k) != v:
            errs.append("profile hieu luc %s=%r != %r" % (k, prof.get(k), v))
    so = os.path.join(dest, "logs", "sim.out")
    cnt = dict(bat=0, summary=None, wave_start_dev=0, admit_evt_dev=0, admit_leg_log_dev=0, block_legs_dev=0,
               block_minutes_dev=0, lock_dev=0, unlock_dev=0, swallowed=0)
    bmin = set()
    for ln in open(so, errors="ignore"):
        if "[SWAVE] BAT" in ln:
            cnt["bat"] += 1
        if "[SWAVE] admitOn=" in ln:
            cnt["summary_present"] = True
        if "Nuot exception" in ln:
            cnt["swallowed"] += 1
        mt = RX_T.search(ln)
        dev = bool(mt) and mt.group(1) < CUT
        if "SWAVE_WAVE_START" in ln and dev:
            cnt["wave_start_dev"] += 1
        elif "SWAVE_ADMIT_LEG" in ln:
            mo = re.search(r"tOpen=(\d{8})", ln)
            if mo and mo.group(1) < CUT:
                cnt["admit_leg_log_dev"] += 1
        elif "SWAVE_ADMIT " in ln and dev:
            cnt["admit_evt_dev"] += 1
        elif "SWAVE_BLOCK" in ln and dev:
            cnt["block_legs_dev"] += 1
            bmin.add(mt.group(1) + mt.group(2))
        elif "SWAVE_UNLOCK" in ln and dev:
            cnt["unlock_dev"] += 1
        elif "SWAVE_LOCK" in ln:
            mo = re.search(r"t0=(\d{8})", ln)
            if mo and mo.group(1) < CUT:
                cnt["lock_dev"] += 1
    cnt["block_minutes_dev"] = len(bmin)
    import csv
    nsw, nsw_dev = 0, 0
    with open(os.path.join(dest, "storage", "printDone.csv"), newline="") as f:
        rd = csv.DictReader(f)
        rd.fieldnames = [c.strip() for c in rd.fieldnames]
        for row in rd:
            if (row.get("level") or "").strip() == "SMALLWAVE":
                nsw += 1
                if (row.get("start") or "").strip()[:8] < CUT:
                    nsw_dev += 1
    cnt["smallwave_legs_printdone_dev"] = nsw_dev
    cnt["smallwave_legs_printdone_any"] = nsw > 0
    arm = m.get("arm")
    if cnt["bat"] < 1:
        errs.append("khong thay log [SWAVE] BAT")
    if not cnt.get("summary_present"):
        errs.append("khong thay dong tong ket [SWAVE]")
    if arm == "VA" and nsw_dev <= 0:
        errs.append("VA: 0 chan SMALLWAVE (DEV)")
    if arm == "VB" and cnt["block_minutes_dev"] <= 0:
        errs.append("VB: 0 phut PASS bi khoa (DEV)")
    if arm == "VB" and nsw > 0:
        errs.append("VB co chan SMALLWAVE")
    if arm == "VA" and cnt["block_legs_dev"] > 0:
        errs.append("VA co SWAVE_BLOCK")
    gv = gate_ratio_quarters(so)
    gb = gate_ratio_quarters(os.path.join(ks.OUTDIR, ks.slug(BASE % "a1"), "logs", "sim.out"))
    cnt["gate_pass_total_var"] = sum(v[0] for v in gv.values())
    cnt["gate_pass_total_base"] = sum(v[0] for v in gb.values())
    cnt["gate_pass_quarter_var_vs_base"] = {q: [gv.get(q, (0, 0))[0], gb.get(q, (0, 0))[0]] for q in sorted(set(gv) | set(gb))}
    for ln in open(so, errors="ignore"):
        if "[SWAVE] admitOn=" in ln:
            cnt["swave_summary_run"] = ln[ln.find("admitOn="):].strip()
    out = dict(tag=tag, arm=arm, tech_errs=errs, counts=cnt, ok=not errs)
    with open(os.path.join(STATE, "SMOKE_%s.json" % tag), "w") as f:
        json.dump(out, f, indent=1)
    log.info("SMOKE %s %s", "PASS" if not errs else "FAIL", json.dumps(out))
    if errs:
        raise Stop("smoke fail", 6)


def gate_ratio_quarters(p):
    """dong [GATE-RATIO] cuoi run: {quy: (pass, seen)} (so dem ung vien gate, KHONG PnL)."""
    q = {}
    if not os.path.exists(p):
        return q
    last = None
    for ln in open(p, errors="ignore"):
        if "[GATE-RATIO] GATE-RATIO" in ln:
            last = ln
    for mm in re.finditer(r"(\d{4}Q\d):(\d+)/(\d+)", last or ""):
        q[mm.group(1)] = (int(mm.group(2)), int(mm.group(3)))
    return q


def grid_plan():
    """Chi cac o (arm, seed) duoc A1_CODE_PASS*.json cho phep (arm trong "cells" + jar md5 khop)."""
    out = []
    for a in GRID_ARMS:
        try:
            ok = a1_allowed(a, ARM_JAR[a])
        except Stop:
            ok = None
        if ok:
            out += [(a, s) for s in SEEDS]
        else:
            log.info("GRID arm %s CHUA duoc A1 cho phep (jar %s) -> bo qua", a, ARM_JAR[a])
    return out


def cmd_grid(max_running, go):
    plan = grid_plan()
    if not plan:
        log.info("GRID: khong o nao duoc phep")
        if go:
            raise Stop("grid bi chan", 5)
        return
    for a, s in plan:
        t = tag_of(a, s)
        mk = marker(t)
        log.info("GRID %-4s %-6s %-18s %s", a, s, t, "chua push" if mk is None else
                 ("fetched" if mk.get("ts_fetch") else ("LOI " + str(mk.get("error")) if mk.get("error") else "da push")))
    if not go:
        return
    for a, s in plan:                                  # tai o da COMPLETE (chon loc) truoc khi push tiep
        t = tag_of(a, s)
        mk = marker(t)
        if mk and not mk.get("ts_fetch") and not mk.get("error"):
            try:
                fetch(t)
            except Stop as e:
                log.warning("GRID fetch %s: %s", t, e)
    for a, s in plan:
        t = tag_of(a, s)
        if marker(t):
            continue
        if len(running_tags()) >= max_running:
            log.info("GRID dung: da %d kernel dang chay", max_running)
            return
        push(a, s)


def cmd_status():
    d = os.path.join(STATE, "pushed")
    ks = ks_mod()
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        m = json.load(open(os.path.join(d, fn)))
        st = "fetched" if m.get("ts_fetch") else ks._status(m["ref"])
        log.info("STATUS %-20s %s", m["tag"], st)


def cmd_jards(jar="A", code=None):
    JAR_DS = JARS[jar]["ds"]
    stf = os.path.join(STATE, JARS[jar]["state"])
    if os.path.exists(stf):
        raise Stop("dataset da tao (%s)" % stf, 5)
    got = sha256f(JAR_SRC)
    if jar == "A" and got != JAR_SHA:
        raise Stop("jar build %s != ghim %s" % (got, JAR_SHA))
    if jar == "B":
        if not code:
            raise Stop("jards --jar B can --code <sha commit build jar>")
        head = subprocess.check_output(["git", "-C", os.path.dirname(os.path.dirname(JAR_SRC)), "rev-parse", "--short=8",
                                        "HEAD"], text=True).strip()
        por = subprocess.check_output(["git", "-C", os.path.dirname(os.path.dirname(JAR_SRC)), "status", "--porcelain"],
                                      text=True)
        if head != code or por.strip():
            raise Stop("worktree jar HEAD %s != %s hoac chua sach" % (head, code))
        if got == JAR_SHA:
            raise Stop("jar B trung jar A")
    else:
        code = CODE_SHA
    ks = ks_mod()
    dsd = DS_DIR if jar == "A" else DS_DIR + "b"
    os.makedirs(dsd, exist_ok=True)
    shutil.copy(JAR_SRC, os.path.join(dsd, "sim.jar"))
    shutil.copy(PROF_SRC, os.path.join(dsd, os.path.basename(PROF_SRC)))
    assert md5f(os.path.join(dsd, os.path.basename(PROF_SRC))) == md5f(PROF_SRC)
    with open(os.path.join(dsd, "dataset-metadata.json"), "w") as f:
        json.dump({"title": JAR_DS, "id": ks.USER + "/" + JAR_DS, "licenses": [{"name": "CC0-1.0"}]}, f)
    DS_DIR_USE = dsd
    files = sorted(os.listdir(DS_DIR_USE))
    for fn in files:
        if any(x in fn.lower() for x in ("env", "key", "privateconfig", "kaggle.json", "config.properties")):
            raise Stop("file cam trong dataset: %s" % fn)
    r = ks._api().dataset_create_new(DS_DIR_USE, public=False, quiet=True, dir_mode="skip")
    log.info("dataset %s -> %s files=%s", JAR_DS, getattr(r, "url", r), files)
    st = None
    for _ in range(60):
        try:
            st = str(ks._api().dataset_status(ks.USER + "/" + JAR_DS))
        except Exception as e:  # noqa: BLE001
            st = "err:%s" % e
        log.info("dataset status %s", st)
        if st.lower() == "ready":
            break
        time.sleep(30)
    with open(stf, "w") as f:
        json.dump(dict(ds=ks.USER + "/" + JAR_DS, private=True, jar_sha256=got, jar_md5=md5f(JAR_SRC),
                       code_sha=code, prof_md5=md5f(PROF_SRC), files=files, status=st, ts=time.time()), f, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["jards", "dry", "push", "fetch", "parity", "smoke", "grid", "status"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--repush", action="store_true")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--max-running", type=int, default=MAX_RUNNING)
    ap.add_argument("--jar", default=None, choices=["A", "B"], help="jar set (mac dinh theo arm: VA=A, VB/VAB=B, OFF=A)")
    ap.add_argument("--code", default=None, help="jards --jar B: sha commit (8 ky tu) cua jar")
    a = ap.parse_args(argv)
    os.makedirs(STATE, exist_ok=True)
    try:
        if a.cmd == "jards":
            cmd_jards(a.jar or "A", a.code)
        elif a.cmd == "dry":
            b = build(a.args[0], a.args[1], a.smoke, jar=a.jar)
            log.info("DRY %s folder=%s datasets=%s overrides_add=%s", b["tag"], b["folder"], b["md"]["dataset_sources"],
                     ARMS[a.args[0]])
        elif a.cmd == "push":
            push(a.args[0], a.args[1], a.smoke, a.repush, jar=a.jar)
        elif a.cmd == "fetch":
            fetch(a.args[0])
        elif a.cmd == "parity":
            cmd_parity(a.jar or "A")
        elif a.cmd == "smoke":
            cmd_smoke(a.args[0])
        elif a.cmd == "grid":
            cmd_grid(min(a.max_running, MAX_RUNNING), a.go)
        else:
            cmd_status()
    except Stop as e:
        log.error("DUNG: %s", e)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
