#!/usr/bin/env python3
"""sw0_final.py -- assemble out/sw0_result.json from all SW0 outputs."""
import json
import os

WS = "/home/ubuntu/claude_master/w3/swave"


def j(f):
    return json.load(open(WS + "/out/" + f))


def main():
    v1 = j("v1_repro8.json")
    v2 = j("v2.json")
    v3 = j("v3.json")
    ws = j("waves_summary.json")
    p01 = j("p01.json")
    roi = j("roi.json")
    eng = j("engine_summary.json")
    v4 = j("v4.json")
    lr = j("p03_ledger_replay.json")
    tgt = j("targets_summary.json")
    a1 = p01["summary"]["A1"]
    out = dict(
        phase="SMALL_WAVE SW0", date="2026-12-03", timezone="Asia/Saigon (+07)",
        cut_utc_ms=1719792000000, entry_cut_ms=1718557140000,
        V1=dict(status="TRUOT" if not all(r["ok"] for r in v1.values()) else "DAT",
                n_ok=sum(1 for r in v1.values() if r["ok"]), n=len(v1),
                note="tai lap y het WG0: lech pass chi o 2021Q4-2022Q3 (cua so 90d warm-up); "
                     "xem WG0_REPORT muc 3-4. Khong doi dinh nghia.",
                by_seed={a: dict(pass_off=r["total"]["pass_off"], pass_sim=r["total"]["pass_sim"],
                                 seen_off=r["total"]["seen_off"], seen_sim=r["total"]["seen_sim"],
                                 max_abs_dev_pass=r["max_abs_dev_pass"],
                                 max_abs_dev_seen=r["max_abs_dev_seen"], ok=r["ok"])
                         for a, r in v1.items()}),
        V2=dict(status="DAT" if v2["V2"] else "TRUOT", **v2),
        V3=dict(status="DAT" if v3["V3"] else "TRUOT", **v3),
        V4=dict(status="MO_TA", n=len(v4), new_listing=sum(c["new_listing_7d"] for x in v4 for c in x["coins"]),
                jump1m_gt50=sum(c["jump1m_gt50"] for x in v4 for c in x["coins"]),
                delist_suspect=sum(c["delist_suspect"] for x in v4 for c in x["coins"])),
        waves=ws, targets=tgt,
        P01=dict(n_waves=a1["n_waves"], zero_pass=a1["zero_pass"], zero_frac=a1["zero_frac"],
                 zero_frac_Q2_Q4=a1["zero_frac_Q2_Q4"], zero_by_bac=a1["zero_by_bac"],
                 n_by_bac=a1["n_by_bac"], diag0=p01["diag0"], diag0_by_seed=p01["diag0_by_seed"]),
        P02=roi["p02"], P03=roi["p03"], per_period=roi["per_period"],
        P04=roi["p04"], P03_ledger_replay=lr,
        signatures=dict(S_a=bool(a1["zero_frac_Q2_Q4"] >= 0.25),
                        S_b=roi["S_b"], S_c=roi["S_c"], S_d=roi["S_d"],
                        S_b_detail=roi["S_b_detail"]),
        verdict="P1_GO" if all([a1["zero_frac_Q2_Q4"] >= 0.25, roi["S_b"], roi["S_c"], roi["S_d"]]) else "CLOSE",
        notes=["V1 TRUOT theo chuan WG0 1%/quy (0/8) nhung tai lap dung tung so cua WG0; "
               "day la han che cua so 90 ngay dau, khong phai loi moi.",
               "P0.2 t* = max r/q_t trong dot la lua chon EX-POST trong noi bo dot (dung prereg muc 3), "
               "khong phai quy tac vao lenh causal; P1 phai dung bien the causal (nguong phi*q_t).",
               "17 chan P0.2 OPEN_AT_WINDOW_END tai CUT (dot 12-14/06/2024, ext_days 19/06-10/07) "
               "duoc MTM tai close cuoi; giu lai (bao thu), bo ra thi TB P0.2 = 1,68%.",
               "S-b chi hon nguong 0,5 mot chut (0,541); bootstrap ty le >=0,5 chi ~62%. S-c dung 3/4 "
               "(2022 am nhe); 2021H2 chi 9 dot.",
               "V2 200/200 khop <=1e-4 (max 9,4e-9), status/minute/price 100%."])
    json.dump(out, open(WS + "/out/sw0_result.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(dict(V1=out["V1"]["status"], V2=out["V2"]["status"], V3=out["V3"]["status"],
                          S=out["signatures"], verdict=out["verdict"]), ensure_ascii=False))


if __name__ == "__main__":
    main()
