"""Kiem gia thuyet: gvz/reset_rule_score._work bo sot chan ket thuc DUNG 00:00 UTC trong ngay do (sub: m1 > base; prefix: te_day < day)."""
import json, logging, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a1_recompute as A
L = logging.getLogger("bug")
J = json.load(open("/home/ubuntu/claude_master/vz_e1_wt/docs/result/wave_taper/WT_SCORE_scorewt_raw.json"))
tags = ["tsx-x14-%s" % s for s in A.SEEDS] + ["%s-%s" % (p, s) for p in A.ARMS.values() for s in A.SEEDS]
legs = {}; syms = set(); need = {}
n00 = {}
for t in tags:
    lg = A.load_legs(t)[0]
    legs[t] = lg
    n00[t] = sum(1 for l in lg if l["e"] % 1440 == 0 and l["e"] != A.CUT_UTC_MIN)
    syms |= {A.tick(l["sym"]) for l in lg}
daily, dfull, _, _ = A.load_prices(syms, {})
tabs = {"ict": daily, "full": dfull}
MB = {}
def eq_bug(lr, lu, samp):
    """realized theo lr (e da dich), unrealized theo lu (e goc)."""
    n = len(samp); E = np.full(n, A.CAP0)
    samples = [x[0] for x in samp]
    ends = np.array([l["e"] for l in lr]); pn = np.array([l["pnl"] for l in lr])
    o = np.argsort(ends); es = ends[o]; cum = np.concatenate([[0.0], np.cumsum(pn[o])])
    for i, m in enumerate(samples):
        E[i] += cum[np.searchsorted(es, m, side="right")]
    uday = [x[1] for x in samp]; utab = [tabs[x[2]] for x in samp]
    for l in lu:
        t = A.tick(l["sym"])
        i0 = np.searchsorted(samples, l["s"], side="left"); i1 = np.searchsorted(samples, l["e"], side="left")
        for i in range(i0, i1):
            c = utab[i].get((t, uday[i]))
            if c is not None:
                E[i] += l["q"] * (c - l["entry"])
    return E
for t in tags:
    lb = [dict(l, e=(l["e"] + 1440 if (l["e"] % 1440 == 0 and l["e"] != A.CUT_UTC_MIN) else l["e"])) for l in legs[t]]
    Ei = eq_bug(lb, legs[t], A.SAMP_ICT); Eu = eq_bug(lb, legs[t], A.SAMP_UTC)
    MB[t] = A.metrics_utc(Eu, Ei)
pre = {"TA": "wtp-a", "TB": "wtp-b", "TC": "wtp-c"}
worst = 0.0
for v in ("TA", "TB", "TC"):
    for s in A.SEEDS:
        row = J["result"][v]["rows"][s]
        mb, mv = MB["tsx-x14-%s" % s], MB["%s-%s" % (pre[v], s)]
        ds = [abs(mb["calmar"] - row["calmar_base"]), abs(mv["calmar"] - row["calmar_var"]), abs(mv["maxdd"] - row["maxdd_var"]), abs(mb["maxdd"] - row["maxdd_base"])]
        for p in A.PERIODS:
            tp = row["periods"][p]
            ds.append(abs((mv["per"][p]["calmar"] - mb["per"][p]["calmar"]) - tp["d_calmar"]))
        worst = max(worst, max(ds))
        L.info("BUGEMU %s %s max|diff| %.2e", v, s, max(ds))
L.info("BUGEMU worst abs diff vs WT_SCORE %.3e ; so chan ket thuc 00:00 UTC (DEV): %s", worst, n00)
json.dump({t: {"n_end_0000utc": n00[t], "calmar": MB[t]["calmar"], "maxdd": MB[t]["maxdd"]} for t in tags}, open("/tmp/m1205/a1wt/bug_emu.json", "w"), indent=1)
