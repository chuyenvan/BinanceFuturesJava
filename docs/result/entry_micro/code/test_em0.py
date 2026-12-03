#!/usr/bin/env python3
"""test_em0.py -- unit test (assert) cho EM0: quy uoc ky, cum, fill, F nhan qua (V5), int64/cutoff.
Chay: python3 code/test_em0.py
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/ubuntu/claude_master/w3/emicro/code")
import em0_common as C  # noqa: E402
import em0_flow as FLOW  # noqa: E402
import em0_timing as TIM  # noqa: E402

def test_period():
    def ms(y, mo, d, h=0, mi=0):
        return int(pd.Timestamp("%04d-%02d-%02d %02d:%02d" % (y, mo, d, h, mi)).tz_localize("Asia/Ho_Chi_Minh")
                   .timestamp() * 1000)
    assert C.period_of(ms(2021, 7, 1)) == "2021H2"
    assert C.period_of(ms(2021, 12, 31, 23, 59)) == "2021H2"
    assert C.period_of(ms(2022, 1, 1)) == "2022"
    assert C.period_of(ms(2024, 6, 15, 23, 59)) == "2024H1"
    assert C.period_of(ms(2024, 6, 16)) is None
    assert C.T_DEV == ms(2024, 6, 16)
    return True


def test_utc_handcheck():
    """3 vi du kiem tay GMT+7 vs UTC."""
    ex = []
    for st in ("2021-07-09 07:41", "2022-03-14 00:00", "2024-06-15 23:59"):
        t = int(pd.Timestamp(st).tz_localize("Asia/Ho_Chi_Minh").timestamp() * 1000)
        utc = pd.Timestamp(t, unit="ms", tz="UTC")
        assert utc.tz_convert("Asia/Ho_Chi_Minh") == pd.Timestamp(st).tz_localize("Asia/Ho_Chi_Minh")
        assert utc.hour == (int(st[11:13]) - 7) % 24
        ex.append(dict(gmt7=st, s_ms=t, utc=str(utc), utc_plus7=str(utc.tz_convert("Asia/Ho_Chi_Minh"))))
    return ex


def test_cluster_real():
    L = pd.read_parquet(C.OUT + "/legs.parquet")
    g = L.groupby(["seed", "sym", "e_ms"])["is_first"].sum()
    assert (g == 1).all(), "moi cum phai co dung 1 chan dau"
    assert not L[L["is_first"] & (L["level"] == "DCA_LEVEL1")].shape[0], "DCA khong duoc la chan dau"
    return dict(n_clusters=int(len(g)), n_first=int(L["is_first"].sum()))


def test_fill():
    s = 1_700_000_000_000
    # ok: 3 print tai +250ms, +500ms, +750ms, gia 100, du notional
    t = np.array([s + 250, s + 500, s + 750, s + 1000], np.int64)
    p = np.array([100.0, 100.0, 100.0, 100.0])
    q = np.array([5.0, 5.0, 5.0, 5.0])
    m = np.array([False, False, False, False])
    P, f = TIM.fill(t, p, q, m, s + 250, 400.0)
    assert f == "ok" and abs(P - 100.0) < 1e-9
    # thin: chi co print tai +5000ms
    t2 = np.array([s + 5000], np.int64); p2 = np.array([101.0]); q2 = np.array([100.0]); m2 = np.array([False])
    P2, f2 = TIM.fill(t2, p2, q2, m2, s + 0, 500.0)
    assert f2 == "thin" and abs(P2 - 101.0) < 1e-9
    # short: khong du notional trong 30s -> phan thieu o gia cao nhat
    t3 = np.array([s + 1000, s + 2000], np.int64); p3 = np.array([100.0, 110.0])
    q3 = np.array([1.0, 1.0]); m3 = np.array([False, False])
    P3, f3 = TIM.fill(t3, p3, q3, m3, s, 300.0)   # F=210, N=300
    assert f3 == "short"
    assert abs(P3 - 300.0 / (2.0 + 90.0 / 110.0)) < 1e-9
    # noprint
    m4 = np.array([True, True])
    P4, f4 = TIM.fill(t3, p3, q3, m4, s, 300.0)
    assert f4 == "noprint" and np.isnan(P4)
    # chi print taker-mua moi duoc dung
    m5 = np.array([True, False]); q5 = np.array([100.0, 2.0])
    P5, f5 = TIM.fill(t3, p3, q5, m5, s, 300.0)
    assert f5 == "short" and abs(P5 - 110.0) < 1e-9
    return True


def synth_K(s):
    n = 10095
    t = s - 10094 * C.MN + np.arange(n, dtype=np.int64) * C.MN
    rng = np.random.default_rng(7)
    q = 1000.0 + rng.random(n) * 100.0
    tbq = 300.0 + rng.random(n) * 50.0
    c = 10.0 + rng.random(n)
    return dict(t=t, c=c, q=q, tbq=tbq)


def v5_causality():
    """Chen gia tri cuc lon vao nen M+1: F1/F2 khong doi."""
    s = 1_700_000_000_000
    K0 = synth_K(s)
    F1a, F2a, _ = FLOW.flow_feat(K0, s)
    # chen nen M+1 (open_time = s+60s) voi gia tri cuc lon
    K1 = {k: v.copy() for k, v in K0.items()}
    K1["t"] = np.append(K1["t"], s + C.MN)
    K1["c"] = np.append(K1["c"], 1e12)
    K1["q"] = np.append(K1["q"], 1e15)
    K1["tbq"] = np.append(K1["tbq"], 0.0)
    F1b, F2b, det = FLOW.flow_feat(K1, s)
    same = bool(np.isfinite(F1a) and np.isclose(F1a, F1b, rtol=0, atol=1e-15)
                and np.isfinite(F2a) and np.isclose(F2a, F2b, rtol=0, atol=1e-15))
    # kiem them: F1 dung cong thuc tren 15 nen cuoi
    i0 = np.searchsorted(K0["t"], s - 14 * C.MN)
    f1man = 1 - 2 * K0["tbq"][i0:i0 + 15].sum() / K0["q"][i0:i0 + 15].sum()
    assert abs(f1man - F1a) < 1e-12
    return dict(pass_=bool(same), F1=float(F1a), F2=float(F2a), F1_after=float(F1b), F2_after=float(F2b))


def test_int64():
    L = pd.read_parquet(C.OUT + "/legs.parquet")
    assert L["s_ms"].dtype == np.int64
    assert int(L["s_ms"].max()) < C.T_DEV < C.T_MARKET_MAX
    ev = pd.read_parquet(C.OUT + "/events.parquet")
    assert ev["s_ms"].dtype == np.int64
    assert (L["s_ms"] % C.MN == 0).all(), "s_ms phai la moc phut"
    assert (ev["s_ms"] % C.MN == 0).all(), "s_ms phai la moc phut"
    return True


def main():
    test_period()
    ex = test_utc_handcheck()
    cr = test_cluster_real()
    test_fill()
    v5 = v5_causality()
    test_int64()
    assert v5["pass_"], "V5 FAIL"
    print("ALL TESTS PASS")
    print("utc examples:", ex)
    print("cluster:", cr)
    print("V5:", v5)
    return v5


if __name__ == "__main__":
    main()
