#!/usr/bin/env python3
# r1_agg.py - tong hop CHI DOC cho PILOT-M-R1: doc log cong don pull242/<D_cuoi>/logs/full.log@*.gz + cron monitor Oracle.
# Khong ket noi 242, khong doc secret, khong ghi truong tien (eq/realized/phi...). Logging, khong print.
import datetime as dt
import glob
import gzip
import importlib.util
import json
import logging
import os
import re
import statistics
import sys

LOG = logging.getLogger('r1_agg')
TZ7 = dt.timezone(dt.timedelta(hours=7))
HOME = os.path.expanduser('~')
REPO = os.path.join(HOME, 'claude_master/vz_e1_wt')
_sp = importlib.util.spec_from_file_location('pm', os.path.join(REPO, 'tools/pilot_m/pilot_m_daily.py'))
PM = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(PM)
san = PM.san

LO = int(dt.datetime(2026, 11, 24, 7, 0, tzinfo=TZ7).timestamp() * 1000)
HI = int(dt.datetime(2026, 12, 7, 7, 0, tzinfo=TZ7).timestamp() * 1000)
RX = re.compile(r'^(\d\d)/(\d\d)/(\d{4}) (\d\d):(\d\d):(\d\d)\.(\d{3})\s+(\w+)\s+\[([^\]]*)\]\s+(\S+):\s?(.*)$')
R_SUB = re.compile(r'\[C3-LIVE\] SUBMIT (\S+) (\S+) SUBMITTED cid=(c3-(\S+)-(\d+)-(\d+)) qty=\S+ budget=\S+ legIdx=(\d+) '
                   r'notional=\S+ U_before=(\S+)')
R_FE = re.compile(r'\[C3-LIVE-EXEC\] FILL (\S+) (c3-\S+) qty=\S+ avg=(\S+) ref=(\S+)')
R_FS = re.compile(r'\[C3-LIVE-FILL\] xac nhan qua stream (\S+) (c3-\S+) qty=\S+ avg=(\S+) ref=(\S+)')
R_PX = re.compile(r'\[C3-LIVE-(?:EXEC|FILL)\] (\S+) (c3-\S+) PX_CORRECTED (?:\S+ )?-> (\S+)')
R_SFIL = re.compile(r'\[C3-LIVE-FILL\] (\S+) stop khop (\S+)@(\S+) \(stop=(\S+) truot=(\S+)\)')
R_TS = re.compile(r'\[C3-LIVE-TRAIL\] TIME-STOP (\S+) entry=\S+ px=(\S+) gio_giu=(\S+)')
R_CLOS = re.compile(r'\[C3-LIVE\] cum (\S+) DA DONG tren san \(([^)]*)\)')
R_BOOK = re.compile(r'\[C3-LIVE-BOOK\] dong cum (\S+) ly do=(\S+) legs=(\d+) qty=\S+ avg=\S+ exitQty=\S+ exitAvg=(\S+)')
R_ARM = re.compile(r'\[C3-LIVE-TRAIL\] arm (\S+) ')
R_C2 = re.compile(r'\[KILLSW\] C2_WARN symbol=(\S+) side=\S+ adverse=(\S+)')
R_OIG = re.compile(r'\[OI-GUARD-2\] oi_feat pipeline STALE age=(\d+)m')


def tms(m):
    d = dt.datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)), int(m.group(4)), int(m.group(5)), int(m.group(6)),
                    int(m.group(7)) * 1000, tzinfo=TZ7)
    return int(d.timestamp() * 1000)


def dday(t):
    return (dt.datetime.fromtimestamp((t - 7 * 3600000) / 1000.0, TZ7)).date().isoformat()


def fmt(t):
    return dt.datetime.fromtimestamp(t / 1000.0, TZ7).strftime('%Y-%m-%d %H:%M:%S')


def q(v, p):
    if not v:
        return None
    s = sorted(v)
    k = (len(s) - 1) * p
    i = int(k)
    j = min(i + 1, len(s) - 1)
    return s[i] + (s[j] - s[i]) * (k - i)


def stat(v):
    if not v:
        return {'n': 0}
    return {'n': len(v), 'min': round(min(v), 2), 'p10': round(q(v, 0.1), 2), 'median': round(q(v, 0.5), 2),
            'mean': round(statistics.mean(v), 2), 'p90': round(q(v, 0.9), 2), 'max': round(max(v), 2)}


def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', stream=sys.stderr)
    out = sys.argv[1]
    files = sorted(glob.glob(os.path.join(HOME, 'claude_master/pull242/2026-12-06/logs/full.log*')))
    LOG.info('files %s', files)
    sub, fills, pxc, sfil, ts_px, clos, book, c2, latch, ksx = {}, {}, {}, [], {}, [], [], [], [], []
    open_cl = {}   # sym -> (t_open leg0, legs)
    closed = []
    per = {}
    oig_days = {}
    n_lines = 0
    last_t = None
    def P(d):
        return per.setdefault(d, {'SUBMIT': 0, 'SUBMIT_level': {}, 'FILL': 0, 'CLOS': 0, 'ARM': 0, 'ERROR': 0, 'RETRY_OK': 0,
                                  'GOAWAY': 0, 'OI_GUARD2': 0, 'S1_SKIP_TICK': 0, 'MINUTE_INCOMPLETE': 0, 'C2_WARN': 0,
                                  'LATCH': 0, 'KILLSW_khac': 0, 'KS_BLOCKED': 0, 'SFIL': 0})
    for f in files:
        with gzip.open(f, 'rt', encoding='utf-8', errors='replace') as fh:
            for raw in fh:
                m = RX.match(raw)
                if not m:
                    continue
                t = tms(m)
                msg = m.group(11).rstrip('\n')
                lvl = m.group(8)
                last_t = t
                # trang thai cum tu dau log (de biet thoi diem mo cum dong trong cua so)
                ms_ = R_SUB.search(msg)
                if ms_:
                    sym, k = ms_.group(1), int(ms_.group(7))
                    if k == 0:
                        open_cl[sym] = {'t0': t, 'level0': ms_.group(2), 'dca': 0}
                    elif sym in open_cl:
                        open_cl[sym]['dca'] += 1
                mc = R_CLOS.search(msg)
                if mc and LO <= t < HI:
                    sym = mc.group(1)
                    oc = open_cl.get(sym)
                    closed.append({'t': fmt(t), 'D': dday(t), 'symbol': sym, 'ly_do': mc.group(2),
                                   'mo_luc': fmt(oc['t0']) if oc else None, 'level0': oc['level0'] if oc else None,
                                   'gio_giu': round((t - oc['t0']) / 3600000.0, 2) if oc else None,
                                   'so_leg_dca_log': oc['dca'] if oc else None})
                if mc:
                    open_cl.pop(mc.group(1), None)
                if not (LO <= t < HI):
                    continue
                n_lines += 1
                d = dday(t)
                pd = P(d)
                if lvl == 'ERROR':
                    pd['ERROR'] += 1
                if ms_:
                    pd['SUBMIT'] += 1
                    lv = ms_.group(2)
                    pd['SUBMIT_level'][lv] = pd['SUBMIT_level'].get(lv, 0) + 1
                    barmin = int(ms_.group(5))
                    sub[ms_.group(3)] = {'t': t, 'D': d, 'symbol': ms_.group(1), 'level': lv, 'legIdx': int(ms_.group(7)),
                                         'U_before': float(ms_.group(8)), 'lat_close_ms': t - (barmin * 60000 + 60000)}
                    continue
                for rx in (R_FE, R_FS):
                    mf = rx.search(msg)
                    if mf and mf.group(2) not in fills:
                        fills[mf.group(2)] = {'t': t, 'avg': float(mf.group(3)), 'ref': float(mf.group(4))}
                        pd['FILL'] += 1
                mp = R_PX.search(msg)
                if mp:
                    pxc[mp.group(2)] = float(mp.group(3))
                m2 = R_SFIL.search(msg)
                if m2:
                    sfil.append({'t': fmt(t), 'D': d, 'symbol': m2.group(1), 'truot_bps': float(m2.group(5)) * 1e4})
                    pd['SFIL'] += 1
                m3 = R_TS.search(msg)
                if m3:
                    ts_px[m3.group(1)] = float(m3.group(2))
                mb = R_BOOK.search(msg)
                if mb:
                    e = {'t': fmt(t), 'D': d, 'symbol': mb.group(1), 'ly_do': mb.group(2), 'legs': int(mb.group(3))}
                    if mb.group(2) == 'TIME_STOP_168H' and mb.group(1) in ts_px:
                        e['truot_ra_bps'] = (1 - float(mb.group(4)) / ts_px[mb.group(1)]) * 1e4
                    book.append(e)
                if mc:
                    pd['CLOS'] += 1
                if R_ARM.search(msg):
                    pd['ARM'] += 1
                if 'GET retry OK' in msg:
                    pd['RETRY_OK'] += 1
                if 'GOAWAY' in msg:
                    pd['GOAWAY'] += 1
                mo = R_OIG.search(msg)
                if mo:
                    pd['OI_GUARD2'] += 1
                    oig_days.setdefault(d, []).append((fmt(t), int(mo.group(1))))
                if '[S1] skip tick' in msg:
                    pd['S1_SKIP_TICK'] += 1
                if '[MINUTE-INCOMPLETE] phut=' in msg:
                    pd['MINUTE_INCOMPLETE'] += 1
                if 'KS_BLOCKED' in msg:
                    pd['KS_BLOCKED'] += 1
                mw = R_C2.search(msg)
                if mw:
                    pd['C2_WARN'] += 1
                    c2.append({'t': fmt(t), 'symbol': mw.group(1), 'adverse_bps': round(float(mw.group(2)) * 1e4, 1)})
                if msg.startswith('[KILLSW] LATCH'):
                    pd['LATCH'] += 1
                    latch.append(san(fmt(t) + ' ' + msg))
                elif msg.startswith('[KILLSW]') and not msg.startswith('[KILLSW] HOURLY') and not msg.startswith('[KILLSW] C2_WARN'):
                    pd['KILLSW_khac'] += 1
                    ksx.append(san(fmt(t) + ' ' + msg)[:300])
    # truot vao
    s_in = []
    for cid, s in sub.items():
        f = fills.get(cid)
        if not f:
            s['khop'] = False
            continue
        avg = pxc.get(cid, f['avg'])
        s['khop'] = True
        s['s_in_bps'] = (avg / f['ref'] - 1) * 1e4
        s['lat_fill_ms'] = f['t'] - s['t']
        s_in.append(s)
    lat_close = [s['lat_close_ms'] / 1000.0 for s in sub.values()]
    lat_fill = [s['lat_fill_ms'] / 1000.0 for s in s_in]
    res = {
        'cua_so': [fmt(LO), fmt(HI)], 'file_log': [os.path.basename(x) for x in files], 'so_dong_cua_so': n_lines,
        'dong_cuoi_log': fmt(last_t) if last_t else None,
        'theo_ngay': per,
        'cum_dong': closed,
        'cum_dong_theo_ly_do': {},
        'book': book,
        'truot_vao_bps': {'tat_ca': stat([s['s_in_bps'] for s in s_in]),
                          'theo_level': {lv: stat([s['s_in_bps'] for s in s_in if s['level'] == lv])
                                         for lv in sorted(set(s['level'] for s in s_in))},
                          'theo_ngay': {d: stat([s['s_in_bps'] for s in s_in if s['D'] == d]) for d in sorted(set(s['D'] for s in s_in))},
                          'so_leg_gt_170': sum(1 for s in s_in if s['s_in_bps'] > 170),
                          'so_leg_gt_250': sum(1 for s in s_in if s['s_in_bps'] > 250)},
        'truot_ra_trailing_bps': {'tat_ca': stat([x['truot_bps'] for x in sfil]),
                                  'theo_ngay': {d: stat([x['truot_bps'] for x in sfil if x['D'] == d]) for d in sorted(set(x['D'] for x in sfil))},
                                  'so_SFIL_gt_100': sum(1 for x in sfil if x['truot_bps'] > 100),
                                  'so_SFIL_gt_250': sum(1 for x in sfil if x['truot_bps'] > 250)},
        'truot_ra_time_stop_bps': stat([b['truot_ra_bps'] for b in book if 'truot_ra_bps' in b]),
        'do_tre_s': {'SUBMIT_sau_dong_nen': stat(lat_close), 'FILL_sau_SUBMIT': stat(lat_fill)},
        'so_SUBMIT': len(sub), 'so_khop': len(s_in), 'so_khong_khop': sum(1 for s in sub.values() if not s.get('khop')),
        'C2_WARN': c2, 'LATCH': latch, 'KILLSW_khac': ksx,
        'OI_GUARD2': {d: {'n': len(v), 'dau': v[0], 'cuoi': v[-1]} for d, v in oig_days.items()},
        'leg_chi_tiet': sorted(({'t': fmt(s['t']), 'symbol': s['symbol'], 'level': s['level'], 'legIdx': s['legIdx'],
                                 's_in_bps': round(s.get('s_in_bps'), 1) if s.get('khop') else None,
                                 'lat_close_s': round(s['lat_close_ms'] / 1000.0, 2)} for s in sub.values()), key=lambda x: x['t']),
    }
    for c in closed:
        res['cum_dong_theo_ly_do'][c['ly_do']] = res['cum_dong_theo_ly_do'].get(c['ly_do'], 0) + 1
    gg = [c['gio_giu'] for c in closed if c['gio_giu'] is not None]
    res['gio_giu_cum_dong'] = stat(gg)
    cum = 0
    for i, c in enumerate(closed):
        c['thu_tu'] = i + 1
    res['cum_thu_30'] = closed[29] if len(closed) >= 30 else None
    res['cum_dang_mo_cuoi_cua_so'] = sorted(open_cl.keys()) if last_t and last_t < HI + 2 * 3600000 else None
    # cron monitor
    rows = []
    for p in (os.path.join(HOME, 'claude_master/deploy/golive_monitor_cron.log.1'), os.path.join(HOME, 'claude_master/deploy/golive_monitor_cron.log')):
        if not os.path.isfile(p):
            continue
        with open(p, encoding='utf-8', errors='replace') as fh:
            for raw in fh:
                if raw.startswith('[20') and 'TOM TAT:' in raw:
                    try:
                        t = int(dt.datetime.strptime(raw[1:20], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ7).timestamp() * 1000)
                    except ValueError:
                        continue
                    rows.append(t)
    rows = sorted(set(r for r in rows if LO - 3600000 <= r < HI))
    gaps = []
    for a, b in zip(rows, rows[1:]):
        if b - a > 10 * 60000 and b > LO:
            gaps.append({'tu': fmt(a), 'den': fmt(b), 'phut': round((b - a) / 60000.0, 1)})
    res['cron_TOM_TAT'] = {'so_dong': sum(1 for r in rows if LO <= r < HI),
                           'theo_ngay': {}, 'khoang_trong_gt_10p': gaps}
    for r in rows:
        if LO <= r < HI:
            d = dday(r)
            res['cron_TOM_TAT']['theo_ngay'][d] = res['cron_TOM_TAT']['theo_ngay'].get(d, 0) + 1
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(res, fh, ensure_ascii=True, indent=1, sort_keys=True)
    LOG.info('xong: %d dong, %d SUBMIT, %d khop, %d cum dong, %d SFIL', n_lines, len(sub), len(s_in), len(closed), len(sfil))


if __name__ == '__main__':
    main()
