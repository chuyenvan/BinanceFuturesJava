"""P3 - ENGINE THOAT Python tai lap sim Java commit a8690d46 (jar cc0f9d11), cau hinh baseline prof_run dc468e3f.
Tu ~/claude_master/w3/add24_wt/research/exitfit/exit_engine.py (T170) - sua theo Java a8690d46:
  SIM = research/SimulatorMarketLevelTicker1MStopLoss.java, OTI = research/OrderTargetInfoTest.java,
  TU = tradecore/TradeUtils.java, CS = client/ClientSingleton.java, UT = utils/Utils.java.
Thu tu trong MOT nen cua cum dang chay (SIM:1000-1111, startUpdateOldOrderTrading):
  1 updatePriceByKlineSimple: lastPrice=close; minPrice=min(minPrice, LOW); timeUpdate=t; [funding mark]   OTI:133-149
  2 [PRE_ARM_SL: tat o baseline]
  3 LOSER TIME-STOP (chi khi priceSL==null; neo = leg DAU): t-anchor > TS*h -> neu EXT>0 & t-anchor <= (TS+EXT)*h &
    floorDiv(t, 86400000) thuoc tap ngay => hoan; nguoc lai dong STOP_LOSS_DONE tai min(open, close)          SIM:1042-1060
  4 [COND_EXIT / TAKE_PROFIT: tat]
  5 cong arm: HIGH >= priceEntry*(1+arm) (float32) hoac priceSL != null:                                  SIM:1098-1111
      updateStatusNew: SL null: rateLoss=(HIGH-entry)/entry > arm => SL=calPriceTarget(entry, SELL, -trailRate),
        minPrice=lastPrice(close), KHONG khop nen nay (BLOCK_INTRABAR_LOOKAHEAD);                          OTI:185-209
      SL co: minPrice <= SL => dong; status STOP_MARKET_DONE neu SL>entry (nguoc lai STOP_LOSS_DONE),
        gia = min(SL, OPEN)                                                                                 OTI:210-240
      chua dong => updateTPSL: rateLoss=(HIGH-entry)/entry >= arm => SL moi; neu SL moi > SL & > entry thi
        SL=SL moi, minPrice=lastPrice                                                                       OTI:246-268
  trailRate = trailFromCap(peak, cap): gap=min(peak*GIVEBACK, cap); r=peak-gap; r=Math.round(r/0.005f)*0.005f TU:52-58
  calPriceTarget: chg=(-r)*entry; res=entry-chg; normalizePrice(FLOOR theo tick, setScale HALF_UP)           UT:281-292, CS:217-238
Sau buoc cap nhat cua tick: leg moi (DCA) => mergeOrder: margin/qty cong don float32 theo thu tu leg, entry=margin/qty,
  minPrice=close nen leg, priceSL=null, timeStart=leg moi; anchor time-stop + firstEntryPrice giu leg dau.  SIM:1199-1260
Delist (SIM:465-480, 905-913): moc gio (t%1h==0, t%1d!=0) KHONG co nen va timeUpdate < t-2d => dong tai lastPrice,
  end = timeUpdate.
Cum duoc tao CUOI tick vao lenh => nen dau tien duoc xu ly la nen SAU phut vao.
TAI LAP: leg DCA lay dung ledger (thoi diem, gia, qty); engine KHONG tu quyet DCA (sim chi xet DCA o tick co tin hieu).
Phan thuc te (CHUA chay): arm / giveback / cap / ts_hours / ext / extra_dca la doi so."""
import os
import json
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

import numpy as np

F = np.float32
H = 3600000
DAY = 86400000
PIN = '/home/ubuntu/java/exchange_info_pin.json'


class Params:
    def __init__(self, arm=0.07, giveback=1.0, cap=0.03, step=0.005, ts_hours=168, ext_hours=336, ext_days=None,
                 rate_fee=0.000982, slip=0.000067, extra_dca=None, extra_fill='next_open', peak_mode='high',
                 miss_dca_level=0.5):
        self.arm = F(arm)
        self.giveback = F(giveback)
        self.cap = F(cap)
        self.step = F(step)
        self.ts_hours = int(ts_hours)
        self.ext_hours = int(ext_hours)
        self.ext_days = set(ext_days or ())
        self.rate_fee = F(rate_fee)
        self.slip = F(slip)
        # extra_dca (PHAN THUC TE, ERRATA1 E5 + ERRATA2 F9c): None hoac (x, mult). MOT leg them khi CLOSE nen i <=
        #   firstEntry*(1-x); so tien USDT = mult * (e*q leg dau); khop: 'next_open' (CHINH) = OPEN nen ke tiep (neu cum
        #   chua thoat trong nen i) | 'close' (can tren lac quan) = CLOSE nen i. Tao lai cum nhu mergeOrder (arm reset, VWAP moi).
        if extra_dca is not None and not isinstance(extra_dca, tuple):
            ed = list(extra_dca)
            if len(ed) > 1:
                raise ValueError('extra_dca: chi MOT leg them (ERRATA1 E5)')
            extra_dca = tuple(ed[0]) if ed else None
        self.extra_dca = extra_dca
        if extra_fill not in ('next_open', 'close'):
            raise ValueError('extra_fill phai la next_open | close')
        self.extra_fill = extra_fill
        self.peak_mode = peak_mode
        self.miss_dca_level = F(miss_dca_level)   # ERRATA2 F9b: LOW <= firstEntry*0.5 sau thoat ledger


def load_tick_sizes(path=PIN):
    if not os.path.exists(path):
        return {}
    d = json.load(open(path))
    out = {}
    for s in d['symbols']:
        ts = None
        for grp in s['filters']:
            for f in (grp if isinstance(grp, list) else [grp]):
                if f.get('filterType') == 'PRICE_FILTER':
                    ts = f['tickSize']
        if ts:
            out[s['symbol']] = F(float(ts))
    return out


def _java_repr(x):
    """Java Float.toString ~ chuoi thap phan ngan nhat round-trip float32."""
    return np.format_float_positional(F(x), unique=True, trim='-')


def normalize_floor(price, tick):
    """CS:217-238 normalizePrice. tick None/<=0 => tra nguyen gia."""
    if tick is None or not (tick > 0):
        return F(price)
    bp = Decimal(_java_repr(price))
    bt = Decimal(_java_repr(tick))
    q = (bp / bt).to_integral_value(rounding=ROUND_FLOOR) * bt
    scale = -bt.normalize().as_tuple().exponent
    if scale < 0:
        scale = 0
    q = q.quantize(Decimal(1).scaleb(-scale), rounding=ROUND_HALF_UP)
    return F(float(q))


def java_round_f(x):
    """Math.round(float) = (int)floor(x + 0.5f) (float32)."""
    return int(np.floor(F(F(x) + F(0.5))))


def trail_rate(peak, p):
    """TU:52-58 trailFromCap(peak, cap) voi GIVEBACK."""
    peak = F(peak)
    gap = min(F(peak * p.giveback), p.cap)
    r = F(peak - gap)
    return F(F(java_round_f(F(r / p.step))) * p.step)


def sl_price(entry, rate, tick):
    """UT:281-292 calPriceTarget(SELL, -rate)."""
    chg = F(F(-rate) * F(entry))
    return normalize_floor(F(F(entry) - chg), tick)


def merge_entry(legs):
    """mergeOrder SIM:1199-1212: margin += e*q; qty += q (float32, thu tu leg); entry = margin/qty."""
    m = F(0)
    q = F(0)
    for e, qq in legs:
        m = F(m + F(F(e) * F(qq)))
        q = F(q + F(qq))
    return F(m / q), q


def _delist_hour(t_upd, t_next, inclusive=False):
    """SIM:465-480 + 905-913: moc gio T (T%1h==0, T%1d!=0) trong (t_upd, t_next) khong co nen va t_upd < T-2d."""
    k = (t_upd + 2 * DAY) // H + 1
    while k * H < t_next or (inclusive and k * H == t_next):
        T = k * H
        if T % DAY != 0 and t_upd < T - 2 * DAY:
            return T
        k += 1
    return None


def simulate(legs, bars, p, tick=None, funding=None, bars_until=None, t_ref_exit=None):
    """legs: list (t_ms, entry, qty) tang dan (leg dau = mo cum; leg sau = DCA ledger, phat lai dung thoi diem neu cum
    con mo). bars: dict ts,o,h,l,c (OHLC ep float32 nhu KlineObjectSimple). funding: (settle_ts, rate) hoac None.
    bars_until: cuoi cua so (guard delist khi het nen). t_ref_exit: phut thoat LEDGER (co miss_dca, ERRATA2 F9b).
    Tra dict: ok, status, reason (trail|time|delist|sl_below|bars_end), t_exit, price, legs_final, funding_engine,
    miss_dca, miss_dca_t, bars_end, diag. bars_end: cum con mo o nen cuoi cua so -> price = CLOSE nen cuoi (MTM)."""
    ts = bars['ts']
    o = bars['o'].astype(F, copy=False)
    h = bars['h'].astype(F, copy=False)
    lo = bars['l'].astype(F, copy=False)
    c = bars['c'].astype(F, copy=False)
    t0 = int(legs[0][0])
    i0 = int(np.searchsorted(ts, t0))
    if i0 >= len(ts) or int(ts[i0]) != t0:
        return {'ok': False, 'why': 'no_entry_bar'}
    anchor = t0
    first_entry = F(legs[0][1])
    first_usdt = F(F(legs[0][1]) * F(legs[0][2]))
    cur = [(F(legs[0][1]), F(legs[0][2]))]
    used = [(t0, float(legs[0][1]), float(legs[0][2]))]
    entry, qty = merge_entry(cur)
    minp = c[i0]
    lastp = c[i0]
    t_upd = t0
    sl = None
    n_arm = 0
    nxt = 1
    ex = p.extra_dca
    ex_done = ex is None
    ex_thr = None if ex is None else F(first_entry * F(F(1) - F(ex[0])))
    ex_pending = False
    ts_ms = p.ts_hours * H
    ext_ms = (p.ts_hours + p.ext_hours) * H
    fund_acc = F(0)
    f_last = t0
    fts = frt = None
    if funding is not None:
        fts, frt = funding
    md_thr = F(first_entry * p.miss_dca_level)
    st = {'miss_dca_t': None}
    n = len(ts)
    i = i0 + 1
    dg = {'n_ratchet': 0, 'n_defer_ticks': 0, 'gap_fill': False, 'tick_known': tick is not None and tick > 0,
          'n_dca_merges': 0}

    def res(status, reason, t, price):
        r = _res(status, reason, t, price, n_arm, used, fund_acc, dg)
        r['miss_dca_t'] = st['miss_dca_t']
        r['miss_dca'] = st['miss_dca_t'] is not None
        r['bars_end'] = reason == 'bars_end'
        return r

    while i < n:
        t = int(ts[i])
        # --- delist: moc gio khong co nen trong (t_upd, t) va t_upd < moc - 2d (SIM:465-480, 905-913)
        if t - t_upd > 2 * DAY and _delist_hour(t_upd, t) is not None:
            return res('STOP_LOSS_DONE', 'delist', t_upd, lastp)
        # --- [PHAN THUC TE] leg them khop tai OPEN nen nay (tin hieu tu CLOSE nen truoc) - truoc moi kiem cua nen
        if ex_pending:
            fpx = o[i]
            cur.append((fpx, F(F(first_usdt * F(ex[1])) / fpx)))
            used.append((t, float(fpx), float(cur[-1][1])))
            ex_pending = False
            ex_done = True
            dg['n_dca_merges'] += 1
            entry, qty = merge_entry(cur)
            minp = fpx
            sl = None
        # --- 1 updatePriceByKlineSimple
        lastp = c[i]
        if funding is not None:
            j0 = int(np.searchsorted(fts, f_last, side='right'))
            j1 = int(np.searchsorted(fts, t, side='right'))
            for j in range(j0, j1):
                fund_acc = F(fund_acc + F(F(F(frt[j]) * qty) * lastp))
                f_last = int(fts[j])
        if lo[i] < minp:
            minp = lo[i]
        t_upd = t
        # --- co thieu DCA (ERRATA2 F9b): cum con song SAU phut thoat ledger va LOW cham firstEntry*0.5 (ke ca nen thoat)
        if t_ref_exit is not None and st['miss_dca_t'] is None and t > t_ref_exit and lo[i] <= md_thr:
            st['miss_dca_t'] = t
        # --- 3 time-stop (cum chua arm, neo leg dau)
        if sl is None and t - anchor > ts_ms:
            if p.ext_hours > 0 and t - anchor <= ext_ms and (t // DAY) in p.ext_days:
                dg['n_defer_ticks'] += 1
            else:
                return res('STOP_LOSS_DONE', 'time', t, F(min(o[i], c[i])))
        # --- 5 cong arm / trailing
        peak = c[i] if p.peak_mode == 'close' else h[i]
        if peak >= F(entry * F(F(1) + p.arm)) or sl is not None:
            if sl is None:
                rate = F(F(peak - entry) / entry)
                if rate > p.arm:
                    sl = sl_price(entry, trail_rate(rate, p), tick)
                    minp = lastp
                    n_arm += 1
            else:
                if minp <= sl:
                    stt = 'STOP_MARKET_DONE' if sl > entry else 'STOP_LOSS_DONE'
                    dg['gap_fill'] = bool(o[i] < sl)
                    return res(stt, 'trail' if sl > entry else 'sl_below', t, F(min(sl, o[i])))
                rate = F(F(peak - entry) / entry)
                if rate >= p.arm:
                    sl_new = sl_price(entry, trail_rate(rate, p), tick)
                    if F(sl_new - sl) > 0 and sl_new > entry:
                        sl = sl_new
                        minp = lastp
                        dg['n_ratchet'] += 1
        # --- sau cap nhat: leg DCA (ledger) tai phut t => mergeOrder
        merged = False
        while nxt < len(legs) and int(legs[nxt][0]) == t:
            cur.append((F(legs[nxt][1]), F(legs[nxt][2])))
            used.append((int(legs[nxt][0]), float(legs[nxt][1]), float(legs[nxt][2])))
            nxt += 1
            merged = True
        if nxt < len(legs) and int(legs[nxt][0]) < t:
            return {'ok': False, 'why': 'dca_leg_bar_missing', 't': int(legs[nxt][0])}
        # --- [PHAN THUC TE] tin hieu leg them: CLOSE nen nay <= nguong (cum chua thoat trong nen nay)
        if not ex_done and not ex_pending and c[i] <= ex_thr:
            if p.extra_fill == 'close':
                cur.append((c[i], F(F(first_usdt * F(ex[1])) / c[i])))
                used.append((t, float(c[i]), float(cur[-1][1])))
                ex_done = True
                merged = True
            else:
                ex_pending = True
        if merged:
            dg['n_dca_merges'] += 1
            entry, qty = merge_entry(cur)
            minp = c[i]
            sl = None
        i += 1
    # het nen trong cua so: neu biet cua so ket thuc tai bars_until (thang sau huy niem yet khong co nen) => guard delist
    if bars_until is not None and n and bars_until - t_upd > 2 * DAY and _delist_hour(t_upd, bars_until, True) is not None:
        return res('STOP_LOSS_DONE', 'delist', t_upd, lastp)
    if n <= i0 + 1:
        return {'ok': False, 'why': 'no_bars_after_entry'}
    # con mo o cuoi cua so: trang thai RO + MTM tai CLOSE nen cuoi (khong bao gio lang le bo; ERRATA2 F9b)
    r = res('OPEN_AT_WINDOW_END', 'bars_end', t_upd, lastp)
    r['armed'] = sl is not None
    return r


def _res(status, reason, t, price, n_arm, used, fund, dg=None):
    return {'ok': True, 'status': status, 'reason': reason, 't_exit': int(t), 'price': float(F(price)),
            'n_arm': n_arm, 'legs_used': len(used), 'legs_final': list(used), 'funding_engine': float(fund),
            'diag': dict(dg or {})}


def cluster_return(res, p, funding_cluster=None):
    """E5: loi suat cum = tong PnL leg / VON TOI DA da dung (= tong e*q moi leg, lev 1). funding None => dung engine."""
    f = res['funding_engine'] if funding_cluster is None else funding_cluster
    pn = leg_pnl(res['legs_final'], res['price'], p, funding_cluster=f)
    cap = sum(float(F(F(e) * F(q))) for _, e, q in res['legs_final'])
    return sum(pn) / cap, sum(pn), cap


def leg_pnl(legs_used, price, p, funding_cluster=0.0):
    """OTI:274-300 calTp tung leg (float32); funding ca cum gan vao leg dau."""
    out = []
    pr = F(price)
    for k, (_, e, q) in enumerate(legs_used):
        e = F(e)
        q = F(q)
        tp = F(F(q * F(pr - e)) - F(F(q * e) * p.rate_fee))
        tp = F(tp - F(F(F(q * e) * p.slip) * F(2)))
        if k == 0:
            tp = F(tp - F(funding_cluster))
        out.append(float(tp))
    return out
