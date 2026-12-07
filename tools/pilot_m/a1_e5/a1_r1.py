#!/usr/bin/env python3
# a1_r1.py - A1 doc lap PILOT-M-R1: dem lai TU DU LIEU GOC (log cong don pull242 .gz loc cua so + D_*.json chinh thuc).
# Viet doc lap voi r1_agg.py (regex rieng, khong import cong cu). Chi doc; khong ghi truong tien. Logging, khong print.
# Goi: python3 -I a1_r1.py <full.log.gz> <thu_muc_D_json_chinh_thuc> <out.json>
import datetime as dt
import gzip
import json
import logging
import os
import re
import statistics
import sys

LOG = logging.getLogger('a1r1')
TZ7 = dt.timezone(dt.timedelta(hours=7))
LO = dt.datetime(2026, 11, 24, 7, 0, tzinfo=TZ7)
HI = dt.datetime(2026, 12, 7, 7, 0, tzinfo=TZ7)
TSX = re.compile(r'^(\d\d)/(\d\d)/(\d{4}) (\d\d):(\d\d):(\d\d)\.(\d{3}) ')
CLOS = re.compile(r'\[C3-LIVE\] cum (\S+) DA DONG tren san \((\w+)\)')
BOOK = re.compile(r'\[C3-LIVE-BOOK\] dong cum (\S+) ly do=(\w+) legs=(\d+)')
SFIL = re.compile(r'\[C3-LIVE-FILL\] (\S+) stop khop ([-0-9.Ee+]+)@([-0-9.Ee+]+) \(stop=([-0-9.Ee+]+) truot=([-0-9.Ee+]+)\)')
SUB = re.compile(r'\[C3-LIVE\] SUBMIT (\S+) (\w+) SUBMITTED cid=(c3-\S+)')
FILL = re.compile(r'\[C3-LIVE-(?:EXEC\] FILL|FILL\] xac nhan qua stream) (\S+) (c3-\S+) qty=\S+ avg=([-0-9.Ee+]+) ref=([-0-9.Ee+]+)')
PXC = re.compile(r'(c3-\S+) PX_CORRECTED .*?-> ([-0-9.Ee+]+)')


def ptime(m):
    return dt.datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)), int(m.group(4)), int(m.group(5)), int(m.group(6)),
                       int(m.group(7)) * 1000, tzinfo=TZ7)


def dday(t):
    return (t - dt.timedelta(hours=7)).date().isoformat()


def med(v):
    return statistics.median(v) if v else None


def summ(v):
    return {'n': len(v), 'mean': round(statistics.mean(v), 2) if v else None, 'median': round(med(v), 2) if v else None,
            'max': round(max(v), 2) if v else None, 'min': round(min(v), 2) if v else None}


def main():
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stderr)
    gz, ddir, out = sys.argv[1:4]
    clos, book, sfil, subs, fills, pxc = [], [], [], {}, {}, {}
    first = last = None
    nwin = 0
    with gzip.open(gz, 'rt', encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            m = TSX.match(raw)
            if not m:
                continue
            t = ptime(m)
            first = first or t
            last = t
            if not (LO <= t < HI):
                continue
            nwin += 1
            if '[C3-LIVE' not in raw:
                continue
            a = CLOS.search(raw)
            if a:
                clos.append((t, a.group(1), a.group(2)))
                continue
            a = BOOK.search(raw)
            if a:
                book.append((t, a.group(1), a.group(2), int(a.group(3))))
                continue
            a = SFIL.search(raw)
            if a:
                px, stop, tr = float(a.group(3)), float(a.group(4)), float(a.group(5))
                sfil.append({'t': t, 'sym': a.group(1), 'px': px, 'stop': stop, 'truot_log': tr,
                             'adv_bps': (1.0 - px / stop) * 1e4, 'raw_key': raw[24:].strip()})
                continue
            a = SUB.search(raw)
            if a:
                subs[a.group(3)] = (t, a.group(1), a.group(2))
                continue
            a = FILL.search(raw)
            if a and a.group(2) not in fills:
                fills[a.group(2)] = (float(a.group(3)), float(a.group(4)))
                continue
            a = PXC.search(raw)
            if a:
                pxc[a.group(1)] = float(a.group(2))
    res = {'log_dau': str(first), 'log_cuoi': str(last), 'so_dong_cua_so': nwin}
    clos.sort()
    res['CLOS_tong'] = len(clos)
    res['CLOS_theo_ly_do'] = {}
    for c in clos:
        res['CLOS_theo_ly_do'][c[2]] = res['CLOS_theo_ly_do'].get(c[2], 0) + 1
    res['BOOK_tong'] = len(book)
    res['BOOK_theo_ly_do'] = {}
    for b in book:
        res['BOOK_theo_ly_do'][b[2]] = res['BOOK_theo_ly_do'].get(b[2], 0) + 1
    res['CLOS_thu_30'] = [str(clos[29][0]), clos[29][1], clos[29][2]] if len(clos) >= 30 else None
    res['CLOS_thu_29_31'] = [[str(c[0]), c[1], c[2]] for c in clos[28:31]]
    res['CLOS_theo_ngay'] = {}
    for c in clos:
        res['CLOS_theo_ngay'][dday(c[0])] = res['CLOS_theo_ngay'].get(dday(c[0]), 0) + 1
    # truot ra trailing: dau = 1 - px/stop (lenh BAN dong long: khop thap hon stop = bat loi = duong)
    keys = set()
    dup = 0
    for s in sfil:
        k = (s['t'], s['raw_key'])
        if k in keys:
            dup += 1
        keys.add(k)
    adv = [s['adv_bps'] for s in sfil]
    lg = [s['truot_log'] * 1e4 for s in sfil]
    res['SFIL'] = {'n': len(sfil), 'dong_trung_lap': dup, 'adv_bps': summ(adv), 'truot_log_bps': summ(lg),
                   'max_lech_adv_vs_truot_log_bps': round(max(abs(a - b) for a, b in zip(adv, lg)), 4) if adv else None,
                   'so_px_lon_hon_stop': sum(1 for s in sfil if s['px'] > s['stop']),
                   'so_gt_100': sum(1 for x in adv if x > 100), 'so_gt_250': sum(1 for x in adv if x > 250),
                   'so_symbol': len(set(s['sym'] for s in sfil))}
    tcl = [c for c in clos if c[2] == 'TRAILING_STOP']
    res['SFIL']['so_cum_TRAILING_co_dong_stop_khop'] = sum(
        1 for c in tcl if any(s['sym'] == c[1] and c[0] - dt.timedelta(hours=2) <= s['t'] <= c[0] for s in sfil))
    res['SFIL']['so_cum_TRAILING'] = len(tcl)
    res['SFIL_theo_ngay'] = {}
    for d in sorted(set(dday(s['t']) for s in sfil)):
        res['SFIL_theo_ngay'][d] = summ([s['adv_bps'] for s in sfil if dday(s['t']) == d])
    # truot vao
    sin, by = [], {}
    for cid, (t, sym, lv) in subs.items():
        if cid not in fills:
            continue
        avg, ref = fills[cid]
        avg = pxc.get(cid, avg)
        x = (avg / ref - 1.0) * 1e4
        sin.append(x)
        by.setdefault(lv, []).append(x)
    res['SUBMIT_tong'] = len(subs)
    res['SUBMIT_khong_co_FILL'] = sorted(c for c in subs if c not in fills)
    res['truot_vao_bps'] = summ(sin)
    res['truot_vao_theo_level'] = {k: summ(v) for k, v in by.items()}
    res['so_PX_CORRECTED'] = len(pxc)
    # bac ngay
    days, bac = [], {}
    d = dt.date(2026, 11, 24)
    while d <= dt.date(2026, 12, 6):
        p = os.path.join(ddir, 'D_%s.json' % d.strftime('%Y%m%d'))
        with open(p) as fh:
            j = json.load(fh)
        days.append({'D': d.isoformat(), 'bac': j.get('bac'), 'I10_mau': j['muc'].get('I10', {}).get('mau')})
        bac[j.get('bac')] = bac.get(j.get('bac'), 0) + 1
        d += dt.timedelta(days=1)
    res['ngay'] = days
    res['dem_bac'] = bac
    res['tong_I10_mau'] = sum(x['I10_mau'] or 0 for x in days)
    with open(out, 'w') as fh:
        json.dump(res, fh, indent=1, sort_keys=True, ensure_ascii=True)
    LOG.info('%s', json.dumps(res, sort_keys=True, ensure_ascii=True))


if __name__ == '__main__':
    sys.exit(main())
