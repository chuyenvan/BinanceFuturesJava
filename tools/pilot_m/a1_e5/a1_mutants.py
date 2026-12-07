#!/usr/bin/env python3
# a1_mutants.py - A1 doc lap ERRATA5: mutant MOI nham logic D1 nhanh legacy; chay bo pm_tests.py (cua tac gia) VA a1_tests.py.
# Goi: python3 -I a1_mutants.py <pilot_m_daily.py> <pm_tests.py> <a1_tests.py> <thu_muc_tam>. Chi stdlib, logging.
import concurrent.futures
import logging
import os
import re
import subprocess
import sys

LOG = logging.getLogger('a1mut')
MUT = [
    ('A1M1_legacy_noi_bac_0_01', [("            if not (r <= LEVELS[k - 1] + 1e-6):",
                                   "            if not (r <= LEVELS[k - 1] + (0.01 if legacy else 0.0) + 1e-6):")]),
    ('A1M2_legacy_bo_a', [("            if not (r <= LEVELS[k - 1] + 1e-6):", "            if not legacy and not (r <= LEVELS[k - 1] + 1e-6):")]),
    ('A1M3_legacy_bo_b', [("        if not (1 <= k <= 3) or k != ev['conf_before']:",
                           "        if not legacy and (not (1 <= k <= 3) or k != ev['conf_before']):")]),
    ('A1M4_legacy_bo_d', [("        if not ev['prev_conf']:", "        if not legacy and not ev['prev_conf']:")]),
    ('A1M5_legacy_KCDC_thanh_KCD', [("(KCD if kc else (KCDC if kcc else DAT))", "(KCD if kc else (KCD if kcc else DAT))")]),
    ('A1M6_legacy_van_doi_null', [("if dts + 60000 <= e['t'] <= t and e['g'][1].startswith('PERFECT: 15M(')]",
                                   "if dts + 60000 <= e['t'] <= t and e['g'][2] == 'null' and e['g'][1].startswith('PERFECT: 15M(')]")]),
    ('A1M7_grid_moi_symbol', [("                if (gg[1] is not None and sym in [x.strip() for x in gg[1].split(',')]) or gg[2] == sym:",
                               "                if True:")]),
    ('A1M8_grid_bo_can_duoi_cua_so', [("        for e in C.S.by_f.get('DCAGRID', []):\n            if dts + 60000 <= e['t'] <= t:",
                                       "        for e in C.S.by_f.get('DCAGRID', []):\n            if e['t'] <= t:")]),
    ('A1M9_legacy_bo_PERFECT', [("if dts + 60000 <= e['t'] <= t and e['g'][1].startswith('PERFECT: 15M(')]",
                                 "if dts + 60000 <= e['t'] <= t]")]),
    ('A1M10_legacy_aipass_bo_cua_so', [("if dts + 60000 <= e['t'] <= t and e['g'][1].startswith('PERFECT: 15M(')]",
                                        "if e['t'] <= t and e['g'][1].startswith('PERFECT: 15M(')]")]),
]


def one(src0, pmt, a1t, tmp, name, reps):
    src = src0
    for a, b in reps:
        if src.count(a) != 1:
            return name, None, ['KHONG AP DUNG DUOC (%d lan)' % src.count(a)], []
        src = src.replace(a, b)
    d = os.path.join(tmp, name)
    os.makedirs(os.path.join(d, 'w1'))
    os.makedirs(os.path.join(d, 'w2'))
    mp = os.path.join(d, 'pilot_m_daily.py')
    with open(mp, 'w') as fh:
        fh.write(src)
    env = dict(os.environ, PM_TOOL=mp)
    r1 = subprocess.run([sys.executable, '-I', pmt, os.path.join(d, 'w1')], env=env, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, universal_newlines=True)
    r2 = subprocess.run([sys.executable, '-I', a1t, pmt, os.path.join(d, 'w2')], env=env, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, universal_newlines=True)
    f1 = re.findall(r'^ERROR FAIL (\S+)', r1.stderr, re.M)
    f2 = re.findall(r'^ERROR FAIL (\S+)', r2.stderr, re.M)
    return name, (r1.returncode != 0, r2.returncode != 0), f1, f2


def main():
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stderr)
    tool, pmt, a1t, tmp = sys.argv[1:5]
    src0 = open(tool).read()
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('PM_PAR', '4'))) as ex:
        res = list(ex.map(lambda m: one(src0, pmt, a1t, tmp, m[0], m[1]), MUT))
    k_suite = k_any = 0
    for name, k, f1, f2 in res:
        if k is None:
            LOG.info('%s | LOI | %s', name, f1)
            continue
        k_suite += k[0]
        k_any += (k[0] or k[1])
        LOG.info('%s | bo_tac_gia=%s | a1_tests=%s | %s || %s', name, 'GIET' if k[0] else 'SONG', 'GIET' if k[1] else 'SONG',
                 ', '.join(f1[:6]), ', '.join(f2))
    LOG.info('A1 MUTANT: bo tac gia giet %d/%d; bo tac gia + a1_tests giet %d/%d', k_suite, len(MUT), k_any, len(MUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
