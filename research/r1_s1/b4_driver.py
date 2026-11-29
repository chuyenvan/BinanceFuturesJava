#!/usr/bin/env python3
"""B4 driver Kaggle (xac nhan T15G2 / D10J bang sim Java toan he) - BAN SAO f2b_driver.py, sua toi thieu.
Prereg: docs/prereg/PREREG_B4_1129.md (commit 609921f4, sha256 ghim PREREG_SHA256) muc 1 (4 o x seed A1, S7),
muc 2 (tieu chi DAT / DAT-MANH), muc 3 (mo ta), muc 4 (smoke -> parity -> luoi). Tag / kernel: b4-<o>-<seed>,
smoke b4-smk-<o>-<seed>; STATE_DIR rieng ($B4_STATE_DIR, mac dinh /home/ubuntu/kaggle_sim/b4_state).
SCALE (DCA_GRID_SCALE) cua o D10J / T15G2D10J: tham so --dca-scale 7.5|9.375 BAT BUOC khi tao o; push o luoi / grid
CHI khi co <STATE_DIR>/scale_decision.json {"dca_scale": "7.5"|"9.375"} (MASTER/RUN ghi sau khi doc log smoke)
trung --dca-scale. Smoke (T15G2D10J A1) khong can scale_decision. Phan duoi la mo ta cua ban F2B (giu nguyen
co che; ten tag / file trang thai / score doi sang b4 / B4_SCORE).
Ban goc F2B: docs/prereg/PREREG_FAMILY2B.md (commit 5f917679).
File MOI, import r1_a3_driver (KHONG sua ban cu). Chi doi CAU HINH: overrides profile + extra_env.

Usage (seed chi A1 | S7; cwd bat ky):
  list                         bang 25 cau hinh (overrides them / bo / extra_env)
  dry <cell> <seed>            in cfg day du + kernel-metadata (KHONG goi mang, KHONG ghi file)
  smoke <cell> <seed>          push 1 kernel smoke (tag b4-smk-<cell>-<seed>), khong can PARITY_OK
  fetch <cell> <seed> [--smoke]  keo output (xoa-tuong-minh ban cu: chuyen sang out/_stale) + tom tat;
                               --smoke: kiem dau hieu muc 9 (+ A1 N1/N2), FAIL -> exit 6
  parity <seed> [--wait]       cell NEN (tag b4-nen-<seed>). MOT buoc moi lan goi (mac dinh KHONG cho):
                               chua push -> push; dang chay -> bao; COMPLETE -> chuyen out cu sang _stale, fetch MOI,
                               so md5 printDone voi r1-a3-<seed> -> PARITY_OK_<seed>.json | lech exit 3; loi -> exit 7
  push <cell> <seed>           1 o luoi; can PARITY_OK hop le (bam lai md5 printDone tren dia); free_slots() truoc
  grid [--max-slots N]         MOT vong: fetch o COMPLETE, push o chua push (thu tu bang prereg; dung khi FREE=0 hoac
                               so kernel f2b dang chay >= N), in bang 48 o roi THOAT. Kernel loi: ghi nhan, KHONG push lai.
  status                       in bang 48 o + parity/smoke (khong push, khong fetch)
  score [--out DIR]            cham muc 5 prereg tu output DA fetch (KHONG goi mang): CAGR / maxDD (equity cuoi ngay b+unP
                               trong sim.out) / Calmar / so lenh / PnL 2022-2025 / ly do thoat; ghi B4_SCORE.md + .json
A1 V3: parity_ok kiem overlay_result_errs tren dia (N1); fetch tung o luoi kiem overlay sha + dong cam + JAR + mapper (N2),
khong dat -> LOI; ghi so lenh tren symbol funding chi-co-trong-v3 vao marker o (N2b).
OVERLAY: moi cau hinh (NEN, smoke, 24 o) chay qua patch ho5_k2+ho5_k3 (snapshot symbol mapper + funding_data, khong
ket noi Aerospike Oracle 3222 - cong dong tu 2026-11-11); dataset_sources them ho5-a3-mapper-snap, ho5-a3-funding-snap.
fetch: chi tai log + result.json + printDone.csv + sim.out.gz + full/error.log (khong a3_ds/funding.bin 4.4 GB).
Moi push: tu choi neu b4_driver.py / test_b4_driver.py chua commit / da sua sau commit (git status --porcelain);
ghi git HEAD + sha256 b4_driver.py + sha256 prereg vao pushed/<tag>.json.
Log bang logging (r1_a3_driver da basicConfig stdout); bang cung qua logging.
Exit code: 0 ok | 2 sai tham so / cau hinh | 3 parity lech | 4 het slot | 5 chan (chua parity / da push / chua commit)
           | 6 smoke FAIL | 7 kernel loi.
"""
import argparse
import collections
import csv
import contextlib
import gzip
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import r1_a3_driver as R  # noqa: E402

log = logging.getLogger("b4")

PREREG = "docs/prereg/PREREG_B4_1129.md@609921f4"
PREREG_PATH = os.path.normpath(os.path.join(HERE, "..", "..", "docs", "prereg", "PREREG_B4_1129.md"))
PREREG_SHA256 = "019071101777ba04a0f21ee3f3a1a680049d42466101f8eb54fe952e6fc87a85"
SEEDS = ("A1", "S7")
# tien to md5 printDone run tham chieu r1-a3-<seed> (prereg muc 1) - CHI de doi chieu; md5 DAY DU doc tu result.json
REF_MD5_PREFIX = {"A1": "8986d332", "S7": "083e3de0"}
JAR_DS = "sim-jar-tsx"
JAR_SHA_PREFIX = "cc0f9d11"
SIM_END = "20251231"
SIM_END_MAX = 20251231
NEN = "NEN"
X14_KEYS = ("SIM_LOSER_TS_EXT_HOURS", "SIM_LOSER_TS_EXT_DAYS")
# Khoa duoc them (PREREG_B4 muc 1; ten khoa = Configs.java@a8690d46: 936 / 912-913 / 208-211 / 287): CHI 6 khoa nay.
WL_ADD = frozenset({"SIM_RATE_PROFIT_STOP_MARKET", "SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK", "DCA_GRID_LEVELS",
                    "DCA_GRID_WEIGHTS", "DCA_GRID_SCALE"})
# Khoa r1-a3 duoc DOI GIA TRI (drop + add lai): chi gap trailing.
WL_DROP = frozenset({"SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK"})
WL_ENV = frozenset()
FORBIDDEN = ("DCA_GRID_ENABLED",)
STATE_DIR = os.environ.get("B4_STATE_DIR", "/home/ubuntu/kaggle_sim/b4_state")

# ---- OVERLAY SNAPSHOT (cong Aerospike 3222 Oracle dong tu 2026-11-11, AS3222_CLOSE) ----
# Ap DUNG patch cua ~/claude_master/w3/ho5/ho5_k2.py (mapper) + ho5_k3.py (funding_data) cho MOI cau hinh (NEN, smoke, 24 o).
# Kiem chung 2026-11-19/20: sim-ho5-a3-rep3/rep4-s123 tai lap r1-a3-s123 TRUNG BYTE (md5 printDone a11ce5f9), rep4 = funding v3.
HO5_DIR = "/home/ubuntu/claude_master/w3/ho5"
HO5_FILE_SHA = {"ho5_k2.py": "e13a449b5bf3c93c915a1efd70a8a2811c900b856fb02b11e86984ffafc94841",
                "ho5_k3.py": "5539c193da422266c4f36aac3fbb5dd01fab955232ee8cf93785cf132d96e3be"}
SNAP_DS = "ho5-a3-mapper-snap"
FSNAP_DS = "ho5-a3-funding-snap"
HO5_CFG = {"want_snap_sha": "5c436e65a1314118ba9e19e79185f9f22e11d1d76e3f8bf1ebf898d782de665d",   # mapper_snapshot.tsv
           "want_ovl_sha": "6143fa754a1f595ed1c4810289ed4882d7f8e17d1ea3ce01854ea2c2d347a96b",    # ho5_mapper_overlay.jar
           "want_fsnap_sha": "fb024c404c840a786742bacb3e6b46075ed8c057db9a425ac8550b62aff8491c",  # funding_snapshot.tsvgz.bin v3
           "want_fovl_sha": "207e7c60388dca1f48cfd578c97c50eaec311c6c49e0a92581a948c89a39f300"}   # ho5_funding_overlay.jar
OVERLAY_MARKERS = ('LOG.info("HO5 mapper snapshot OK', 'LOG.info("HO5 funding snapshot OK',
                   '"-cp", HO5_FOVL + ":" + HO5_OVL + ":" + jar,', '"SYMBOL_MAPPER_SNAPSHOT": HO5_SNAP,',
                   '"FUNDING_SNAPSHOT": HO5_FSNAP,', "_ho5_ax.register(_ho5_clean)")
OVERLAY_GONE = ("import socket as _socket\n", 'LOG.info("PREFLIGHT mapper host %s:%s TCP OK"')
_HO5 = {}


def ho5_mods():
    """(K2, K3) - import ho5_k2/ho5_k3 SAU khi kiem sha256 file (ghim). Khong doi file nao."""
    if "k" not in _HO5:
        for fn, want in HO5_FILE_SHA.items():
            got = _sha256f(os.path.join(HO5_DIR, fn))
            if got != want:
                raise F2BError("%s sha256 %s != ghim %s" % (fn, got, want))
        if HO5_DIR not in sys.path:
            sys.path.insert(0, HO5_DIR)
        lv = logging.getLogger().level
        import ho5_k2 as K2  # noqa: E402
        import ho5_k3 as K3  # noqa: E402
        logging.getLogger().setLevel(lv)
        if K2.R is not R:
            raise F2BError("ho5_k2 import r1_a3_driver KHAC ban nay")
        if (K2.SNAP_SHA, K2.OVL_SHA) != (HO5_CFG["want_snap_sha"], HO5_CFG["want_ovl_sha"]):
            raise F2BError("ho5 mapper sha khac ghim")
        if K3.FOVL_SHA != HO5_CFG["want_fovl_sha"]:
            raise F2BError("ho5 funding overlay sha khac ghim")
        if (K2.SNAP_DS, K3.FDS) != (SNAP_DS, FSNAP_DS):
            raise F2BError("ten dataset snapshot khac ghim")
        _HO5["k"] = (K2, K3)
    return _HO5["k"]


def overlay_patch(code):
    """Dung NGUYEN patch ho5: K3.fpatch(K2.patch(code))."""
    K2, K3 = ho5_mods()
    return K3.fpatch(K2.patch(code))


def overlay_dss(dss0, ks):
    """dataset_sources r1-a3 + 2 dataset snapshot, dat TRUOC pred_ds (thu tu nhu ho5_k2.build/ho5_k3)."""
    add = [ks.USER + "/" + SNAP_DS, ks.USER + "/" + FSNAP_DS]
    base = list(dss0)
    i = base.index(ks.USER + "/" + R.A3_DS) + 1
    return base[:i] + add + base[i:]

# ---- BANG DUY NHAT (PREREG_B4 muc 1) ----
SCALE_KEY = "DCA_GRID_SCALE"
SCALE_PH = "<--dca-scale>"     # gia tri that dien khi build (resolve_cell); khong bao gio day ra kernel
SCALES = ("7.5", "9.375")      # 7.5 neu FIX_B2 bat, 9.375 neu tat (PREREG_B4 muc 1)
T15G2_ADD = {"SIM_RATE_PROFIT_STOP_MARKET": "0.15", "SIM_TS_MAX_GAP": "0.02", "SIM_TS_MAX_GAP_WEAK": "0.02"}
T15G2_DROP = ("SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK")
D10J_ADD = {"DCA_GRID_LEVELS": "-0.10,-0.50,-0.75,-0.90", "DCA_GRID_WEIGHTS": "1,1,1,1,1", SCALE_KEY: SCALE_PH}
SINGLE = ("T15G2", "D10J")
COMBO = "T15G2D10J"
SMOKE_CELL = COMBO

Cell = collections.namedtuple("Cell", "add drop env")


def _mk_cells():
    cells = collections.OrderedDict()
    cells["T15G2"] = Cell(dict(T15G2_ADD), T15G2_DROP, {})
    cells["D10J"] = Cell(dict(D10J_ADD), (), {})
    a = dict(T15G2_ADD)
    a.update(D10J_ADD)
    cells[COMBO] = Cell(a, T15G2_DROP, {})
    cells[NEN] = Cell({}, (), {})
    return cells


CELLS = _mk_cells()
assert list(CELLS) == ["T15G2", "D10J", COMBO, NEN], list(CELLS)
for _n, _c in CELLS.items():
    assert set(_c.add) <= WL_ADD and set(_c.env) <= WL_ENV, _n
    assert set(_c.drop) <= WL_DROP and set(_c.drop) <= set(_c.add), _n
    assert not any(k in _c.add for k in FORBIDDEN), _n


def needs_scale(cell):
    return SCALE_KEY in CELLS[cell_ok(cell)].add


def scale_ok(scale):
    if scale is None:
        raise ScaleMissing("o co D10J can --dca-scale %s" % "|".join(SCALES))
    s = str(scale).strip()
    if s not in SCALES:
        raise F2BError("--dca-scale %r khong thuoc %s" % (scale, SCALES))
    return s


def resolve_cell(cell, scale=None):
    """Cell co gia tri that: o co D10J -> DCA_GRID_SCALE = --dca-scale (bat buoc, thuoc SCALES)."""
    c = CELLS[cell_ok(cell)]
    if SCALE_KEY not in c.add:
        return c
    a = dict(c.add)
    a[SCALE_KEY] = scale_ok(scale)
    return Cell(a, tuple(c.drop), dict(c.env))


def scale_file():
    return os.path.join(STATE_DIR, "scale_decision.json")


def scale_decided(scale, why=None):
    """True <=> scale_decision.json ton tai, dca_scale thuoc SCALES VA == scale truyen vao."""
    why = why if why is not None else []
    if scale is None:
        why.append("thieu --dca-scale")
        return False
    s = str(scale).strip()
    if s not in SCALES:
        why.append("--dca-scale %r khong thuoc %s" % (scale, SCALES))
        return False
    p = scale_file()
    if not os.path.exists(p):
        why.append("chua co %s (MASTER/RUN ghi sau khi doc log smoke)" % p)
        return False
    try:
        d = str(_jload(p).get("dca_scale", "")).strip()
    except (OSError, ValueError, AttributeError) as e:
        why.append("scale_decision doc loi: %s" % e)
        return False
    if d not in SCALES:
        why.append("scale_decision dca_scale %r khong thuoc %s" % (d, SCALES))
        return False
    if d != s:
        why.append("--dca-scale %s != scale_decision %s" % (s, d))
        return False
    return True


class F2BError(Exception):
    code = 2

    def __init__(self, msg, errs=None):
        super().__init__(msg)
        self.errs = list(errs or [])


class ParityMissing(F2BError):
    code = 5


class AlreadyPushed(F2BError):
    code = 5


class NoSlot(F2BError):
    code = 4


class ParityMismatch(F2BError):
    code = 3


def seed_ok(seed):
    if seed not in SEEDS:
        raise F2BError("seed %r khong hop le (chi %s)" % (seed, "/".join(SEEDS)))
    return seed


def cell_ok(cell):
    if cell not in CELLS:
        raise F2BError("cell %r khong co trong bang prereg muc 4" % (cell,))
    return cell


def tag_of(cell, seed, smoke=False):
    cell_ok(cell)
    seed_ok(seed)
    if smoke and cell == NEN:
        raise F2BError("smoke khong dung cell NEN")
    name = "nen" if cell == NEN else cell
    return ("b4-smk-" if smoke else "b4-") + name + "-" + seed.lower()


def _jload(p):
    with open(p) as f:
        return json.load(f)


def _read(p):
    with open(p) as f:
        return f.read()


_A3_SHA = {}


def _a3_sha_cached():
    """R.a3_sha() bam 888MB moi lan -> cache trong tien trinh (chi bo nho, khong sua file)."""
    if "v" not in _A3_SHA:
        _A3_SHA["v"] = _orig_a3_sha()
    return _A3_SHA["v"]


_orig_a3_sha = R.a3_sha
R.a3_sha = _a3_sha_cached


@contextlib.contextmanager
def _tmp_workdir(ks):
    """R.build ghi run.py vao ks.WORKDIR/<tag> -> chuyen sang thu muc tam de KHONG dung toi workdir r1-a3-<seed>."""
    old = ks.WORKDIR
    d = tempfile.mkdtemp(prefix="f2b_base_")
    ks.WORKDIR = d
    try:
        yield d
    finally:
        ks.WORKDIR = old
        shutil.rmtree(d, ignore_errors=True)


def base_r1a3(seed):
    """(ks, ref, cfg, md, code) cua r1-a3-<seed> sinh boi R.build (ban goc, khong sua)."""
    seed_ok(seed)
    ks = R.GA.ks_mod()
    with _tmp_workdir(ks):
        _ks, folder, ref, cfg = R.build(seed)
        md = _jload(os.path.join(folder, "kernel-metadata.json"))
        code = _read(os.path.join(folder, "run.py"))
    return ks, ref, cfg, md, code


def build_f2b(seed, cell, smoke=False, write=True, scale=None):
    ks, ref0, cfg0, md0, code0 = base_r1a3(seed)
    c = resolve_cell(cell, scale)
    tag = tag_of(cell, seed, smoke)
    ov = {k: v for k, v in cfg0["overrides"].items() if k not in c.drop}
    clash = set(c.add) & set(ov)
    if clash:
        raise F2BError("key them da co trong OV r1-a3 (prereg gia dinh sai): %s" % sorted(clash))
    ov.update(c.add)
    cfg = dict(cfg0)
    cfg["tag"] = tag
    cfg["overrides"] = ov
    cfg["extra_env"] = dict(c.env)
    cfg.update(HO5_CFG)
    if cfg["sim_end_date"] != SIM_END or int(cfg["sim_end_date"]) > SIM_END_MAX:
        raise F2BError("sim_end_date %r vuot / khac %s" % (cfg["sim_end_date"], SIM_END))
    old_js, new_js = repr(json.dumps(cfg0)), repr(json.dumps(cfg))
    if code0.count(old_js) != 1:
        raise F2BError("run.py r1-a3: khong tim thay dung 1 lan CFG json")
    code = overlay_patch(code0.replace(old_js, new_js))
    ref = ks.kernel_ref(tag)
    md = dict(md0)
    md["id"] = ref
    md["title"] = ref.split("/")[1]
    md["dataset_sources"] = overlay_dss(md0["dataset_sources"], ks)
    folder = os.path.join(ks.WORKDIR, ks.slug(tag))
    if write:
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "run.py"), "w") as f:
            f.write(code)
        with open(os.path.join(folder, "kernel-metadata.json"), "w") as f:
            json.dump(md, f, indent=1)
    return {"ks": ks, "tag": tag, "ref": ref, "folder": folder, "cfg": cfg, "md": md, "code": code,
            "cell": cell, "seed": seed, "smoke": smoke, "cobj": c, "base_ref": ref0, "base_cfg": cfg0, "base_md": md0, "base_code": code0}


def _ref_result(ks, tag):
    return _jload(os.path.join(ks.OUTDIR, ks.slug(tag), "result.json"))


def _s(d):
    return {str(k): str(v) for k, v in d.items()}


def check_f2b(b):
    """(a) OV r1-a3 tru drop == tsx-x14-<seed> (va r1-a3-<seed>) tru drop; (b) key them trong whitelist;
    (c) extra_env chi WFO_DISABLE_DCA; (d) jar sim-jar-tsx; (e) sim_end_date == 20251231; (f) phan con lai cfg/md
    trung r1-a3 tru tag/id/title; (g) overlay snapshot: want_* ghim, dataset_sources = r1-a3 + 2 snapshot (khong 2026),
    run.py == overlay_patch(r1-a3), co dau overlay, khong con PREFLIGHT TCP. Loi -> F2BError."""
    ks, cfg, md, seed = b["ks"], b["cfg"], b["md"], b["seed"]
    c = b["cobj"]
    err = []
    try:
        want = resolve_cell(b["cell"], c.add.get(SCALE_KEY))
        if (want.add, tuple(want.drop), want.env) != (c.add, tuple(c.drop), c.env):
            err.append("(b) o %s khac bang PREREG_B4 muc 1: %s" % (b["cell"], c))
    except F2BError as e:
        err.append("(b) o %s: %s" % (b["cell"], e))
    if not set(c.drop) <= WL_DROP or not set(c.drop) <= set(c.add):
        err.append("(b) drop %s ngoai WL_DROP hoac khong duoc them lai" % sorted(c.drop))
    for k, v in c.add.items():
        if str(cfg["overrides"].get(k)) != str(v):
            err.append("(b) overrides %s=%r != o %r" % (k, cfg["overrides"].get(k), v))
    ov = _s(cfg["overrides"])
    for k in FORBIDDEN:
        if k in ov:
            err.append("cam key %s" % k)
    for reft in ("tsx-x14-" + seed.lower(), "r1-a3-" + seed.lower()):
        rj = _ref_result(ks, reft)
        rov = _s(rj["overrides"])
        miss = [k for k in c.drop if k not in rov]
        if miss:
            err.append("%s: key bo %s khong co trong run tham chieu" % (reft, miss))
        base = {k: v for k, v in rov.items() if k not in c.drop}
        mine = {k: v for k, v in ov.items() if k not in c.add}
        if base != mine:
            err.append("(a) OV r1-a3 (tru drop) khac %s: tsx=%s f2b=%s" % (reft, json.dumps(base, sort_keys=True)[:400],
                                                                          json.dumps(mine, sort_keys=True)[:400]))
        if rj.get("profile") != cfg["profile"]:
            err.append("profile %s != %s (%s)" % (cfg["profile"], rj.get("profile"), reft))
        extra = set(ov) - set(base)
        if not extra <= WL_ADD:
            err.append("(b) key them ngoai whitelist: %s" % sorted(extra - WL_ADD))
        changed = [k for k in set(ov) & set(base) if ov[k] != base[k]]
        if changed:
            err.append("(b) key r1-a3 bi doi gia tri: %s" % sorted(changed))
    env = _s(cfg.get("extra_env") or {})
    if not set(env) <= WL_ENV:
        err.append("(c) extra_env ngoai whitelist: %s" % sorted(set(env) - WL_ENV))
    if any(v != "1" for v in env.values()):
        err.append("(c) extra_env gia tri != '1': %s" % env)
    if cfg.get("jar_ds") != JAR_DS or (ks.USER + "/" + JAR_DS) not in md["dataset_sources"]:
        err.append("(d) jar_ds %r != %s" % (cfg.get("jar_ds"), JAR_DS))
    if cfg.get("sim_end_date") != SIM_END or int(cfg["sim_end_date"]) > SIM_END_MAX:
        err.append("(e) sim_end_date %r" % cfg.get("sim_end_date"))
    rest = {k: v for k, v in cfg.items() if k not in ("tag", "overrides", "extra_env") and k not in HO5_CFG}
    rest0 = {k: v for k, v in b["base_cfg"].items() if k not in ("tag", "overrides", "extra_env")}
    if rest != rest0:
        err.append("(f) cfg ngoai overrides/extra_env/tag/want_* overlay khac r1-a3")
    if {k: cfg.get(k) for k in HO5_CFG} != HO5_CFG:
        err.append("(g) cfg want_* overlay khac ghim")
    if b["base_cfg"].get("extra_env"):
        err.append("(f) r1-a3 extra_env khong rong")
    m1 = {k: v for k, v in md.items() if k not in ("id", "title", "dataset_sources")}
    m0 = {k: v for k, v in b["base_md"].items() if k not in ("id", "title", "dataset_sources")}
    if m1 != m0:
        err.append("(f) kernel-metadata khac r1-a3 ngoai id/title/dataset_sources")
    if md["dataset_sources"] != overlay_dss(b["base_md"]["dataset_sources"], ks):
        err.append("(g) dataset_sources != r1-a3 + [%s, %s]" % (SNAP_DS, FSNAP_DS))
    if any(re.search(r"(2026|26$|-l26|data26)", d.split("/")[-1]) for d in md["dataset_sources"]):
        err.append("(g) dataset_sources co dataset 2026: %s" % md["dataset_sources"])
    old_js = repr(json.dumps(b["base_cfg"]))
    if b["base_code"].count(old_js) != 1 or b["code"] != overlay_patch(b["base_code"].replace(old_js, repr(json.dumps(cfg)))):
        err.append("(g) run.py != overlay_patch(run.py r1-a3 voi cfg nay)")
    miss = [m for m in OVERLAY_MARKERS if b["code"].count(m) != 1]
    if miss:
        err.append("(g) run.py thieu dau overlay: %s" % miss)
    left = [m for m in OVERLAY_GONE if m in b["code"]]
    if left:
        err.append("(g) run.py con PREFLIGHT TCP 3222: %s" % left)
    if err:
        for e in err:
            log.error("CHECK_FAIL %s: %s", b["tag"], e)
        raise F2BError("check_f2b %s: %d loi" % (b["tag"], len(err)), err)
    log.info("CHECK_OK %s (cell %s seed %s): add=%s drop=%s env=%s", b["tag"], b["cell"], seed,
             json.dumps(c.add, sort_keys=True), list(c.drop), json.dumps(c.env))
    return True


# ---- loi bo sung ----
class NotCommitted(F2BError):
    code = 5


class SmokeFail(F2BError):
    code = 6


class ScaleMissing(F2BError):
    code = 5


class KernelError(F2BError):
    code = 7


# ---- state (ngoai worktree) ----
def _state(*p):
    d = os.path.join(STATE_DIR, *p[:-1])
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, p[-1])


def parity_file(seed):
    return os.path.join(STATE_DIR, "PARITY_OK_%s.json" % seed_ok(seed))


def pushed_file(tag):
    return os.path.join(STATE_DIR, "pushed", tag + ".json")


def _marker(tag):
    p = pushed_file(tag)
    return _jload(p) if os.path.exists(p) else None


def _save_marker(tag, j):
    with open(_state("pushed", tag + ".json"), "w") as f:
        json.dump(j, f, indent=1)


def out_dir(ks, tag):
    return os.path.join(ks.OUTDIR, ks.slug(tag))


def _find(d, name):
    m = []
    for root, _dirs, files in os.walk(d):
        if name in files:
            m.append(os.path.join(root, name))
    return sorted(m)[0] if m else None


def ref_md5(ks, seed):
    """md5 printDone DAY DU cua r1-a3-<seed> tu ho so run tham chieu; doi chieu tien to prereg."""
    r = _ref_result(ks, "r1-a3-" + seed.lower())
    m = r["r1_a3"]["md5_printdone"]
    if not m.startswith(REF_MD5_PREFIX[seed]):
        raise F2BError("md5 ho so r1-a3-%s=%s khong khop tien to prereg %s" % (seed, m, REF_MD5_PREFIX[seed]))
    return m, r


def _md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def _sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def prereg_guard():
    """sha256 file PREREG_B4 phai == ghim (commit 609921f4). Lech / thieu -> F2BError (khong push, khong cham)."""
    try:
        got = _sha256f(PREREG_PATH)
    except OSError as e:
        raise F2BError("khong doc duoc prereg %s: %s" % (PREREG_PATH, e))
    if got != PREREG_SHA256:
        raise F2BError("prereg %s sha256 %s != ghim %s" % (PREREG_PATH, got, PREREG_SHA256))
    return got


# ---- C1: chi push ban da commit ----
GUARD_FILES = ("b4_driver.py", "test_b4_driver.py")


def _git_state():
    """(top, head, porcelain) cua worktree chua file nay."""
    top = subprocess.check_output(["git", "-C", HERE, "rev-parse", "--show-toplevel"], text=True).strip()
    head = subprocess.check_output(["git", "-C", top, "rev-parse", "HEAD"], text=True).strip()
    rel = [os.path.relpath(os.path.join(HERE, f), top) for f in GUARD_FILES]
    por = subprocess.check_output(["git", "-C", top, "status", "--porcelain", "--"] + rel, text=True)
    return top, head, por


def git_guard():
    psha = prereg_guard()
    top, head, por = _git_state()
    if por.strip():
        raise NotCommitted("driver/test chua commit hoac da sua sau commit -> CAM push:\n%s" % por.rstrip())
    return {"git_top": top, "git_head": head, "prereg_sha256": psha,
            "driver_sha256": _sha256f(os.path.join(HERE, "b4_driver.py"))}


# ---- N3: PARITY_OK kiem lai tu dia ----
def parity_ok(seed, why=None):
    """Dat <=> PARITY_OK_<seed>.json hop le VA printDone.csv cua f2b-nen-<seed> TREN DIA bam lai == md5 r1-a3-<seed>
    VA result.json tren dia: tag dung, jar_sha256 == r1-a3."""
    why = why if why is not None else []
    seed_ok(seed)
    p = parity_file(seed)
    if not os.path.exists(p):
        why.append("khong co %s" % p)
        return False
    j = _jload(p)
    ks = R.GA.ks_mod()
    want, rref = ref_md5(ks, seed)
    tag = tag_of(NEN, seed)
    d = out_dir(ks, tag)
    pd, rj = _find(d, "printDone.csv"), _find(d, "result.json")
    if j.get("seed") != seed or j.get("md5_ref") != want or j.get("md5_f2b") != want:
        why.append("noi dung PARITY_OK sai")
    if not pd or not rj:
        why.append("khong co printDone/result tren dia %s" % d)
        return False
    got = _md5f(pd)
    if got != want:
        why.append("md5 printDone tren dia %s != r1-a3 %s" % (got, want))
    res = _jload(rj)
    if res.get("tag") != tag:
        why.append("result.json tag %r != %s" % (res.get("tag"), tag))
    if res.get("jar_sha256") != rref.get("jar_sha256"):
        why.append("jar_sha256 %r != r1-a3" % res.get("jar_sha256"))
    why.extend("overlay: " + e for e in overlay_result_errs(res))   # A1 V3 N1
    if why:
        log.warning("PARITY_OK %s KHONG hop le: %s", seed, "; ".join(why))
        return False
    return True


def overlay_result_errs(res):
    """result.json phai co ho5_mapper / ho5_funding voi sha == ghim (overlay that su chay)."""
    e = []
    hm, hf = res.get("ho5_mapper") or {}, res.get("ho5_funding") or {}
    if (hm.get("snap_sha256"), hm.get("overlay_sha256")) != (HO5_CFG["want_snap_sha"], HO5_CFG["want_ovl_sha"]):
        e.append("ho5_mapper sha %s != ghim" % (hm,))
    if (hf.get("snap_sha256"), hf.get("overlay_sha256")) != (HO5_CFG["want_fsnap_sha"], HO5_CFG["want_fovl_sha"]):
        e.append("ho5_funding sha %s != ghim" % (hf,))
    return e


def parity_compare(ks, seed, fr):
    """fr = ks.fetch(...) cua f2b-nen-<seed> (vua fetch). Dat -> ghi PARITY_OK_<seed>.json; lech -> ParityMismatch."""
    want, rref = ref_md5(ks, seed)
    res = fr.get("result") or {}
    got = (res.get("r1_a3") or {}).get("md5_printdone")
    filemd5 = _md5f(fr["print_done"]) if fr.get("print_done") else None
    tag = tag_of(NEN, seed)
    info = {"seed": seed, "tag": tag, "md5_ref": want, "md5_f2b": got, "md5_printdone_file": filemd5,
            "n_trades": res.get("n_trades"), "n_trades_ref": rref.get("n_trades"),
            "jar_sha256": res.get("jar_sha256"), "jar_sha256_ref": rref.get("jar_sha256"), "prereg": PREREG}
    log.info("PARITY %s", json.dumps(info))
    bad = []
    if res.get("tag") != tag:
        bad.append("result.json tag %r != %s" % (res.get("tag"), tag))
    if got != want:
        bad.append("md5 printDone %s != r1-a3 %s" % (got, want))
    if filemd5 != want:
        bad.append("md5 file printDone %s != r1-a3 %s" % (filemd5, want))
    if res.get("jar_sha256") != rref.get("jar_sha256"):
        bad.append("jar_sha256 %s != r1-a3 %s" % (res.get("jar_sha256"), rref.get("jar_sha256")))
    bad += overlay_result_errs(res)
    if bad:
        p = parity_file(seed)
        if os.path.exists(p):
            os.remove(p)
        raise ParityMismatch("PARITY_FAIL %s: %s" % (seed, "; ".join(bad)), bad)
    info["ts"] = time.time()
    with open(_state("PARITY_OK_%s.json" % seed), "w") as f:
        json.dump(info, f, indent=1)
    log.info("PARITY_OK %s md5=%s", seed, got)
    return True


# ---- push / fetch ----
def _push(b, allow_repush=False):
    """check_f2b -> chong push trung -> C1 git -> free_slots() -> kernels_push -> ghi dau (git HEAD + sha driver)."""
    check_f2b(b)
    if needs_scale(b["cell"]) and not b["smoke"]:
        why = []
        if not scale_decided(b["cobj"].add[SCALE_KEY], why):
            raise ScaleMissing("CAM push %s (o co D10J): %s" % (b["tag"], "; ".join(why)))
    if _marker(b["tag"]) and not allow_repush:
        raise AlreadyPushed("%s da push (%s); dung --repush neu that su can" % (b["tag"], pushed_file(b["tag"])))
    g = git_guard()
    ks = b["ks"]
    free = ks.free_slots()
    log.info("free_slots=%d", free)
    if free <= 0:
        raise NoSlot("FREE=0 -> DUNG, khong push %s" % b["tag"])
    r = ks._api().kernels_push(b["folder"])
    ver = getattr(r, "version_number", None) or getattr(r, "versionNumber", None)
    log.info("PUSHED %s -> %s version=%s", b["ref"], getattr(r, "url", r), ver)
    j = {"tag": b["tag"], "ref": b["ref"], "cell": b["cell"], "seed": b["seed"], "ts_push": time.time(),
         "version": ver, "overrides": b["cfg"]["overrides"], "extra_env": b["cfg"]["extra_env"], "prereg": PREREG,
         "dca_scale": b["cobj"].add.get(SCALE_KEY), "smoke": b["smoke"]}
    j.update(g)
    _save_marker(b["tag"], j)
    return b["ref"]


FETCH_WANT = ("result.json", "printDone.csv", "sim.out.gz", "sim.out", "full.log", "error.log", "a3_funding.json",
              "prof_run.properties", "config.properties")
FETCH_MAX_BYTES = 600 * 1024 * 1024


def select_output_files(files):
    """Loc file output kernel can tai: chi ten trong FETCH_WANT, KHONG funding.bin / a3_ds / a3_bins / *.bin, <= 600 MB.
    files: list dict (fileName, totalBytes|size, url). Tra (chon, bo)."""
    pick, skip = [], []
    for it in files:
        fn = it.get("fileName") or ""
        base = os.path.basename(fn)
        nb = it.get("totalBytes") or it.get("size") or 0
        try:
            nb = int(nb)
        except (TypeError, ValueError):
            nb = 0
        bad = (base not in FETCH_WANT or fn.endswith(".bin") or "funding" in base and base != "a3_funding.json"
               or fn.startswith(("a3_ds/", "a3_bins/", "wfo_ds_pred/")) or ".." in fn.split("/") or fn.startswith("/")
               or nb > FETCH_MAX_BYTES)
        (skip if bad else pick).append(it)
    return pick, skip


def fetch_selective(ks, tag, dest):
    """Thay ks.fetch (tai TOAN BO output vao RAM, treo voi a3_ds/funding.bin 4.4 GB): lay danh sach + log qua
    kernel_output_with_http_info, chi tai file select_output_files; log ghi <slug>.log. Tra dict nhu ks.fetch."""
    import requests
    api = ks._api()
    owner, kslug = ks.kernel_ref(tag).split("/")
    resp = api.process_response(api.kernel_output_with_http_info(owner, kslug))
    pick, skip = select_output_files(resp.get("files") or [])
    log.info("output %d file: tai %s ; BO %s", len(pick) + len(skip), [p["fileName"] for p in pick],
             [s["fileName"] for s in skip])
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
    rj, pd = _find(dest, "result.json"), _find(dest, "printDone.csv")
    return {"ref": ks.kernel_ref(tag), "dir": dest, "print_done": pd, "sim_out": _find(dest, "sim.out"),
            "result": _jload(rj) if rj else None, "log": os.path.join(dest, kslug + ".log")}


def _fresh_fetch(ks, tag):
    """N6: CHUYEN tuong minh out cu sang out/_stale/<slug>.<ts> (khong xoa) roi fetch MOI; kiem result.tag."""
    slug = ks.slug(tag)
    if not slug.startswith("b4-"):
        raise F2BError("tu choi dung toi out dir khong phai b4: %s" % slug)
    d = out_dir(ks, tag)
    if os.path.exists(d):
        st = os.path.join(ks.OUTDIR, "_stale")
        os.makedirs(st, exist_ok=True)
        dst = os.path.join(st, "%s.%d" % (slug, int(time.time() * 1000)))
        os.rename(d, dst)
        log.info("out cu %s -> %s", d, dst)
    fr = fetch_selective(ks, tag, d)
    res = fr.get("result") or {}
    if res.get("tag") != tag:
        raise KernelError("fetch %s: result.json tag %r (thieu / khong phai lan chay nay)" % (tag, res.get("tag")))
    m = _marker(tag)
    if m is not None:
        m.update(ts_fetch=time.time(), ok=res.get("ok"), java_rc=res.get("java_rc"), n_trades=res.get("n_trades"),
                 equity_final=res.get("equity_final"), md5_printdone=(res.get("r1_a3") or {}).get("md5_printdone"))
        _save_marker(tag, m)
    return fr


def _status_of(ks, m):
    try:
        return ks._status(m["ref"])
    except Exception as e:  # noqa: BLE001
        return "STATUS_ERR %s" % e


TERMINAL_BAD = ("ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED")


def cmd_dry(cell, seed, smoke=False, scale=None):
    b = build_f2b(seed, cell, smoke=smoke, write=False, scale=scale)
    check_f2b(b)
    log.info("DRY tag=%s ref=%s folder=%s", b["tag"], b["ref"], b["folder"])
    log.info("DRY cfg=%s", json.dumps(b["cfg"], indent=1, sort_keys=True))
    log.info("DRY kernel-metadata=%s", json.dumps(b["md"], indent=1))
    return b


def cmd_smoke(cell, seed, repush=False, scale=None):
    if (cell, seed) != (SMOKE_CELL, "A1"):
        log.warning("PREREG_B4 muc 4: smoke %s seed A1; dang dung %s %s", SMOKE_CELL, cell, seed)
    return _push(build_f2b(seed, cell, smoke=True, scale=scale), allow_repush=repush)


def cmd_push(cell, seed, repush=False, scale=None):
    cell_ok(cell)
    seed_ok(seed)
    if cell == NEN:
        raise F2BError("NEN chi chay qua lenh parity")
    why = []
    if not parity_ok(seed, why):
        raise ParityMissing("chua co PARITY_OK hop le cho seed %s -> chan push: %s" % (seed, "; ".join(why)))
    return _push(build_f2b(seed, cell, scale=scale), allow_repush=repush)


def cmd_parity(seed, wait=False, repush=False):
    """MOT buoc (mac dinh khong cho). Khong bao gio dung lai out cu: COMPLETE -> chuyen out cu sang _stale + fetch moi."""
    seed_ok(seed)
    b = build_f2b(seed, NEN)
    ks, tag = b["ks"], b["tag"]
    m = _marker(tag)
    if m is None or repush:
        p = parity_file(seed)
        if os.path.exists(p):
            os.remove(p)
        _push(b, allow_repush=repush)
        if not wait:
            log.info("parity %s: da push %s; goi lai 'parity %s' khi kernel xong", seed, b["ref"], seed)
            return None
        m = _marker(tag)
    else:
        check_f2b(b)
    if wait:
        log.info("wait -> %s", ks.wait([m["ref"]]))
    st = _status_of(ks, m)
    log.info("parity %s: %s status=%s", seed, m["ref"], st)
    if st in TERMINAL_BAD or st.startswith("STATUS_ERR"):
        raise KernelError("kernel %s ket thuc %s -> bao MASTER (khong tu push lai)" % (m["ref"], st))
    if st != "COMPLETE":
        log.info("parity %s: chua xong (%s) -> goi lai sau", seed, st)
        return None
    fr = _fresh_fetch(ks, tag)
    return parity_compare(ks, seed, fr)


# ---- N1/N2: kiem smoke ----
RX_TSX = re.compile(r"\[TSX\] extHours=(-?\d+)")
RX_JAR = re.compile(r"JAR_SHA256=([0-9a-f]{64})")
RX_MAPPER = re.compile(r"Loaded Symbol Mapper: (\d+)")
PAT_PARSE_ERR = "SIM env override parse error"
PAT_TP = "TAKEPROFIT sym="
PAT_SL = "PREARM_SL sym="
PAT_HARD = "HARD SL"
# overlay (ho5): phai thay; loi Aerospike / snapshot: FAIL
OVL_REQUIRED = ("HO5 mapper snapshot OK", "HO5 funding snapshot OK", "from SNAPSHOT", "Init funding fee data:")
OVL_FORBIDDEN = ("SYMBOL_MAPPER_PREFLIGHT_FAIL", "SYMBOL_MAPPER_FAIL", "HO5_MAPPER_SNAPSHOT_FAIL", "HO5_FUNDING_SNAPSHOT_FAIL",
                 "Error Scanning all Funding data", "Connection refused")


def _log_files(d):
    """Moi file log trong out dir (*.log, sim.out); ban .gz chi lay khi chua co ban giai nen."""
    ok = lambda fn: fn.endswith(".log") or fn == "sim.out"  # noqa: E731
    out = []
    for root, _dirs, files in os.walk(d):
        for fn in files:
            if ok(fn) or (fn.endswith(".gz") and ok(fn[:-3]) and fn[:-3] not in files):
                out.append(os.path.join(root, fn))
    return sorted(out)


def scan_logs(paths):
    """Dem theo TUNG file (khong cong don giua file vi sim-<tag>.log co the lap lai stdout).
    Quy tac X14 (A1 N1): dem dong chua '[TSX] extHours=<so>' voi <so> > 0 (Java chi in dong nay khi EXT_HOURS > 0)."""
    per = {}
    for p in paths:
        c = {"parse_err": 0, "tp": 0, "prearm_sl": 0, "hard_sl": 0, "tsx_ext_pos": 0, "jar": set(), "mapper": []}
        c.update({"ovl:" + k: 0 for k in OVL_REQUIRED + OVL_FORBIDDEN})
        op = gzip.open if p.endswith(".gz") else open
        with op(p, "rt", errors="replace") as f:
            for ln in f:
                if PAT_PARSE_ERR in ln:
                    c["parse_err"] += 1
                if PAT_TP in ln:
                    c["tp"] += 1
                if PAT_SL in ln:
                    c["prearm_sl"] += 1
                if PAT_HARD in ln:
                    c["hard_sl"] += 1
                for k in OVL_REQUIRED + OVL_FORBIDDEN:
                    if k in ln:
                        c["ovl:" + k] += 1
                for mm in RX_TSX.finditer(ln):
                    if int(mm.group(1)) > 0:
                        c["tsx_ext_pos"] += 1
                c["jar"].update(RX_JAR.findall(ln))
                c["mapper"].extend(int(x) for x in RX_MAPPER.findall(ln))
        per[p] = c
    return per


def scan_printdone(p, ntp=5):
    """(so dong level DCA_LEVEL*, 5 dong TAKE_PROFIT_DONE dau, dem status)."""
    dca, tps, st = 0, [], collections.Counter()
    with open(p, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            st[row.get("status")] += 1
            if (row.get("level") or "").startswith("DCA_LEVEL"):
                dca += 1
            if row.get("status") == "TAKE_PROFIT_DONE" and len(tps) < ntp:
                tps.append({k: row.get(k) for k in ("sym", "entry", "tp", "profit", "status", "level", "start", "end")})
    return dca, tps, st


SMOKE_TOL = 0.005      # |margin leg smoke / margin leg NEN - 1| toi da (floor stepSize)
SMOKE_LOG_KEYS = ("prof_run", "SIM_RATE_PROFIT_STOP_MARKET", "SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK", "DCA_GRID_ENABLED",
                  "DCA_GRID_LEVELS", "DCA_GRID_WEIGHTS", "DCA_GRID_SCALE", "SIM_F_BASE", "SIM_FIX_B2", "FIX_B2_hieu_luc",
                  "SIM_U_MAX", "scale_goi_y", "jar", "leg_cut", "leg_ratio_min", "leg_ratio_max", "n_leg_doi_chieu")


def read_props(p):
    d = {}
    with open(p) as f:
        for ln in f:
            s = ln.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def _pd_rows(p):
    with open(p, newline="") as f:
        rd = csv.DictReader(f)
        rd.fieldnames = [c.strip() for c in (rd.fieldnames or [])]
        return [{k: (v or "").strip() for k, v in row.items() if k is not None} for row in rd]


def _is_dca(r):
    return (r.get("level") or "").startswith("DCA_LEVEL")


def first_leg_ratios(pd, ref_pd):
    """Ti le margin leg (smoke / NEN) cho leg KHONG phai DCA mo TRUOC su kien dau tien lam lech equity / U o MOT trong hai
    file (lenh dong som nhat hoac leg DCA som nhat): cung (sym, start) => cung equity, cung U => phai trung neu SCALE dung."""
    a, b = _pd_rows(pd), _pd_rows(ref_pd)

    def cut(rows):
        t = [r["end"] for r in rows if r.get("end")] + [r["start"] for r in rows if _is_dca(r) and r.get("start")]
        return min(t) if t else ""
    c = min(cut(a), cut(b))
    ref = {(r.get("sym"), r.get("start")): r for r in b if r.get("start") and r["start"] < c and not _is_dca(r)}
    out = []
    for r in a:
        k = (r.get("sym"), r.get("start"))
        if not r.get("start") or r["start"] >= c or _is_dca(r) or k not in ref:
            continue
        try:
            m1, m0 = float(r["margin"]), float(ref[k]["margin"])
        except (KeyError, ValueError):
            continue
        if m0 > 0:
            out.append((k[0], k[1], m1, m0, m1 / m0))
    return c, out


def smoke_check(cell, fr, jar_ref, ref_pd=None, scale=None):
    """(fails, info). FAIL: loi output chung (cell_output_errs: overlay sha, dong cam, JAR == r1-a3 cc0f9d11, mapper >= 800,
    ok, printDone; java_rc doc nhu FAMILY2B nen khong so); prof_run.properties (profile HIEU LUC trong kernel) khong co /
    khac gia tri o; o co D10J: DCA_GRID_ENABLED != true hoac SCALE khac goi y theo FIX_B2 (Configs.java:665: FIX_B2 = SIM_FIX_B2
    != false, mac dinh true); leg dau (truoc su kien lech equity) lech margin NEN > SMOKE_TOL hoac khong doi chieu duoc."""
    c = resolve_cell(cell, scale)
    res = fr.get("result") or {}
    fails = list(cell_output_errs(fr, jar_ref, res.get("java_rc")))
    d = fr.get("dir") or ""
    pp = _find(d, "prof_run.properties") if os.path.isdir(d) else None
    props = read_props(pp) if pp else {}
    if not pp:
        fails.append("khong co prof_run.properties (profile hieu luc)")
    for k, v in sorted(c.add.items()):
        if props.get(k) != str(v):
            fails.append("profile hieu luc %s=%r != o %r" % (k, props.get(k), v))
    fb = props.get("SIM_FIX_B2")
    fix_eff = (fb if fb is not None else "true").strip().lower() != "false"
    um = props.get("SIM_U_MAX")
    info = {k: props.get(k) for k in ("SIM_RATE_PROFIT_STOP_MARKET", "SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK", "DCA_GRID_ENABLED",
                                      "DCA_GRID_LEVELS", "DCA_GRID_WEIGHTS", "DCA_GRID_SCALE", "SIM_F_BASE")}
    info.update(prof_run=pp, jar=res.get("jar_sha256"),
                SIM_FIX_B2=fb if fb is not None else "khong khai -> mac dinh true (Configs.java:665)",
                FIX_B2_hieu_luc=fix_eff, SIM_U_MAX=um if um is not None else "khong khai -> mac dinh 0.60 (Configs.java:168)",
                scale_goi_y=SCALES[0] if fix_eff else SCALES[1])
    if SCALE_KEY in c.add:
        if (props.get("DCA_GRID_ENABLED") or "").lower() != "true":
            fails.append("DCA_GRID_ENABLED hieu luc %r != true" % props.get("DCA_GRID_ENABLED"))
        if str(c.add[SCALE_KEY]) != info["scale_goi_y"]:
            fails.append("SCALE %s khong khop FIX_B2 hieu luc %s (goi y %s)" % (c.add[SCALE_KEY], fix_eff, info["scale_goi_y"]))
    pd = fr.get("print_done")
    if pd and ref_pd and os.path.exists(ref_pd):
        cut, rat = first_leg_ratios(pd, ref_pd)
        info.update(leg_cut=cut, leg_ratios=rat[:30], n_leg_doi_chieu=len(rat),
                    leg_ratio_min=min(x[4] for x in rat) if rat else None, leg_ratio_max=max(x[4] for x in rat) if rat else None)
        if not rat:
            fails.append("khong doi chieu duoc leg dau nao voi NEN (truoc %s)" % cut)
        bad = [x for x in rat if abs(x[4] - 1) > SMOKE_TOL]
        if bad:
            fails.append("%d/%d leg dau lech margin NEN > %.1f%% (vd %s)" % (len(bad), len(rat), SMOKE_TOL * 100, bad[0]))
    elif pd:
        fails.append("khong co printDone NEN r1-a3 de doi chieu leg dau")
    if pd:
        info["cluster"] = cluster_stats(pd)
    return fails, info


def cmd_fetch(cell, seed, smoke=False):
    tag = tag_of(cell, seed, smoke)
    ks = R.GA.ks_mod()
    fr = _fresh_fetch(ks, tag)
    res = fr.get("result") or {}
    log.info("FETCH %s dir=%s ok=%s java_rc=%s n_trades=%s equity_final=%s jar=%s mapper=%s md5_printdone=%s",
             tag, fr["dir"], res.get("ok"), res.get("java_rc"), res.get("n_trades"), res.get("equity_final"),
             str(res.get("jar_sha256"))[:16], res.get("symbol_mapper"), (res.get("r1_a3") or {}).get("md5_printdone"))
    if smoke:
        _, rref = ref_md5(ks, seed)
        ref_pd = _find(out_dir(ks, "r1-a3-" + seed.lower()), "printDone.csv")
        m = _marker(tag) or {"tag": tag, "seed": seed}
        scale = (m.get("overrides") or {}).get(SCALE_KEY)
        fails, info = smoke_check(cell, fr, rref["jar_sha256"], ref_pd, scale)
        for k in SMOKE_LOG_KEYS:
            log.info("SMOKE_CFG %s=%s", k, info.get(k))
        for x in info.get("leg_ratios") or []:
            log.info("SMOKE_LEG sym=%s start=%s margin=%.4f nen=%.4f ratio=%.5f", *x)
        log.info("SMOKE_CLUSTER %s", json.dumps(info.get("cluster"), default=str))
        m.update(smoke_info=info, smoke_fails=fails)
        _save_marker(tag, m)
        if fails:
            raise SmokeFail("SMOKE_FAIL %s: %s" % (tag, "; ".join(fails)), fails)
        log.info("SMOKE_CHECKS_PASS %s - MASTER doc SMOKE_CFG (FIX_B2_hieu_luc, scale_goi_y, SMOKE_LEG) roi ghi %s",
                 tag, scale_file())
        return fr
    errs = check_cell_fetch(ks, tag, seed, fr)
    if errs:
        raise KernelError("CELL_CHECK_FAIL %s: %s" % (tag, "; ".join(errs)), errs)
    return fr


# ---- A1 V3 N2: kiem TUNG o sau fetch (grid / fetch) ----
def cell_output_errs(fr, jar_ref, java_rc_ref):
    """Loi output 1 o (rong = dat): result.json co sha overlay ghim (ho5_mapper / ho5_funding); KHONG co dong cam
    (OVL_FORBIDDEN + PAT_PARSE_ERR) trong moi log; JAR_SHA256 (log + result.json) co va == jar r1-a3 (cc0f9d11...);
    mapper (log + result.json) co va >= 800; result.ok == true; co printDone.csv; java_rc == java_rc run tham chieu
    r1-a3 cung seed (hien = 1: SimulatorMarketLevelTicker1MStopLoss.main luon goi System.exit(1) sau khi sim xong)."""
    res = fr.get("result") or {}
    d = fr.get("dir")
    per = scan_logs(_log_files(d)) if d and os.path.isdir(d) else {}
    tot = lambda k: sum(v[k] for v in per.values())  # noqa: E731
    errs = ["overlay: " + e for e in overlay_result_errs(res)]
    if res.get("ok") is not True:
        errs.append("result.ok %r != true" % (res.get("ok"),))
    if not fr.get("print_done") or not os.path.exists(fr["print_done"]):
        errs.append("khong co printDone.csv")
    if res.get("java_rc") != java_rc_ref:
        errs.append("java_rc %r != run tham chieu %r" % (res.get("java_rc"), java_rc_ref))
    if tot("parse_err") > 0:
        errs.append("co '%s' (%d)" % (PAT_PARSE_ERR, tot("parse_err")))
    for k in OVL_FORBIDDEN:
        if tot("ovl:" + k) > 0:
            errs.append("co dong cam '%s' (%d)" % (k, tot("ovl:" + k)))
    jars = set().union(*[v["jar"] for v in per.values()]) if per else set()
    if res.get("jar_sha256"):
        jars.add(res["jar_sha256"])
    if not jars:
        errs.append("khong thay JAR_SHA256")
    elif any(not j.startswith(JAR_SHA_PREFIX) or j != jar_ref for j in jars):
        errs.append("JAR_SHA256 %s != %s" % (sorted(jars), jar_ref))
    mappers = [m for v in per.values() for m in v["mapper"]]
    if isinstance(res.get("symbol_mapper"), int):
        mappers.append(res["symbol_mapper"])
    if not mappers:
        errs.append("khong thay so mapper")
    elif min(mappers) < 800:
        errs.append("mapper %s < 800" % sorted(set(mappers)))
    return errs


# ---- A1 V3 N2b / ERRATA2 P4: symbol co moc funding 2025 CHI co trong snapshot v3 ----
V3_GATE = os.path.join(HO5_DIR, "fund", "ds3", "gate2025.json")
V3_GATE_SHA = "c66396e45e9015da0d6711306a5166ab0df47eca78b779f32319b3147a95cc3f"
UNKNOWN_V3 = "khong xac dinh duoc"


def v3_only_syms():
    """Tap symbol (bo hau to USDT) tu gate2025.json (ghim sha): only_crawl_top, tong so moc phai == only_crawl (3 420).
    Khong doc duoc / sha khac / tong lech -> None (KHONG doan)."""
    try:
        if _sha256f(V3_GATE) != V3_GATE_SHA:
            return None
        g = _jload(V3_GATE)
        top = g.get("only_crawl_top") or []
        if not top or sum(int(n) for _s, n in top) != int(g.get("only_crawl", -1)):
            return None
    except (OSError, ValueError, TypeError):
        return None
    return frozenset(_bare(s) for s, _n in top)


def _bare(sym):
    sym = (sym or "").strip()
    return sym[:-4] if sym.endswith("USDT") else sym


def v3_only_counts(pd_path):
    """So lenh printDone + so lenh tren symbol v3-only (va so lenh giu qua mot phan nam 2025)."""
    syms = v3_only_syms()
    if syms is None:
        return {"v3_only": UNKNOWN_V3}
    n, n3, n3y, per = 0, 0, 0, collections.Counter()
    with open(pd_path, newline="") as f:
        for row in csv.DictReader(f):
            n += 1
            s = _bare(row.get("sym"))
            if s in syms:
                n3 += 1
                per[s] += 1
                st, en = (row.get("start") or "").strip(), (row.get("end") or "").strip()
                if st[:8] < "20260101" and en[:8] >= "20250101":
                    n3y += 1
    return {"n_trades_printdone": n, "v3_only_syms": sorted(syms), "n_trades_v3_only": n3,
            "n_trades_v3_only_hold_2025": n3y, "v3_only_per_sym": dict(per)}


def check_cell_fetch(ks, tag, seed, fr):
    """Sau fetch 1 o: cell_output_errs -> marker cell_check = 'OK' | [loi] (+ error -> LOI, KHONG tu push lai);
    ghi them v3_only (N2b). Tra list loi."""
    _, rref = ref_md5(ks, seed_ok(seed))
    errs = cell_output_errs(fr, rref["jar_sha256"], rref.get("java_rc"))
    m = _marker(tag) or {"tag": tag, "seed": seed}
    res = fr.get("result") or {}
    m.update(java_rc=res.get("java_rc"), java_rc_ref=rref.get("java_rc"), ok=res.get("ok"),
             has_printdone=bool(fr.get("print_done")))
    pd = fr.get("print_done")
    m["v3_only"] = v3_only_counts(pd) if pd else {"v3_only": "khong co printDone"}
    if errs:
        m["cell_check"] = errs
        m["error"] = "cell_check: " + "; ".join(errs)
        log.error("CELL_CHECK_FAIL %s: %s", tag, "; ".join(errs))
    else:
        m["cell_check"] = "OK"
        if str(m.get("error") or "").startswith("cell_check"):
            del m["error"]
        log.info("CELL_CHECK_OK %s v3_only=%s", tag, json.dumps(m["v3_only"]))
    _save_marker(tag, m)
    return errs


# ---- N5: grid ----
def grid_order():
    """Thu tu CO DINH: bang prereg (CELLS, bo NEN) x seed (A1, S7)."""
    return [(c, s) for c in CELLS if c != NEN for s in SEEDS]


def _done_state(m):
    """XONG <=> cell_check == OK (N2: gom result.ok true, co printDone, java_rc == run tham chieu cung seed, overlay, JAR,
    mapper, khong dong cam). MASTER 2026-11-27: KHONG dung java_rc == 0 (run tham chieu r1-a3 / ho5 rep4 deu java_rc 1)."""
    if m.get("cell_check") != "OK":
        return "LOI", dict(m, error=m.get("error") or "chua kiem o (A1 N2) -> chay lai 'fetch <cell> <seed>'")
    return ("XONG" if m.get("ok") is True and m.get("has_printdone") else "LOI"), m


def _row_state(ks, tag, act, seed=None):
    """Trang thai 1 o: CHUA_PUSH | DANG_CHAY | XONG | LOI | CHO_FETCH. act=True: COMPLETE chua fetch -> fetch moi + kiem o (N2)."""
    m = _marker(tag)
    if m is None:
        return "CHUA_PUSH", None
    if m.get("error"):
        return "LOI", m
    if m.get("ts_fetch"):
        return _done_state(m)
    st = _status_of(ks, m)
    if st == "COMPLETE":
        if not act:
            return "CHO_FETCH", m
        try:
            fr = _fresh_fetch(ks, tag)
            check_cell_fetch(ks, tag, seed or m.get("seed"), fr)
        except F2BError as e:
            m = _marker(tag)
            m["error"] = m.get("error") or "fetch: %s" % e
            _save_marker(tag, m)
            return "LOI", m
        return _done_state(_marker(tag))
    if st in TERMINAL_BAD:
        if act:
            m["error"] = st
            _save_marker(tag, m)
        return "LOI", m
    return "DANG_CHAY", m


def grid_round(max_slots=5, act=True, scale=None):
    """MOT vong (khong lap, khong sleep). act=False (status): chi doc trang thai."""
    ks = R.GA.ks_mod()
    rows = collections.OrderedDict()
    for cell, seed in grid_order():
        tag = tag_of(cell, seed)
        rows[(cell, seed)] = [tag] + list(_row_state(ks, tag, act, seed))
    nrun = sum(1 for r in rows.values() if r[1] == "DANG_CHAY")
    pushed = 0
    if act:
        for (cell, seed), r in rows.items():
            if r[1] != "CHUA_PUSH":
                continue
            if nrun >= max_slots:
                log.info("GRID: %d kernel b4 dang chay >= max_slots %d -> dung push", nrun, max_slots)
                break
            if not parity_ok(seed):
                continue
            if needs_scale(cell) and not scale_decided(scale):
                log.info("GRID: %s %s cho SCALE (scale_decision.json + --dca-scale trung) -> bo qua", cell, seed)
                continue
            try:
                _push(build_f2b(seed, cell, scale=scale))
            except NoSlot as e:
                log.info("GRID: %s", e)
                break
            r[1], r[2] = "DANG_CHAY", _marker(r[0])
            nrun += 1
            pushed += 1
    cnt = collections.Counter(r[1] for r in rows.values())
    log.info("GRID %-10s %-3s %-22s %-10s %-8s %s", "cell", "sd", "tag", "trang_thai", "n_trades", "equity_final / loi")
    for (cell, seed), (tag, st, m) in rows.items():
        m = m or {}
        log.info("GRID %-10s %-3s %-22s %-10s %-8s %s", cell, seed, tag, st, m.get("n_trades", "-"),
                 m.get("error") or m.get("equity_final", "-"))
    for s in SEEDS:
        log.info("GRID PARITY_OK %s: %s", s, parity_ok(s))
    sm = sorted(fn for fn in os.listdir(os.path.join(STATE_DIR, "pushed")) if fn.startswith("b4-smk-")) \
        if os.path.isdir(os.path.join(STATE_DIR, "pushed")) else []
    log.info("GRID smoke da push: %s", sm or "-")
    log.info("GRID tong: %s; vong nay push %d", dict(cnt), pushed)
    if cnt.get("LOI"):
        log.warning("GRID co %d o LOI -> bao MASTER (driver KHONG tu push lai)", cnt["LOI"])
    return rows


# ---- score: prereg muc 5 (KHONG goi mang; doc output da fetch) ----
# Equity cuoi ngay = b + unP o dong "Update YYYYMMDD HH:MM => b: .. unP: .." cua sim.out (BudgetManagerSimple), GIU dong CUOI moi
# ngay - y het research/analysis/reset_rule_score.py load_daily (RX_DAILY dong 82). CAGR / maxDD nhu core_metrics (cung file):
# years = (ngay cuoi - ngay dau).days / 365.25; CAGR = (eq_cuoi / eq_dau) ^ (1 / years) - 1; maxDD = min(eq / cummax - 1).
# Khong cong them chi phi (gia tri sim tho, nhu nhau cho moi o va NEN). PnL nam = tong cot pnl printDone theo NAM ngay dong (end),
# loc dong nhu load_legs (pnl, margin la so; start, end parse duoc) - nhu n700_driver.arm_metrics per_year.
RX_DAILY = re.compile(r"Update (\d{8}) \d\d:\d\d => b:\s*(-?\d+).*?unP:\s*(-?\d+)")
# m = marginRunning cuoi ngay (BudgetManagerSimple.java:268 "Update {} => b:{} pD:{}\tm:{}..."); sim.out KHONG in U -> proxy m/(b+unP)
RX_MRUN = re.compile(r"Update (\d{8}) \d\d:\d\d => b:\s*(-?\d+)\s+pD:\s*-?\d+\s+m:\s*(-?\d+).*?unP:\s*(-?\d+)")
SCORE_YEARS = (2022, 2023, 2024, 2025)
NA = "chua co"


def load_daily_equity(sim_out):
    d = {}
    op = gzip.open if sim_out.endswith(".gz") else open
    with op(sim_out, "rt", errors="ignore") as f:
        for ln in f:
            mm = RX_DAILY.search(ln)
            if mm:
                d[mm.group(1)] = int(mm.group(2)) + int(mm.group(3))
    return sorted(d.items())


def margin_proxy(sim_out):
    """U proxy (MO TA, khong phai U cua sizing): margin dang chay / equity (b+unP), cuoi ngay, dong cuoi moi ngay."""
    d = {}
    op = gzip.open if sim_out.endswith(".gz") else open
    with op(sim_out, "rt", errors="ignore") as f:
        for ln in f:
            mm = RX_MRUN.search(ln)
            if mm:
                d[mm.group(1)] = (int(mm.group(3)), int(mm.group(2)) + int(mm.group(4)))
    u = [m / e for m, e in d.values() if e > 0]
    if not u:
        return {"u_proxy_mean": None, "u_proxy_max": None}
    return {"u_proxy_mean": sum(u) / len(u), "u_proxy_max": max(u)}


def equity_metrics(daily):
    if len(daily) < 2:
        raise F2BError("chuoi equity ngay < 2 diem")
    d0, d1 = datetime.strptime(daily[0][0], "%Y%m%d"), datetime.strptime(daily[-1][0], "%Y%m%d")
    years = (d1 - d0).days / 365.25
    e0, e1 = float(daily[0][1]), float(daily[-1][1])
    if years <= 0 or e0 <= 0:
        raise F2BError("chuoi equity khong hop le (years %s, eq dau %s)" % (years, e0))
    cagr = ((e1 / e0) ** (1.0 / years) - 1) * 100 if e1 > 0 else -100.0
    peak, mdd = float("-inf"), 0.0
    for _d, e in daily:
        peak = max(peak, float(e))
        if peak > 0:
            mdd = min(mdd, (float(e) / peak - 1) * 100)
    calmar = cagr / abs(mdd) if mdd < 0 else float("inf")
    return {"day_first": daily[0][0], "day_last": daily[-1][0], "n_days": len(daily), "eq_first": e0, "eq_last": e1,
            "years": years, "cagr": cagr, "maxdd": mdd, "calmar": calmar}


def printdone_stats(pd_path):
    n, st, nwin, nprof, tot = 0, collections.Counter(), 0, 0, 0.0
    yr = {y: 0.0 for y in SCORE_YEARS}
    with open(pd_path, newline="") as f:
        rd = csv.DictReader(f)
        rd.fieldnames = [c.strip() for c in (rd.fieldnames or [])]
        for row in rd:
            try:
                pnl = float(row.get("pnl"))
                float(row.get("margin"))
                datetime.strptime((row.get("start") or "").strip(), "%Y%m%d %H:%M")
                end = datetime.strptime((row.get("end") or "").strip(), "%Y%m%d %H:%M")
            except (TypeError, ValueError):
                continue
            if pnl != pnl:
                continue
            n += 1
            tot += pnl
            st[(row.get("status") or "").strip()] += 1
            try:
                pr = float(row.get("profit"))
                nprof += 1
                nwin += pr > 0
            except (TypeError, ValueError):
                pass
            if end.year in yr:
                yr[end.year] += pnl
    return {"n_trades": n, "pnl_total": tot, "pnl_per_trade": (tot / n if n else None),
            "win_pct": (100.0 * nwin / nprof if nprof else None), "pnl_year": {str(y): v for y, v in yr.items()},
            "pos_years": [y for y in SCORE_YEARS if yr[y] > 0], "exit_status": dict(st)}


def _t(s):
    return datetime.strptime(s, "%Y%m%d %H:%M")


def year_returns(daily):
    """Loi suat nam (%) tu equity MTM cuoi ngay: eq ngay cuoi nam y / eq ngay cuoi nam y-1 - 1. Thieu nam -> None."""
    last = {}
    for d, e in daily:
        last[int(d[:4])] = float(e)
    out = {}
    for y in SCORE_YEARS:
        ok = y in last and (y - 1) in last and last[y - 1] > 0
        out[str(y)] = (last[y] / last[y - 1] - 1) * 100 if ok else None
    return out


def cluster_stats(pd_path):
    """Mo ta theo CUM tu printDone (1 dong = 1 leg; cac leg cung cum chung (sym, end) - closeOrder chep timeUpdate cho moi
    leg, SIM:1130-1150). Leg 2 cua cum = bac grid 1 (D10J: muc -10 %; NEN: muc -50 %). Khong co trong printDone: gia day
    cum (=> khong dem duoc so cum co gia <= -10 %), tach trailing / time-stop / X14 (status gop), so lan chan vao lenh."""
    cl = collections.OrderedDict()
    for r in _pd_rows(pd_path):
        try:
            st, en, mg, px = _t(r["start"]), _t(r["end"]), float(r["margin"]), float(r["entry"])
        except (KeyError, ValueError, TypeError):
            continue
        cl.setdefault((r.get("sym"), r["end"]), []).append((st, en, mg, px, r.get("status", ""), r.get("funding", "")))
    hold, cap, d2 = [], [], []
    nleg, stc = collections.Counter(), collections.Counter()
    fund, nf = 0.0, 0
    for legs in cl.values():
        legs.sort(key=lambda x: x[0])
        f0 = legs[0]
        hold.append((f0[1] - f0[0]).total_seconds() / 3600.0)
        cap.append(sum(x[2] for x in legs))
        nleg[len(legs)] += 1
        stc[f0[4]] += 1
        for x in legs:
            try:
                fund += float(x[5])
                nf += 1
            except ValueError:
                pass
        if len(legs) >= 2 and f0[3] > 0:
            d2.append((legs[1][3] / f0[3] - 1) * 100)
    d2.sort()
    n = len(cl)
    return {"n_cum": n, "n_leg": sum(len(v) for v in cl.values()),
            "hold_h_mean": (sum(hold) / n if n else None), "cap_cum_mean": (sum(cap) / n if n else None),
            "legs_per_cum": {str(k): v for k, v in sorted(nleg.items())}, "exit_status_cum": dict(stc),
            "funding_sum": (fund if nf else None), "n_cum_leg2": len(d2),
            "leg2_drop_median_pct": (d2[len(d2) // 2] if d2 else None), "leg2_drop_max_pct": (d2[-1] if d2 else None),
            "n_cum_gia_le_10pct": "khong co trong output (printDone khong in gia day cum)"}


def score_one(ks, tag):
    d = out_dir(ks, tag)
    pd = _find(d, "printDone.csv") if os.path.isdir(d) else None
    so = (_find(d, "sim.out") or _find(d, "sim.out.gz")) if os.path.isdir(d) else None
    if not pd or not so:
        return {"tag": tag, "have": False, "why": NA + (" (thieu printDone.csv)" if not pd else " (thieu sim.out)")}
    try:
        r = {"tag": tag, "have": True}
        daily = load_daily_equity(so)
        r.update(equity_metrics(daily))
        r["year_ret"] = year_returns(daily)
        r.update(printdone_stats(pd))
        r.update(margin_proxy(so))
        r["cluster"] = cluster_stats(pd)
        return r
    except (F2BError, OSError, ValueError, ZeroDivisionError) as e:
        return {"tag": tag, "have": False, "why": "LOI tinh: %s" % e}


CRIT_DD_PTS = 2.0   # PREREG_B4 muc 2 (3): maxDD khong sau hon NEN qua 2 diem %
CRIT_YEARS = 3      # muc 2 (4): >= 3 / 4 nam 2022-2025


def _not_ready(rows, cell):
    for s in SEEDS:
        c, b = rows[(cell, s)], rows[(NEN, s)]
        if not b["have"]:
            return "chua co NEN %s" % s
        if not c["have"]:
            return "%s (%s)" % (NA, s)
        if not b["valid"]:
            return "NEN %s chua hop le (parity)" % s
        if not c["valid"]:
            return "o %s chua hop le (%s)" % (s, c.get("state"))
    return None


def _verdict(rows, cell):
    """PREREG_B4 muc 2: DAT <=> o CA 2 seed (so voi NEN cung seed): Calmar > NEN; CAGR > NEN; maxDD >= maxDD NEN - 2 diem;
    loi suat nam > NEN o >= 3 / 4 nam 2022-2025."""
    msg = _not_ready(rows, cell)
    if msg:
        return msg, []
    fails = []
    for s in SEEDS:
        c, b = rows[(cell, s)], rows[(NEN, s)]
        if not c["calmar"] > b["calmar"]:
            fails.append("%s Calmar %.4f <= NEN %.4f" % (s, c["calmar"], b["calmar"]))
        if not c["cagr"] > b["cagr"]:
            fails.append("%s CAGR %.2f%% <= NEN %.2f%%" % (s, c["cagr"], b["cagr"]))
        if not c["maxdd"] >= b["maxdd"] - CRIT_DD_PTS:
            fails.append("%s maxDD %.2f%% sau hon NEN %.2f%% qua %.1f diem" % (s, c["maxdd"], b["maxdd"], CRIT_DD_PTS))
        yc, yb = c.get("year_ret") or {}, b.get("year_ret") or {}
        win = [y for y in SCORE_YEARS if yc.get(str(y)) is not None and yb.get(str(y)) is not None
               and yc[str(y)] > yb[str(y)]]
        if len(win) < CRIT_YEARS:
            fails.append("%s nam loi suat > NEN = %s (%d/4 < %d)" % (s, win, len(win), CRIT_YEARS))
    return ("KHONG DAT" if fails else "DAT"), fails


def _strong(rows, cell):
    """DAT-MANH (them): Calmar o o seed KEM > Calmar NEN o seed TOT; tuong tu CAGR."""
    cs, bs = [rows[(cell, s)] for s in SEEDS], [rows[(NEN, s)] for s in SEEDS]
    notes = []
    for k in ("calmar", "cagr"):
        lo, hi = min(x[k] for x in cs), max(x[k] for x in bs)
        if not lo > hi:
            notes.append("DAT-MANH khong: %s o seed kem %.4f <= NEN seed tot %.4f" % (k, lo, hi))
    return not notes, notes


def verdict_all(rows):
    out = collections.OrderedDict()

    def one(cell):
        v, f = _verdict(rows, cell)
        if v == "DAT":
            ok, notes = _strong(rows, cell)
            return ("DAT-MANH", []) if ok else ("DAT", notes)
        return v, f
    for cell in SINGLE:
        out[cell] = one(cell)
    if all(out[c][0] in ("DAT", "DAT-MANH") for c in SINGLE):
        out[COMBO] = one(COMBO)
    else:
        out[COMBO] = ("KHONG DOC", ["chi doc khi T15G2 va D10J deu DAT (PREREG_B4 muc 1); chi liet ke mo ta"])
    return out


def _f(x, fmt="%.2f"):
    return NA if x is None else ("inf" if x == float("inf") else fmt % x)


def cmd_score(out=None):
    psha = prereg_guard()
    ks = R.GA.ks_mod()
    par = {}
    for s in SEEDS:
        try:
            par[s] = parity_ok(s)
        except (F2BError, OSError, ValueError, KeyError) as e:
            log.warning("parity_ok %s: %s", s, e)
            par[s] = False
    rows = collections.OrderedDict()
    for cell in CELLS:
        for s in SEEDS:
            tag = tag_of(cell, s)
            r = score_one(ks, tag)
            m = _marker(tag) or {}
            if cell == NEN:
                r["state"] = "PARITY_OK" if par[s] else "chua parity"
                r["valid"] = par[s]
            else:
                ok = m.get("cell_check") == "OK" and not m.get("error")
                r["state"] = "OK" if ok else (m.get("error") or ("chua kiem o" if m else "chua push"))
                r["valid"] = ok
            r["dca_scale"] = m.get("dca_scale")
            rows[(cell, s)] = r
    verd = verdict_all(rows)
    out = out or os.path.join(STATE_DIR, "score")
    os.makedirs(out, exist_ok=True)
    js = {"prereg": PREREG, "prereg_sha256": psha, "criteria": "PREREG_B4 muc 2", "parity_ok": par,
          "rows": {"%s|%s" % k: v for k, v in rows.items()},
          "verdict": {c: {"verdict": v, "notes": f} for c, (v, f) in verd.items()},
          "n_dat": sum(1 for c in SINGLE if verd[c][0] in ("DAT", "DAT-MANH"))}
    with open(os.path.join(out, "B4_SCORE.json"), "w") as f:
        json.dump(js, f, indent=1, sort_keys=False, default=str)
    L = ["# B4 score (prereg %s muc 2) - tu output da fetch, khong goi mang" % PREREG,
         "CHI 2 seed => SANG LOC, khong phai kiem dinh thong ke (PREREG_B4 muc 2). IN-SAMPLE 2021-07..2025-12.",
         "maxDD/CAGR/Calmar: equity MTM cuoi ngay (b+unP, sim.out). Loi suat nam = eq cuoi nam / eq cuoi nam truoc - 1.",
         "D10J = BIEN THE JAVA (DCA chi xet o tick co tin hieu thi truong, khop CLOSE) - khong goi la xac nhan / bac bo phep muc cum.",
         "PARITY_OK: %s" % json.dumps(par), "",
         "| o | seed | trang thai | SCALE | n lenh | CAGR % | maxDD % | Calmar | LS 2022 % | LS 2023 % | LS 2024 % | LS 2025 % |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (cell, s), r in rows.items():
        if r["have"]:
            y = r["year_ret"]
            L.append("| %s | %s | %s | %s | %d | %s | %s | %s | %s | %s | %s | %s |" % (
                cell, s, r["state"], r.get("dca_scale") or "-", r["n_trades"], _f(r["cagr"]), _f(r["maxdd"]),
                _f(r["calmar"], "%.3f"), _f(y["2022"]), _f(y["2023"]), _f(y["2024"]), _f(y["2025"])))
        else:
            L.append("| %s | %s | %s | %s | %s |  |  |  |  |  |  |  |" % (cell, s, r["state"], r.get("dca_scale") or "-", r["why"]))
    L += ["", "## Mo ta bat buoc (PREREG_B4 muc 3, khong cham)",
          "Ly do thoat = status leg dau moi cum (STOP_MARKET_DONE ~ trailing; STOP_LOSS_DONE gop time-stop / X14 / khac: khong"
          " tach duoc tu printDone). U proxy = margin dang chay / (b+unP) cuoi ngay (sim.out khong in U). So lan bi chan vao lenh"
          " do het von / slot: khong co trong output. So cum co gia <= -10 %: khong co trong output.",
          "| o | seed | n cum | n lenh (leg) | U TB | U max | giu TB (h) | von TB / cum | funding | cum co leg 2 (bac grid 1) |"
          " drop leg 2 trung vi % | leg / cum | thoat (cum) | PnL 2022 | PnL 2023 | PnL 2024 | PnL 2025 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (cell, s), r in rows.items():
        if not r["have"]:
            continue
        c, py = r["cluster"], r["pnl_year"]
        L.append("| %s | %s | %d | %d | %s | %s | %s | %s | %s | %d / %d | %s | %s | %s | %s | %s | %s | %s |" % (
            cell, s, c["n_cum"], c["n_leg"], _f(r["u_proxy_mean"], "%.3f"), _f(r["u_proxy_max"], "%.3f"),
            _f(c["hold_h_mean"], "%.1f"), _f(c["cap_cum_mean"], "%.0f"), _f(c["funding_sum"], "%.0f"), c["n_cum_leg2"],
            c["n_cum"], _f(c["leg2_drop_median_pct"]), json.dumps(c["legs_per_cum"]),
            ", ".join("%s %d" % kv for kv in sorted(c["exit_status_cum"].items(), key=lambda kv: -kv[1])),
            _f(py["2022"], "%.0f"), _f(py["2023"], "%.0f"), _f(py["2024"], "%.0f"), _f(py["2025"], "%.0f")))
    L += ["", "| o | ket luan | ghi chu / ly do |", "|---|---|---|"]
    for c, (v, fl) in verd.items():
        L.append("| %s | %s | %s |" % (c, v, "; ".join(fl) or "-"))
    L += ["", "So o don DAT (T15G2, D10J): %d / %d" % (js["n_dat"], len(SINGLE))]
    with open(os.path.join(out, "B4_SCORE.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    log.info("SCORE ghi %s (B4_SCORE.md/.json); %s", out, {c: v for c, (v, _x) in verd.items()})
    return js


def cmd_list():
    log.info("%-10s | %-62s | %-30s | %s", "cell", "overrides THEM", "BO", "extra_env")
    for n, c in CELLS.items():
        log.info("%-10s | %-62s | %-30s | %s", n, ",".join("%s=%s" % kv for kv in c.add.items()) or "-",
                 ",".join(c.drop) or "-", json.dumps(c.env) if c.env else "-")
    log.info("tong %d o (3 + NEN) x seed %s; prereg %s; %s = %s (--dca-scale)", len(CELLS), SEEDS, PREREG, SCALE_KEY,
             "|".join(SCALES))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["list", "dry", "smoke", "parity", "push", "status", "fetch", "grid", "score"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--wait", action="store_true", help="parity: cho kernel xong (mac dinh KHONG cho)")
    ap.add_argument("--repush", action="store_true")
    ap.add_argument("--smoke", action="store_true", help="fetch/dry tag smoke")
    ap.add_argument("--max-slots", type=int, default=5)
    ap.add_argument("--dca-scale", default=None, help="o D10J / T15G2D10J: 7.5 | 9.375 (push can scale_decision.json)")
    ap.add_argument("--out", default=None, help="score: thu muc ghi B4_SCORE.md/.json (mac dinh $B4_STATE_DIR/score)")
    a = ap.parse_args(argv)
    need = {"list": 0, "status": 0, "grid": 0, "score": 0, "parity": 1, "dry": 2, "smoke": 2, "push": 2, "fetch": 2}[a.cmd]
    if len(a.args) != need:
        log.error("lenh %s can %d tham so, nhan %s", a.cmd, need, a.args)
        return 2
    try:
        if a.cmd == "list":
            cmd_list()
        elif a.cmd == "status":
            grid_round(a.max_slots, act=False)
        elif a.cmd == "grid":
            grid_round(a.max_slots, act=True, scale=a.dca_scale)
        elif a.cmd == "score":
            cmd_score(a.out)
        elif a.cmd == "parity":
            cmd_parity(a.args[0], wait=a.wait, repush=a.repush)
        elif a.cmd == "dry":
            cmd_dry(a.args[0], a.args[1], smoke=a.smoke, scale=a.dca_scale)
        elif a.cmd == "smoke":
            cmd_smoke(a.args[0], a.args[1], repush=a.repush, scale=a.dca_scale)
        elif a.cmd == "push":
            cmd_push(a.args[0], a.args[1], repush=a.repush, scale=a.dca_scale)
        else:
            cmd_fetch(a.args[0], a.args[1], smoke=a.smoke)
    except F2BError as e:
        log.error("DUNG: %s", e)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
