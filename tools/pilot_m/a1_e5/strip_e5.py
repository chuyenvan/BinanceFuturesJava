#!/usr/bin/env python3
# Tao BAN SAO TAM cua pm_tests.py v7 bo cac ca ERRATA5 (de chay cong cu v6 tren phan con lai). Khong sua repo.
import logging
import sys
LOG = logging.getLogger('strip')
logging.basicConfig(level=logging.INFO)
src = open(sys.argv[1]).read().split('\n')
out, skip = [], False
for ln in src:
    if ln.strip().startswith("('E5_D1_"):
        continue
    if ln.strip().startswith("if name.startswith('E5_D1_') and j:"):
        skip = True
        continue
    if skip:
        if ln.startswith('        if name == ') or not ln.startswith('            '):
            skip = False
        else:
            continue
    out.append(ln)
open(sys.argv[2], 'w').write('\n'.join(out))
LOG.info('bo %d dong', len(src) - len(out))
