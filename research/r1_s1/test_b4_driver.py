#!/usr/bin/env python3
"""Unit test b4_driver (KHONG mang). Chay: python3 -m unittest -v test_b4_driver (trong research/r1_s1).
Bang ky vong GO TAY tu PREREG_B4_1129.md muc 1 (doc lap voi CELLS trong driver); tieu chi tu muc 2.
Ham mang kaggle_sim (_api, free_slots, _status, wait, fetch, submit) thay bang GIA LAP; OUTDIR / WORKDIR / STATE tam;
run tham chieu tsx-x14 / r1-a3 symlink (chi doc). git: _git_state gia lap (sach)."""
import collections
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b4_driver as B  # noqa: E402

KS = B.R.GA.ks_mod()
REAL_OUT = KS.OUTDIR
F2B_PUSHED = "/home/ubuntu/kaggle_sim/f2b_state/pushed"
PREREG_SHA_HAND = "019071101777ba04a0f21ee3f3a1a680049d42466101f8eb54fe952e6fc87a85"
HO5_RES = {"ho5_mapper": {"snap_sha256": B.HO5_CFG["want_snap_sha"], "overlay_sha256": B.HO5_CFG["want_ovl_sha"]},
           "ho5_funding": {"snap_sha256": B.HO5_CFG["want_fsnap_sha"], "overlay_sha256": B.HO5_CFG["want_fovl_sha"]}}
WL_HAND = {"SIM_RATE_PROFIT_STOP_MARKET", "SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK", "DCA_GRID_LEVELS", "DCA_GRID_WEIGHTS",
           "DCA_GRID_SCALE"}
T_HAND = {"SIM_RATE_PROFIT_STOP_MARKET": "0.15", "SIM_TS_MAX_GAP": "0.02", "SIM_TS_MAX_GAP_WEAK": "0.02"}
D_HAND = {"DCA_GRID_LEVELS": "-0.10,-0.50,-0.75,-0.90", "DCA_GRID_WEIGHTS": "1,1,1,1,1"}
GAP = ("SIM_TS_MAX_GAP", "SIM_TS_MAX_GAP_WEAK")


def expect_add(cell, scale):
    d = {}
    if cell in ("T15G2", "T15G2D10J"):
        d.update(T_HAND)
    if cell in ("D10J", "T15G2D10J"):
        d.update(D_HAND)
        d["DCA_GRID_SCALE"] = scale
    return d


def md5f(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def ref_res(seed):
    with open(os.path.join(REAL_OUT, "r1-a3-" + seed.lower(), "result.json")) as f:
        return json.load(f)


def ref_printdone(seed):
    return os.path.join(REAL_OUT, "r1-a3-" + seed.lower(), "storage", "printDone.csv")


class NetSpy(Exception):
    pass


class FakePush(object):
    def __init__(self, url):
        self.url = url
        self.version_number = 1


class Base(unittest.TestCase):
    def setUp(self):
        self.calls, self.pushes, self.free, self.status, self.fetch_src = [], [], 0, {}, {}
        self.saved = {nm: getattr(KS, nm) for nm in ("_api", "free_slots", "_status", "wait", "fetch", "submit")}
        self.saved.update(WORKDIR=KS.WORKDIR, OUTDIR=KS.OUTDIR, STATE=B.STATE_DIR, GIT=B._git_state,
                          FSEL=B.fetch_selective)
        self.tmp = tempfile.mkdtemp(prefix="b4_test_")
        KS.WORKDIR = os.path.join(self.tmp, "work")
        KS.OUTDIR = os.path.join(self.tmp, "out")
        os.makedirs(KS.WORKDIR)
        os.makedirs(KS.OUTDIR)
        for s in ("a1", "s7"):
            for t in ("tsx-x14-", "r1-a3-"):
                os.symlink(os.path.join(REAL_OUT, t + s), os.path.join(KS.OUTDIR, t + s))
        B.STATE_DIR = os.path.join(self.tmp, "state")
        B._A3_SHA["v"] = ref_res("A1")["r1_a3"]["bins_sha256"]
        B._git_state = lambda: ("/top", "a" * 40, "")
        me = self

        class Api(object):
            def kernels_push(self, folder):
                me.calls.append("kernels_push")
                me.pushes.append(os.path.basename(folder))
                return FakePush(folder)

        def _api():
            me.calls.append("_api")
            return Api()

        def free_slots():
            me.calls.append("free_slots")
            return me.free

        def _status(ref):
            me.calls.append("_status")
            return me.status.get(ref, "RUNNING")

        def wait(refs, **k):
            me.calls.append("wait")
            return {r: "COMPLETE" for r in refs}

        def fetch(tag, out_dir=None):
            me.calls.append("ks.fetch")
            raise NetSpy("ks.fetch")

        def fsel(ks, tag, dest):
            me.calls.append("fetch")
            os.makedirs(dest, exist_ok=True)
            me.fetch_src[tag](dest)
            pd = os.path.join(dest, "storage", "printDone.csv")
            rj = os.path.join(dest, "result.json")
            res = None
            if os.path.exists(rj):
                with open(rj) as f:
                    res = json.load(f)
            return {"ref": KS.kernel_ref(tag), "dir": dest, "print_done": pd if os.path.exists(pd) else None,
                    "sim_out": None, "result": res, "log": None}

        def submit(*a, **k):
            me.calls.append("submit")
            raise NetSpy("submit")
        for nm, fn in (("_api", _api), ("free_slots", free_slots), ("_status", _status), ("wait", wait),
                       ("fetch", fetch), ("submit", submit)):
            setattr(KS, nm, fn)
        B.fetch_selective = fsel

    def tearDown(self):
        for nm in ("_api", "free_slots", "_status", "wait", "fetch", "submit"):
            setattr(KS, nm, self.saved[nm])
        KS.WORKDIR, KS.OUTDIR = self.saved["WORKDIR"], self.saved["OUTDIR"]
        B.STATE_DIR, B._git_state = self.saved["STATE"], self.saved["GIT"]
        B.fetch_selective = self.saved["FSEL"]
        shutil.rmtree(self.tmp, ignore_errors=True)

    def nen_src(self, seed):
        def w(dest):
            os.makedirs(os.path.join(dest, "storage"), exist_ok=True)
            pd = os.path.join(dest, "storage", "printDone.csv")
            shutil.copyfile(ref_printdone(seed), pd)
            rr = ref_res(seed)
            res = {"tag": B.tag_of("NEN", seed), "ok": True, "java_rc": rr["java_rc"], "n_trades": rr["n_trades"],
                   "jar_sha256": rr["jar_sha256"], "r1_a3": {"md5_printdone": md5f(pd)}}
            res.update(HO5_RES)
            with open(os.path.join(dest, "result.json"), "w") as f:
                json.dump(res, f)
        return w

    def make_parity(self, seed):
        self.free = 5
        tag = B.tag_of("NEN", seed)
        self.fetch_src[tag] = self.nen_src(seed)
        B.cmd_parity(seed)
        self.status[KS.kernel_ref(tag)] = "COMPLETE"
        self.assertTrue(B.cmd_parity(seed))
        self.assertTrue(B.parity_ok(seed))
        del self.calls[:], self.pushes[:]
        self.free = 0

    def write_decision(self, scale):
        os.makedirs(B.STATE_DIR, exist_ok=True)
        with open(B.scale_file(), "w") as f:
            json.dump({"dca_scale": scale, "by": "test"}, f)


class TestTable(Base):
    def test_cells_exact_prereg(self):
        self.assertEqual(list(B.CELLS), ["T15G2", "D10J", "T15G2D10J", "NEN"])
        for cell in B.CELLS:
            c = B.resolve_cell(cell, "7.5")
            self.assertEqual(c.add, expect_add(cell, "7.5"), cell)
            self.assertEqual(set(c.drop), set(GAP) if cell.startswith("T15G2") else set(), cell)
            self.assertEqual(c.env, {}, cell)

    def test_whitelist_exact(self):
        self.assertEqual(set(B.WL_ADD), WL_HAND)
        self.assertEqual(set(B.WL_DROP), set(GAP))
        self.assertEqual(set(B.WL_ENV), set())
        self.assertEqual(B.SCALES, ("7.5", "9.375"))

    def test_overlay_each_cell_each_seed(self):
        for seed in ("A1", "S7"):
            base = {k: str(v) for k, v in ref_res(seed)["overrides"].items()}
            for cell in B.CELLS:
                for scale in (("7.5", "9.375") if B.needs_scale(cell) else (None,)):
                    b = B.build_f2b(seed, cell, write=False, scale=scale)
                    want = {k: v for k, v in base.items() if k not in b["cobj"].drop}
                    want.update(expect_add(cell, scale))
                    got = {k: str(v) for k, v in b["cfg"]["overrides"].items()}
                    self.assertEqual(got, want, (cell, seed, scale))
                    self.assertEqual(b["cfg"]["extra_env"], {})
                    self.assertEqual(b["cfg"]["jar_ds"], "sim-jar-tsx")
                    self.assertTrue(B.check_f2b(b))
        self.assertNotIn("kernels_push", self.calls)

    def test_gap_r1a3_really_replaced(self):
        b = B.build_f2b("A1", "T15G2", write=False)
        self.assertEqual(str(ref_res("A1")["overrides"]["SIM_TS_MAX_GAP"]), "0.03")
        self.assertEqual(b["cfg"]["overrides"]["SIM_TS_MAX_GAP"], "0.02")
        self.assertEqual(b["cfg"]["overrides"]["SIM_TS_MAX_GAP_WEAK"], "0.02")

    def test_scale_param_required(self):
        for cell in ("D10J", "T15G2D10J"):
            with self.assertRaises(B.ScaleMissing):
                B.build_f2b("A1", cell, write=False)
            with self.assertRaises(B.F2BError):
                B.build_f2b("A1", cell, write=False, scale="8")
        B.build_f2b("A1", "T15G2", write=False)


class TestGuards(Base):
    def _errs(self, b):
        with self.assertRaises(B.F2BError) as cm:
            B.check_f2b(b)
        return cm.exception.errs

    def test_foreign_key_rejected(self):
        b = B.build_f2b("A1", "T15G2", write=False)
        b["cfg"]["overrides"]["SIM_PRE_ARM_SL"] = "-0.10"
        self.assertTrue(any(e.startswith("(b) key them ngoai whitelist") for e in self._errs(b)))

    def test_r1a3_value_change_rejected(self):
        b = B.build_f2b("A1", "D10J", write=False, scale="7.5")
        b["cfg"]["overrides"]["SELECTOR_RANK_TOPK"] = 16
        self.assertTrue(any(e.startswith("(a)") or e.startswith("(b) key r1-a3") for e in self._errs(b)))

    def test_tampered_cell_rejected(self):
        b = B.build_f2b("A1", "T15G2", write=False)
        b["cobj"] = B.Cell(dict(b["cobj"].add, SIM_RATE_PROFIT_STOP_MARKET="0.20"), b["cobj"].drop, {})
        self.assertTrue(any("khac bang PREREG_B4" in e for e in self._errs(b)))

    def test_env_rejected(self):
        b = B.build_f2b("A1", "T15G2", write=False)
        b["cfg"]["extra_env"] = {"WFO_DISABLE_DCA": "1"}
        self.assertTrue(any(e.startswith("(c)") for e in self._errs(b)))

    def test_d10j_push_needs_decision(self):
        self.free = 5
        for cell in ("D10J", "T15G2D10J"):
            b = B.build_f2b("A1", cell, scale="7.5")
            with self.assertRaises(B.ScaleMissing):
                B._push(b)
        self.write_decision("9.375")
        with self.assertRaises(B.ScaleMissing):
            B._push(B.build_f2b("A1", "D10J", scale="7.5"))
        self.assertNotIn("kernels_push", self.calls)
        self.write_decision("7.5")
        B._push(B.build_f2b("A1", "D10J", scale="7.5"))
        self.assertEqual(self.pushes, [KS.slug("b4-D10J-a1")])
        m = B._marker("b4-D10J-a1")
        self.assertEqual(m["dca_scale"], "7.5")
        self.assertEqual(m["prereg_sha256"], PREREG_SHA_HAND)

    def test_cmd_push_needs_parity(self):
        self.free = 5
        self.write_decision("7.5")
        with self.assertRaises(B.ParityMissing):
            B.cmd_push("T15G2", "A1")
        self.assertNotIn("kernels_push", self.calls)

    def test_smoke_without_decision(self):
        self.free = 5
        with self.assertRaises(B.ScaleMissing):
            B.cmd_smoke("T15G2D10J", "A1")
        B.cmd_smoke("T15G2D10J", "A1", scale="7.5")
        self.assertEqual(self.pushes, [KS.slug("b4-smk-T15G2D10J-a1")])

    def test_grid_skips_d10j_until_decision(self):
        self.make_parity("A1")
        self.make_parity("S7")
        self.free = 5
        B.grid_round(5, act=True, scale=None)
        self.assertEqual(sorted(self.pushes), sorted(KS.slug(B.tag_of("T15G2", s)) for s in ("A1", "S7")))
        del self.pushes[:]
        self.write_decision("7.5")
        B.grid_round(5, act=True, scale="9.375")
        self.assertEqual(self.pushes, [])
        B.grid_round(5, act=True, scale="7.5")
        self.assertEqual(self.pushes, [KS.slug(B.tag_of(c, s)) for c, s in
                                       (("D10J", "A1"), ("D10J", "S7"), ("T15G2D10J", "A1"))])

    def test_tags_b4_not_f2b(self):
        old = set(fn[:-5].lower() for fn in os.listdir(F2B_PUSHED)) if os.path.isdir(F2B_PUSHED) else set()
        self.assertTrue(old)
        for cell in B.CELLS:
            for s in B.SEEDS:
                for sm in ((False, True) if cell != "NEN" else (False,)):
                    t = B.tag_of(cell, s, sm)
                    self.assertTrue(t.startswith("b4-smk-" if sm else "b4-"), t)
                    self.assertNotIn(t.lower(), old)
                    self.assertTrue(KS.slug(t).startswith("b4-"), KS.slug(t))
        self.assertEqual(B.STATE_DIR if False else self.saved["STATE"], "/home/ubuntu/kaggle_sim/b4_state")

    def test_prereg_sha(self):
        self.assertEqual(B.PREREG_SHA256, PREREG_SHA_HAND)
        self.assertEqual(B.prereg_guard(), PREREG_SHA_HAND)
        old = B.PREREG_SHA256
        try:
            B.PREREG_SHA256 = "0" * 64
            with self.assertRaises(B.F2BError):
                B.prereg_guard()
            self.free = 5
            with self.assertRaises(B.F2BError):
                B._push(B.build_f2b("A1", "T15G2"))
            self.assertNotIn("kernels_push", self.calls)
        finally:
            B.PREREG_SHA256 = old

    def test_dry_no_network(self):
        B.cmd_dry("T15G2D10J", "S7", scale="9.375")
        self.assertEqual([c for c in self.calls if c in ("kernels_push", "_api", "fetch", "submit")], [])


def row(calmar, cagr, maxdd, yr, have=True, valid=True):
    return {"have": have, "valid": valid, "state": "OK", "calmar": calmar, "cagr": cagr, "maxdd": maxdd,
            "year_ret": {str(y): v for y, v in zip(B.SCORE_YEARS, yr)}}


NEN_A = row(2.21, 37.2, -16.9, (10, 20, 30, 40))
NEN_S = row(2.02, 35.7, -17.7, (10, 20, 30, 40))
GOOD = (11, 21, 31, 39)


def rows_of(cells):
    r = collections.OrderedDict()
    r[("NEN", "A1")], r[("NEN", "S7")] = NEN_A, NEN_S
    for c in ("T15G2", "D10J", "T15G2D10J"):
        a, s = cells.get(c, (row(1.0, 10, -30, (0, 0, 0, 0)), row(1.0, 10, -30, (0, 0, 0, 0))))
        r[(c, "A1")], r[(c, "S7")] = a, s
    return r


class TestScore(unittest.TestCase):
    def test_better_both_seeds_dat(self):
        r = rows_of({"T15G2": (row(2.3, 38, -17, GOOD), row(2.1, 36, -18, GOOD))})
        self.assertEqual(B._verdict(r, "T15G2"), ("DAT", []))

    def test_better_one_seed_khong(self):
        r = rows_of({"T15G2": (row(2.3, 38, -17, GOOD), row(2.0, 36, -18, GOOD))})
        self.assertEqual(B._verdict(r, "T15G2")[0], "KHONG DAT")
        r = rows_of({"T15G2": (row(2.3, 38, -17, GOOD), row(2.1, 35.0, -18, GOOD))})
        self.assertEqual(B._verdict(r, "T15G2")[0], "KHONG DAT")

    def test_maxdd_tolerance(self):
        r = rows_of({"T15G2": (row(2.3, 38, -16.9 - 2.1, GOOD), row(2.1, 36, -18, GOOD))})
        v, f = B._verdict(r, "T15G2")
        self.assertEqual(v, "KHONG DAT")
        self.assertTrue(any("maxDD" in x for x in f))
        r = rows_of({"T15G2": (row(2.3, 38, -16.9 - 1.9, GOOD), row(2.1, 36, -17.7 - 2.0, GOOD))})
        self.assertEqual(B._verdict(r, "T15G2")[0], "DAT")

    def test_years(self):
        r = rows_of({"T15G2": (row(2.3, 38, -17, (11, 21, 29, 39)), row(2.1, 36, -18, GOOD))})
        self.assertEqual(B._verdict(r, "T15G2")[0], "KHONG DAT")
        r = rows_of({"T15G2": (row(2.3, 38, -17, (11, 21, 31, None)), row(2.1, 36, -18, GOOD))})
        self.assertEqual(B._verdict(r, "T15G2")[0], "DAT")

    def test_not_ready(self):
        r = rows_of({"T15G2": (row(2.3, 38, -17, GOOD), row(2.1, 36, -18, GOOD, valid=False))})
        self.assertTrue(B._verdict(r, "T15G2")[0].startswith("o S7 chua hop le"))

    def test_dat_manh(self):
        r = rows_of({"T15G2": (row(2.3, 38, -17, GOOD), row(2.25, 37.5, -18, GOOD)),
                     "D10J": (row(2.3, 38, -17, GOOD), row(2.1, 36, -18, GOOD))})
        va = B.verdict_all(r)
        self.assertEqual(va["T15G2"][0], "DAT-MANH")
        self.assertEqual(va["D10J"][0], "DAT")
        self.assertTrue(any("DAT-MANH khong" in x for x in va["D10J"][1]))
        r2 = rows_of({"T15G2": (row(2.3, 38, -17, GOOD), row(2.25, 37.1, -18, GOOD))})
        self.assertEqual(B.verdict_all(r2)["T15G2"][0], "DAT")

    def test_combo_khong_doc(self):
        best = (row(3, 50, -15, GOOD), row(3, 50, -15, GOOD))
        r = rows_of({"T15G2": best, "T15G2D10J": best})
        self.assertEqual(B.verdict_all(r)["T15G2D10J"][0], "KHONG DOC")
        r = rows_of({"T15G2": best, "D10J": best, "T15G2D10J": best})
        self.assertEqual(B.verdict_all(r)["T15G2D10J"][0], "DAT-MANH")

    def test_year_returns(self):
        d = [("20211231", 100), ("20220601", 50), ("20221231", 110), ("20231231", 121), ("20241231", 121),
             ("20251231", 60.5)]
        y = B.year_returns(d)
        self.assertAlmostEqual(y["2022"], 10.0)
        self.assertAlmostEqual(y["2023"], 10.0)
        self.assertAlmostEqual(y["2024"], 0.0)
        self.assertAlmostEqual(y["2025"], -50.0)
        self.assertIsNone(B.year_returns(d[1:])["2022"])


PD_HEAD = "sym,side,entry,status,start,end,level,margin,pnl,funding\n"


class TestPrintDone(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="b4_test_pd_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def w(self, name, rows):
        p = os.path.join(self.tmp, name)
        with open(p, "w") as f:
            f.write(PD_HEAD + "".join(r + "\n" for r in rows))
        return p

    def test_cluster_stats(self):
        p = self.w("pd.csv", ["X,BUY,1.0,STOP_MARKET_DONE,20220101 00:00,20220105 00:00,BIG_DOWN,10,1,-1",
                              "X,BUY,0.9,STOP_MARKET_DONE,20220102 00:00,20220105 00:00,DCA_LEVEL1,10,1,",
                              "Y,BUY,2.0,STOP_LOSS_DONE,20220101 00:00,20220101 12:00,PREDICT_SYMBOL_TRADE,20,-1,0.5"])
        c = B.cluster_stats(p)
        self.assertEqual((c["n_cum"], c["n_leg"], c["n_cum_leg2"]), (2, 3, 1))
        self.assertAlmostEqual(c["hold_h_mean"], 54.0)
        self.assertAlmostEqual(c["cap_cum_mean"], 20.0)
        self.assertAlmostEqual(c["leg2_drop_median_pct"], -10.0, places=4)
        self.assertAlmostEqual(c["funding_sum"], -0.5)
        self.assertEqual(c["exit_status_cum"], {"STOP_MARKET_DONE": 1, "STOP_LOSS_DONE": 1})
        self.assertIn("khong co trong output", c["n_cum_gia_le_10pct"])

    def test_first_leg_ratios(self):
        ref = self.w("ref.csv", ["A,BUY,1,X,20210709 05:16,20210710 00:37,P,700,0,",
                                 "B,BUY,1,X,20210709 05:29,20210716 05:30,P,600,0,",
                                 "C,BUY,1,X,20210711 05:29,20210716 05:30,P,500,0,"])
        sm = self.w("sm.csv", ["A,BUY,1,X,20210709 05:16,20210712 00:37,P,700,0,",
                               "B,BUY,1,X,20210709 05:29,20210716 05:30,P,750,0,",
                               "C,BUY,1,X,20210711 05:29,20210716 05:30,P,500,0,"])
        cut, rat = B.first_leg_ratios(sm, ref)
        self.assertEqual(cut, "20210710 00:37")
        self.assertEqual([(x[0], round(x[4], 4)) for x in rat], [("A", 1.0), ("B", 1.25)])


class TestSmokeCheck(Base):
    def mk(self, props, sm_margin="700"):
        d = os.path.join(self.tmp, "smk")
        os.makedirs(os.path.join(d, "storage"))
        os.makedirs(os.path.join(d, "logs"))
        jar = ref_res("A1")["jar_sha256"]
        with open(os.path.join(d, "logs", "full.log"), "w") as f:
            f.write("Loaded Symbol Mapper: 863 symbols from SNAPSHOT x\nINFO JAR_SHA256=%s\n" % jar)
            f.write("".join(x + "\n" for x in B.OVL_REQUIRED))
        with open(os.path.join(d, "prof_run.properties"), "w") as f:
            f.write("".join("%s=%s\n" % kv for kv in props.items()))
        pd = os.path.join(d, "storage", "printDone.csv")
        with open(pd, "w") as f:
            f.write(PD_HEAD + "A,BUY,1,X,20210709 05:16,20210710 00:37,P,%s,0,\n" % sm_margin)
        ref = os.path.join(self.tmp, "ref.csv")
        with open(ref, "w") as f:
            f.write(PD_HEAD + "A,BUY,1,X,20210709 05:16,20210711 00:37,P,700,0,\n")
        res = {"tag": "b4-smk-T15G2D10J-a1", "ok": True, "java_rc": 1, "jar_sha256": jar, "symbol_mapper": 863}
        res.update(HO5_RES)
        return {"dir": d, "print_done": pd, "result": res}, jar, ref

    def props(self, **kw):
        p = dict(B.resolve_cell("T15G2D10J", "7.5").add, DCA_GRID_ENABLED="true", SIM_FIX_B2="true", SIM_F_BASE="0.015")
        p.update(kw)
        return {k: v for k, v in p.items() if v is not None}

    def test_good(self):
        fr, jar, ref = self.mk(self.props())
        fails, info = B.smoke_check("T15G2D10J", fr, jar, ref, "7.5")
        self.assertEqual(fails, [])
        self.assertEqual((info["FIX_B2_hieu_luc"], info["scale_goi_y"], info["n_leg_doi_chieu"]), (True, "7.5", 1))
        self.assertIn("mac dinh 0.60", info["SIM_U_MAX"])

    def test_wrong_arm_fails(self):
        fr, jar, ref = self.mk(self.props(SIM_RATE_PROFIT_STOP_MARKET="0.07"))
        fails, _ = B.smoke_check("T15G2D10J", fr, jar, ref, "7.5")
        self.assertTrue(any("SIM_RATE_PROFIT_STOP_MARKET" in x for x in fails))

    def test_fix_b2_false_needs_9375(self):
        fr, jar, ref = self.mk(self.props(SIM_FIX_B2="false"))
        fails, info = B.smoke_check("T15G2D10J", fr, jar, ref, "7.5")
        self.assertEqual(info["scale_goi_y"], "9.375")
        self.assertTrue(any("khong khop FIX_B2" in x for x in fails))

    def test_fix_b2_default_true(self):
        fr, jar, ref = self.mk(self.props(SIM_FIX_B2=None))
        fails, info = B.smoke_check("T15G2D10J", fr, jar, ref, "7.5")
        self.assertEqual((fails, info["FIX_B2_hieu_luc"]), ([], True))

    def test_leg_size_mismatch_fails(self):
        fr, jar, ref = self.mk(self.props(), sm_margin="875")
        fails, _ = B.smoke_check("T15G2D10J", fr, jar, ref, "7.5")
        self.assertTrue(any("lech margin NEN" in x for x in fails))


if __name__ == "__main__":
    unittest.main()
