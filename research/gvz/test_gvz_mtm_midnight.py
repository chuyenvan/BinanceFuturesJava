"""Unit test MTM_FIX_1206: chan ket thuc DUNG 00:00 UTC trong gvz_mtm (v1 = _work_vision lich su, v2 = _work_vision_v2).

Du lieu tong hop (khong doc printDone/gia that): 2 sym gia tuyen tinh theo phut, 2 tag. So equity phut cua R.run_mtm
voi "oracle" truc tiep: equity(m) = CAP0 + sum pnl(te <= m) + sum q*(close(m) - entry) (start <= m < te).
Chay: python3 -m pytest -q research/gvz/test_gvz_mtm_midnight.py  (hoac python3 <file> neu khong co pytest)."""
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gvz_mtm as MT  # noqa: E402

R = MT.R
log = logging.getLogger("test_gvz_mtm_midnight")
H7 = pd.Timedelta(hours=7)
DAY0 = pd.Timestamp(R.DAY0)
PX0 = {"AAAUSDT": 100.0, "BBBUSDT": 50.0}
SLOPE = {"AAAUSDT": 0.001, "BBBUSDT": -0.0005}


def px(sym, ms):
    """gia tong hop theo phut tuyet doi (float32 nhu nguon that)."""
    mi = (np.asarray(ms, np.int64) - int(DAY0.value // 10 ** 6)) // 60000
    return (PX0[sym] + SLOPE[sym] * (mi % 100000)).astype(np.float32)


def fake_month_close(ym):
    a = pd.Timestamp(ym + "-01")
    t0, t1 = int(a.value // 10 ** 6), int((a + pd.offsets.MonthBegin(1)).value // 10 ** 6)
    ts = np.arange(t0, t1, 60000, dtype=np.int64)
    return {s: (ts, px(s, ts)) for s in PX0}


def leg(sym, s_utc, e_utc, q, entry, pnl):
    """ts/te tren truc printDone (+07)."""
    return dict(sym=sym[:-4], ts=pd.Timestamp(s_utc) + H7, te=pd.Timestamp(e_utc) + H7, quantity=q, entry=entry,
                pnl=pnl, margin=q * entry, notional=q * entry)


LEGS = {
    # t1: L1 ket thuc DUNG 00:00 UTC 2022-01-04; L2 trong ngay; L3 bat dau dung 00:00 UTC
    "t1": pd.DataFrame([leg("AAAUSDT", "2022-01-02 10:00", "2022-01-04 00:00", 2.0, 99.0, 50.0),
                        leg("BBBUSDT", "2022-01-03 05:00", "2022-01-03 12:00", 3.0, 51.0, -20.0),
                        leg("AAAUSDT", "2022-01-04 00:00", "2022-01-05 06:00", 1.0, 101.0, 7.0)]),
    # t2: chan duy nhat cua ngay 2022-01-06 la chan ket thuc 00:00 UTC (tag vang mat khoi 'need' ngay do o v1)
    "t2": pd.DataFrame([leg("BBBUSDT", "2022-01-01 03:00", "2022-01-01 09:00", 1.0, 50.0, 3.0),
                        leg("BBBUSDT", "2022-01-05 20:00", "2022-01-06 00:00", 4.0, 49.0, -11.0)]),
}
MIDNIGHT = {("t1", "2022-01-04"): 50.0, ("t2", "2022-01-06"): -11.0}


class RecState:
    def __init__(self):
        self.rec = {}

    def feed(self, m_global, eq):
        self.rec[int(m_global)] = np.asarray(eq["legacy"], float).copy()


def run(fix):
    saved = (R.MTMState, R._mtm_result, R._work, MT.month_close)
    try:
        R.MTMState = RecState
        R._mtm_result = lambda st: {"rec": st.rec, "legacy": {}}
        MT.month_close = fake_month_close
        MT.use_fix_midnight(fix)
        return R.run_mtm({t: d.copy() for t, d in LEGS.items()}, workers=1, chunk=3)
    finally:
        R.MTMState, R._mtm_result, R._work, MT.month_close = saved


def oracle(tag, m_global):
    d = R.load_legs_minute(LEGS[tag])
    m = int(m_global) + np.arange(1440)
    ms = int(DAY0.value // 10 ** 6) + m.astype(np.int64) * 60000
    e = np.full(1440, float(R.CAP0))
    for _, r in d.iterrows():
        e += np.where(r["m1"] <= m, r["pnl"], 0.0)
        o = (r["m0"] <= m) & (m < r["m1"])
        e += np.where(o, r["quantity"] * (px(r["sym"] + "USDT", ms).astype(float) - r["entry"]), 0.0)
    return e


def day_of(m_global):
    return (DAY0 + pd.Timedelta(minutes=int(m_global))).strftime("%Y-%m-%d")


def test_v2_matches_oracle():
    out = run(True)
    worst = 0.0
    for tag in LEGS:
        for mg, eq in out[tag]["rec"].items():
            worst = max(worst, float(np.abs(eq - oracle(tag, mg)).max()))
    log.info("v2 vs oracle max|d| = %.2e", worst)
    assert worst < 1e-2


def test_v1_reproduces_bug_exactly_on_midnight_day():
    out = run(False)
    for tag in LEGS:
        for mg, eq in out[tag]["rec"].items():
            gap = eq - oracle(tag, mg)
            exp = -MIDNIGHT.get((tag, day_of(mg)), 0.0)
            assert np.abs(gap - exp).max() < 1e-2, (tag, day_of(mg), float(gap.min()), float(gap.max()), exp)


def test_v1_v2_bit_identical_on_other_days():
    a, b = run(False), run(True)
    n_same = 0
    for tag in LEGS:
        assert a[tag]["rec"].keys() == b[tag]["rec"].keys()
        for mg in a[tag]["rec"]:
            if (tag, day_of(mg)) in MIDNIGHT:
                assert not np.array_equal(a[tag]["rec"][mg], b[tag]["rec"][mg])
            else:
                assert np.array_equal(a[tag]["rec"][mg], b[tag]["rec"][mg])
                n_same += 1
    assert n_same > 0


def test_default_is_v1():
    import importlib
    assert R._work is MT._work_vision or R._work is MT._work_vision_v2
    MT.use_fix_midnight(False)
    assert R._work is MT._work_vision
    assert importlib.import_module("gvz_mtm")._work_vision is MT._work_vision


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout, force=True)
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                log.info("PASS %s", name)
            except AssertionError as ex:
                fails += 1
                log.error("FAIL %s %r", name, ex)
    log.info("%d test FAIL", fails)
    sys.exit(1 if fails else 0)
