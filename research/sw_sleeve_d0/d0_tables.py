#!/usr/bin/env python3
"""In bang markdown tu D0.json (SW_SLEEVE_D0) ra stdout-file; phan nhan dinh viet tay trong D0_REPORT.md."""
import json
import logging
import sys

import numpy as np

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("d0_tables")
J = json.load(open(sys.argv[1]))
out = open(sys.argv[2], "w")
S = J["seeds"]
P = ("2021H2", "2022", "2023", "2024H1")


def w(s=""):
    out.write(s + "\n")


def f(x, n=2):
    return "—" if x is None else ("%+.*f" % (n, x))


def u(x):
    return "—" if x is None else "%+.0f" % x


w("### D4 theo seed")
for sv, d in J["D4"].items():
    w("\n**s = %s** — (a) %s [n_pos %d/8, trung vị ΔCalmar %s] · (b) %s [trung vị ΔmaxDD %s pp] · (c) %s [trung vị PnL nhánh 2022 %s] · (d) %s [trung vị theo kỳ: %s] ⇒ **%s**\n" % (
        sv, "ĐẠT" if d["a"] else "TRƯỢT", d["n_pos"], f(d["dcalmar_med"], 3), "ĐẠT" if d["b"] else "TRƯỢT", f(d["d_dd_med"]),
        "ĐẠT" if d["c"] else "TRƯỢT", u(d["branch_med"]["2022"]), "ĐẠT" if d["d"] else "TRƯỢT",
        ", ".join("%s %s" % (p, u(d["branch_med"][p])) for p in P), "GO" if d["GO"] else "KHÔNG GO"))
    w("| seed | Calmar nền | Calmar ghép | ΔCalmar | CAGR nền/ghép % | maxDD ngày nền/ghép % | ΔmaxDD pp | PnL nhánh 2021H2 | 2022 | 2023 | 2024H1 | kỳ >0 |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in S:
        r = d["rows"][s]
        w("| %s | %.3f | %.3f | %s | %.2f / %.2f | %.2f / %.2f | %s | %s | %s | %s | %s | %d/4 |" % (
            s, r["calmar_base"], r["calmar_comb"], f(r["d_calmar"], 3), r["cagr_base"], r["cagr_comb"], r["dd_base"], r["dd_comb"],
            f(r["d_dd"]), *[u(r["branch_pnl"][p]) for p in P], d["d_per_seed_periods_pos"][s]))

w("\n### D1 — chân SMALLWAVE (VA, 8 seed gộp)")
d1 = J["D1"]
w("| nhóm | n | ROI TB % | ROI trung vị % | win | ΣPnL USD | giữ trung vị (h) |")
w("|---|---|---|---|---|---|---|")


def row(name, x):
    if not x or not x["n"]:
        w("| %s | 0 | — | — | — | — | — |" % name)
        return
    w("| %s | %d | %+.2f | %+.2f | %.1f %% | %+.0f | %.1f |" % (name, x["n"], x["roi_mean"], x["roi_med"], x["win"] * 100, x["pnl_sum"], x["hold_h_med"]))


row("tất cả", d1["all"])
for p in P:
    row("kỳ " + p, d1["by_period"][p])
for q in ("Q1", "Q2", "Q3", "Q4", "Q5"):
    row("bậc %s" % q, d1["by_tier"][q])
for e, x in d1["by_exit"].items():
    row("thoát " + e, x)
w("\nNgưỡng bậc (d15 lúc bắt đầu đợt, phân vị 20/40/60/80 của %d đợt admit gộp 8 seed; Q1 nông → Q5 sâu): %s. Chân không map được đợt: %d. Giữ lệnh: TB %.1f h, trung vị %.1f h, p90 %.1f h." % (
    d1["n_waves_admitted"], ", ".join("%.4f" % x for x in d1["tier_edges_d15"]), d1["n_unmapped_wave"], d1["hold_h"]["mean"], d1["hold_h"]["med"], d1["hold_h"]["p90"]))
w("\nKỳ × bậc (ROI TB %, n):")
w("| kỳ | Q1 | Q3 | Q5 |")
w("|---|---|---|---|")
for p in P:
    c = d1["by_period_tier"][p]
    w("| %s | %s | %s | %s |" % (p, *["%+.2f (%d)" % (c[q]["roi_mean"], c[q]["n"]) if c[q]["n"] else "—" for q in ("Q1", "Q3", "Q5")]))

w("\n### D2 — phân rã ΔPnL VA − nền (USD, DEV, equity MTM tại C)")
d2 = J["D2"]["per_seed"]
w("| seed | ΔPnL MTM | (i) chân SW | (ii) chân nền mất | (iii) chân nền còn lại đổi size | (iv) chân nền mới + đổi thoát | (v) chênh unrealized tại C | tổng (i..v) | sai số % | n mất / mới / khớp | qratio TB |")
w("|---|---|---|---|---|---|---|---|---|---|---|")
for s in S:
    r = d2[s]
    w("| %s | %s | %s | %s | %s | %s (%s + %s) | %s | %s | %.4f | %d / %d / %d | %.3f |" % (
        s, u(r["d_mtm"]), u(r["i_sw"]), u(r["ii_lost"]), u(r["iii_size"]), u(r["iv"]), u(r["iv_new"]), u(r["iv_resid"]),
        u(r["v_unreal_c"]), u(r["sum"]), r["err_pct"], r["n_lost"], r["n_new"], r["n_matched"], r["qratio_mean"]))
m = J["D2"]["median"]
w("| **trung vị** | %s | %s | %s | %s | %s | %s | | max %.4f | | |" % (u(m["d_mtm"]), u(m["i_sw"]), u(m["ii_lost"]), u(m["iii_size"]), u(m["iv"]), u(m["v_unreal_c"]), J["D2"]["max_err_pct"]))
w("\nTheo năm đóng lệnh (+07), trung vị 8 seed, thực hiện (USD):")
w("| kỳ | (i) SW | (ii) mất | (iii) size | (iv) mới+đổi | Δ thực hiện |")
w("|---|---|---|---|---|---|")
for p in P:
    w("| %s | %s | %s | %s | %s | %s |" % (p, *[u(float(np.median([d2[s]["by_year"][p][k] for s in S]))) for k in ("i_sw", "ii_lost", "iii_size", "iv", "d_real")]))

w("\n### D3 — chân SW (VA, size gốc) trong 5 đợt DD sâu nhất của nền (equity ngày)")
for s in S:
    w("\n%s:" % s)
    w("| # | đỉnh | đáy | hồi | sâu % | Δ nền USD | chân SW mở | Δ chân SW (VA) USD / pp | Δ nhánh D4 s=0,25 pp | s=0,5 pp |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(J["D3"][s], 1):
        w("| %d | %s | %s | %s | %.2f | %s | %d | %s / %s | %s | %s |" % (i, r["peak"], r["trough"], r["recover"] or "chưa", r["depth_pct"], u(r["base_drop_usd"]),
                                                                       r["sw_legs_open"], u(r["va_sw_full_usd"]), f(r["va_sw_full_pp"]), f(r["d4_s0.25_pp"]), f(r["d4_s0.5_pp"])))

w("\n### D-VB — chân nền bị VB cắt")
dv = J["DVB"]
w("| seed | n cắt | ROI TB cắt % | ROI TB giữ % | ΣPnL cắt | " + " | ".join("%s n / ROI TB cắt / ROI TB giữ" % p for p in P) + " |")
w("|---|---|---|---|---|" + "---|" * len(P))
for s in S:
    r = dv[s]
    w("| %s | %d | %+.2f | %+.2f | %s | %s |" % (s, r["n_cut"], r["roi_cut_mean"], r["roi_kept_mean"], u(r["pnl_cut"]),
                                               " | ".join("%d / %s / %s" % (r["by_period"][p]["n_cut"], f(r["by_period"][p]["roi_cut_mean"]), f(r["by_period"][p]["roi_kept_mean"])) for p in P)))
w("\nĐóng góp của chân bị cắt vào 5 đợt DD sâu nhất nền (Δ MTM tập chân bị cắt từ đỉnh tới đáy; tỉ lệ trên Δ nền):")
w("| seed | " + " | ".join("#%d (đáy) Δcắt USD / %% của Δnền" % i for i in range(1, 6)) + " |")
w("|---|" + "---|" * 5)
for s in S:
    w("| %s | %s |" % (s, " | ".join("%s %s / %s" % (r["trough"], u(r["cut_usd"]), ("%.0f %%" % (r["cut_share_of_drop"] * 100)) if r["cut_share_of_drop"] is not None else "—") for r in dv[s]["episodes"])))
out.close()
log.info("ghi %s", sys.argv[2])
