#!/usr/bin/env python3
# a1_cmp.py - so trang thai tung muc + bac giua 2 file D_*.json (chinh thuc vs chay lai A1). Logging, khong print.
import json
import logging
import sys

LOG = logging.getLogger('a1cmp')


def main():
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stderr)
    a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    LOG.info('bac: chinh_thuc=%s a1=%s | prereg %s vs %s | cong_cu %s vs %s', a.get('bac'), b.get('bac'), a.get('prereg'),
             b.get('prereg'), str(a.get('cong_cu'))[:16], str(b.get('cong_cu'))[:16])
    ks = sorted(set(a['muc']) | set(b['muc']))
    nd = 0
    for k in ks:
        sa = a['muc'].get(k, {}).get('trang_thai')
        sb = b['muc'].get(k, {}).get('trang_thai')
        ba = a.get('bac_muc', {}).get(k)
        bb = b.get('bac_muc', {}).get(k)
        ma = a['muc'].get(k, {}).get('mau')
        mb = b['muc'].get(k, {}).get('mau')
        flag = 'KHAC' if (sa, ba, ma) != (sb, bb, mb) else 'giong'
        nd += flag == 'KHAC'
        LOG.info('%-6s %s | %s/%s/mau=%s -> %s/%s/mau=%s', k, flag, sa, ba, ma, sb, bb, mb)
    LOG.info('so muc khac: %d', nd)
    d1 = b['muc'].get('D1', {})
    LOG.info('D1 a1: %s', json.dumps(d1, ensure_ascii=True)[:1500])


if __name__ == '__main__':
    main()
