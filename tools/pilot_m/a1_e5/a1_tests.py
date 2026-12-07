#!/usr/bin/env python3
# a1_tests.py - A1 doc lap ERRATA5 (07/12): ca test BO SUNG cho D1 nhanh legacy, dung lai fixture clean() cua pm_tests.py.
# Goi: python3 -I a1_tests.py <pm_tests.py> <thu_muc_tam>   (PM_TOOL=<cong cu> de chay tren mutant). Chi stdlib, logging.
import datetime as dt
import importlib.util
import json
import logging
import os
import sys

LOG = logging.getLogger('a1e5')


def load(path):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(path))))
    sp = importlib.util.spec_from_file_location('pm_tests', path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s', stream=sys.stderr)
    T = load(sys.argv[1])
    P, L, M, H, DET, OK, FA = T.P, T.L, T.M, T.H, T.DET, T.OK, T.FA
    R = T.Runner(sys.argv[2])
    D = dt.date(2026, 11, 25)
    lo = P.day_lo(D)
    dtsC = lo + 7 * H
    LEG = {'no_grid': 1, 'aipass_sp': '0.118'}

    def d1(j):
        return j['muc']['D1'] if j else None

    def nh(j):
        return (d1(j) or {}).get('mo_ta', {}).get('nhanh_leg_DCA', []) if j else []

    # T1 bien (a) nhanh legacy: avg0 = 2.2 (BIG_DOWN), ref/avg0-1 = -0.49 => VI_PHAM; = -0.5 dung => DAT
    j, _ = R.run('A1_T1a_legacy_bien_049', T.clean(dict(LEG, dca_ref='1.122')))
    R.check('A1_T1a_legacy_r_-0.49_VP', T.st(j, 'D1') == 'VI_PHAM', d1(j))
    j, _ = R.run('A1_T1b_legacy_bien_050', T.clean(dict(LEG, dca_ref='1.1')))
    R.check('A1_T1b_legacy_r_-0.50_DAT', T.st(j, 'D1') == 'DAT', d1(j))
    R.check('A1_T1b_ghi_r', bool(nh(j)) and abs(nh(j)[0]['ref_tren_avg0_tru_1'] + 0.5) < 1e-6, nh(j))
    # T2 (b) co lap nhanh legacy: them 1 leg DCA legacy k=1 da khop luc 6h => leg 7h legIdx=1 nhung da khop 2 leg => (b)
    s = T.clean(dict(LEG))
    dtsE = lo + 6 * H
    bE = dtsE // M
    s.add(D, L(dtsE + 66300, u'✅ AI PASS [SYMBUSDT] Reason: PERFECT: 15M(0.90%) symbolPred: 0.2', lg=DET))
    s.add(D, L(dtsE + 67000, '[C3-LIVE] SUBMIT SYMBUSDT DCA_LEVEL1 SUBMITTED cid=c3-SYMBUSDT-%d-1 qty=20 budget=21.675 legIdx=1 '
               'notional=21.0 U_before=0.022' % bE))
    s.add(D, L(dtsE + 67600, '[C3-LIVE-FILL] xac nhan qua stream SYMBUSDT c3-SYMBUSDT-%d-1 qty=20 avg=1.0505 ref=1.0500' % bE, OK, FA))
    j, _ = R.run('A1_T2_legacy_b', s)
    vv = (d1(j) or {}).get('su_kien_vi_pham', [])
    R.check('A1_T2_legacy_b_VP', T.st(j, 'D1') == 'VI_PHAM' and len(vv) == 1 and '(b)' in vv[0]['ly_do']
            and '(a)' not in vv[0]['ly_do'] and '(d)' not in vv[0]['ly_do'], d1(j))
    # T3 dong [LIVE-DCA-GRID] cua symbol KHAC khong bien leg thanh nhanh luoi
    s = T.clean(dict(LEG))
    s.add(D, L(dtsC + 66000, '[LIVE-DCA-GRID] site=x due=[SYMXUSDT, SYMYUSDT]', lg=DET))
    j, _ = R.run('A1_T3_grid_symbol_khac', s)
    R.check('A1_T3_grid_symbol_khac_DAT_legacy', T.st(j, 'D1') == 'DAT' and [x['nhanh'] for x in nh(j)] == ['legacy'], (d1(j), nh(j)))
    # T4 dong [LIVE-DCA-GRID] cung symbol nhung TRUOC dts+60s (ngoai cua so) => van legacy
    s = T.clean(dict(LEG))
    s.add(D, L(dtsC - 30 * M, '[LIVE-DCA-GRID] site=x due=[SYMBUSDT]', lg=DET))
    j, _ = R.run('A1_T4_grid_ngoai_cua_so', s)
    R.check('A1_T4_grid_ngoai_cua_so_DAT_legacy', T.st(j, 'D1') == 'DAT' and [x['nhanh'] for x in nh(j)] == ['legacy'], (d1(j), nh(j)))
    # T5 dong live-only due=SYM trong cua so => nhanh luoi => (e) doi symbolPred null; AI PASS so => VI_PHAM
    s = T.clean(dict(LEG))
    s.add(D, L(dtsC + 66000, '[LIVE-DCA-GRID] site=x live-only due=SYMBUSDT', lg=DET))
    j, _ = R.run('A1_T5_live_only_la_luoi', s)
    R.check('A1_T5_live_only_luoi_VP', T.st(j, 'D1') == 'VI_PHAM' and [x['nhanh'] for x in nh(j)] == ['luoi'], (d1(j), nh(j)))
    # T6 legacy, AI PASS ly do khong phai PERFECT (vd BIG_DOWN) => (e') VI_PHAM
    s = T.clean(dict(LEG, no_aipass=1))
    s.add(D, L(dtsC + 66300, u'✅ AI PASS [SYMBUSDT] Reason: BIG_DOWN: khong qua gate p15 (nhu sim) symbolPred: 0.118', lg=DET))
    j, _ = R.run('A1_T6_legacy_AIPASS_khong_PERFECT', s)
    R.check('A1_T6_legacy_AIPASS_khong_PERFECT_VP', T.st(j, 'D1') == 'VI_PHAM', d1(j))
    # T7 legacy, AI PASS PERFECT nhung TRUOC dts+60s => (e') VI_PHAM
    s = T.clean(dict(LEG, no_aipass=1))
    s.add(D, L(dtsC + 30000, u'✅ AI PASS [SYMBUSDT] Reason: PERFECT: 15M(1.03%) symbolPred: 0.118', lg=DET))
    j, _ = R.run('A1_T7_legacy_AIPASS_som', s)
    R.check('A1_T7_legacy_AIPASS_som_VP', T.st(j, 'D1') == 'VI_PHAM', d1(j))
    # T8 legacy khong khop + leg truoc... : KCD_CAU_TRUC khong che VI_PHAM (legIdx sai + khong khop => VI_PHAM)
    j, _ = R.run('A1_T8_legacy_khong_khop_legIdx_sai', T.clean(dict(LEG, dca_nofill=1, dca_k=2)))
    R.check('A1_T8_legacy_khong_khop_legIdx_sai_VP', T.st(j, 'D1') == 'VI_PHAM', d1(j))
    LOG.info('KET QUA %d/%d', R.ok, R.n)
    if R.fail:
        LOG.error('FAIL: %s', ', '.join(R.fail))
    return 0 if not R.fail else 1


if __name__ == '__main__':
    sys.exit(main())
