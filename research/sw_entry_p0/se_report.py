#!/usr/bin/env python3
"""SW_ENTRY_P0 - in bang tu P0.json -> stdout markdown (phan bang so; phan nhan dinh viet tay trong P0_REPORT.md)."""
import json
import sys

import numpy as np

J = json.load(open(sys.argv[1]))
R = J["result"]
CELLS = ["E0X0", "E0X1", "E0X2", "E1X0", "E1X1", "E1X2", "E2X0", "E2X1", "E2X2"]
SEEDS = J["seeds"]
o = []
w = o.append
yn = lambda b: "ĐẠT" if b else "TRƯỢT"  # noqa: E731
w("### Bảng cửa 9 ô (s = 0,25; Holm 9 cho (a))")
w("| ô | (a) n_pos | CI90 ΔCalmar | p_boot | α Holm | (a) | ΔCalmar trung vị | (b) ΔmaxDD tv pp | (b) | (c) nhánh 2022 tv | (c) | (d) kỳ >0 (tv) | (d) | PASS |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in CELLS:
    r = R[c]
    nd = sum(1 for v in r["branch_med"].values() if v > 0)
    w("| %s | %d/8 | [%+.3f; %+.3f] | %.4f | %.4f | %s | %+.3f | %+.2f | %s | %+.0f | %s | %d/4 | %s | **%s** |" % (
        c, r["n_pos"], r["ci90"][0], r["ci90"][1], r["p_boot"], r["holm_alpha"], yn(r["a"]), r["dcalmar_med"], r["d_dd_med"],
        yn(r["b"]), r["branch_med"]["2022"], yn(r["c"]), nd, yn(r["d"]), "PASS" if r["PASS"] else "—"))
w("")
w("### PnL nhánh theo kỳ (trung vị 8 seed, USD, s = 0,25) + CAGR/maxDD ghép (trung vị)")
w("| ô | 2021H2 | 2022 | 2023 | 2024H1 | tổng | CAGR ghép tv % | maxDD ghép tv % | Calmar ghép tv | (d) từng seed ≥3/4 |")
w("|---|---|---|---|---|---|---|---|---|---|")
for c in CELLS:
    r = R[c]
    b = r["branch_med"]
    tot = np.median([r["rows"][s]["branch_total"] for s in SEEDS])
    cg = np.median([r["rows"][s]["cagr_comb"] for s in SEEDS])
    dd = np.median([r["rows"][s]["dd_comb"] for s in SEEDS])
    w("| %s | %+.0f | %+.0f | %+.0f | %+.0f | %+.0f | %.2f | %.2f | %.3f | %s |" % (c, b["2021H2"], b["2022"], b["2023"], b["2024H1"],
      tot, cg, dd, r["calmar_comb_med"], "có" if r["d_alt_all_seeds_ge3"] else "không"))
r0 = R["E0X0"]["rows"]
w("")
w("Nền (trung vị 8 seed): CAGR %.2f %%, maxDD ngày %.2f %%, Calmar %.3f." % (
    np.median([r0[s]["cagr_base"] for s in SEEDS]), np.median([r0[s]["dd_base"] for s in SEEDS]),
    np.median([r0[s]["calmar_base"] for s in SEEDS])))
w("")
w("### Mô tả (không phải cửa) — cụm SW gộp 8 seed, ROI = ΣPnL cụm / Σ vốn cụm (lev 1)")
w("| ô | cụm | giữ lại % | bỏ | trễ vào tv (′) | ROI TB % | ROI tv % | win | p5 % | TB 5 % tệ nhất | min % | giữ tv h | p90 h | lý do thoát | DCA gộp | mở tại C |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in CELLS:
    d = R[c]["desc"]
    w("| %s | %d | %.1f | %s | %.0f | %+.2f | %+.2f | %.1f %% | %+.1f | %+.1f | %+.1f | %.1f | %.1f | %s | %d | %d |" % (
        c, d["n_clusters"], d["kept_pct"], ", ".join("%s %d" % kv for kv in d["drop"].items()) or "0", d["delay_min_med"],
        d["roi_mean"], d["roi_med"], d["win"] * 100, d["roi_p5"], d["roi_worst5_mean"], d["roi_min"], d["hold_h_med"],
        d["hold_h_p90"], ", ".join("%s %d" % kv for kv in d["reason"].items()), d["n_dca_merged"], d["n_open_c"]))
w("")
w("ROI TB theo kỳ (%, cụm gộp 8 seed):")
w("| ô | 2021H2 | 2022 | 2023 | 2024H1 |")
w("|---|---|---|---|---|")
for c in CELLS:
    b = R[c]["desc"]["by_period"]
    w("| %s | %s |" % (c, " | ".join("%+.2f (n %d, win %.0f %%)" % (b[p]["roi_mean"], b[p]["n"], 100 * b[p]["win"]) if b[p]["n"] else "—"
                                       for p in ("2021H2", "2022", "2023", "2024H1"))))
w("")
w("### 5 đợt DD sâu nhất của nền — trung vị 8 seed theo hạng (cụm SW mở trong [đỉnh, đáy] / đóng góp nhánh pp đỉnh)")
w("| ô | #1 | #2 | #3 | #4 | #5 |")
w("|---|---|---|---|---|---|")
for c in CELLS:
    ep = J["episodes"][c]
    w("| %s | %s |" % (c, " | ".join("%.0f / %+.2f" % (a, b) for a, b in zip(ep["med_open_by_rank"], ep["med_pp_by_rank"]))))
w("")
w("### ΔCalmar theo seed")
w("| ô | " + " | ".join(SEEDS) + " |")
w("|---|" + "---|" * len(SEEDS))
for c in CELLS:
    w("| %s | %s |" % (c, " | ".join("%+.3f" % R[c]["rows"][s]["d_calmar"] for s in SEEDS)))
print("\n".join(o))
