#!/usr/bin/env python3
"""A1 audit EM0 -- tinh lai DOC LAP (khong import code claw). Chi doc out/agg, out/kl (du lieu claw cat) + printDone.
Ghi ket qua vao ~/claude_master/w3/emicro/audit/a1_recalc.json"""
import glob, json, os, sys, csv
import numpy as np, pandas as pd
from scipy.stats import spearmanr

W = '/home/ubuntu/claude_master/w3/emicro'
AUD = W + '/audit'
PD = '/home/ubuntu/kaggle_sim/out/tsx-x14-%s/storage/printDone.csv'
SEEDS = ['a1', 's7', 's13', 's21', 's99', 's123', 's777', 's2024']
H = 3600000; MN = 60000; DAY = 86400000
TDEV = 1718470800000          # 2024-06-16 00:00 +07
TMAX = 1719792000000          # 2024-07-01 UTC
R = {}

def ms_bound(s):  # +07 local string -> utc ms
    return int((pd.Timestamp(s) - pd.Timedelta(hours=7)).value // 10**6)
PB = [('2021H2', 0, ms_bound('2022-01-01')), ('2022', ms_bound('2022-01-01'), ms_bound('2023-01-01')),
      ('2023', ms_bound('2023-01-01'), ms_bound('2024-01-01')), ('2024H1', ms_bound('2024-01-01'), TDEV)]
def per(s):
    for n, a, b in PB:
        if a <= s < b: return n
    return None

# ---------- 1. legs ----------
legs = []
bad_lines = {}
for sd in SEEDS:
    with open(PD % sd) as f:
        rd = csv.reader(f); hdr = [h.strip() for h in next(rd)]; nh = len(hdr)
        nbad = sum(1 for row in rd if len(row) != nh)
    bad_lines[sd] = nbad
    d = pd.read_csv(PD % sd, on_bad_lines='skip', dtype=str)
    d.columns = [c.strip() for c in d.columns]
    st = pd.to_datetime(d['start'].str.strip(), format='%Y%m%d %H:%M', errors='coerce')
    en = pd.to_datetime(d['end'].str.strip(), format='%Y%m%d %H:%M', errors='coerce')
    x = pd.DataFrame({'seed': sd, 'sym': d['sym'].str.strip(), 'level': d['level'].str.strip(),
                      's_ms': (st - pd.Timedelta(hours=7)).astype('int64') // 10**6,
                      'e_ms': (en - pd.Timedelta(hours=7)).astype('int64') // 10**6,
                      'st_ok': st.notna() & en.notna()})
    for c in ('entry', 'margin', 'pnl', 'profit', 'quantity', 'pred15m', 'symbolPred'):
        x[c] = pd.to_numeric(d[c], errors='coerce')
    x['row'] = np.arange(len(x))
    x = x[x['st_ok'] & x[['entry', 'margin', 'pnl', 'profit', 'quantity']].notna().all(axis=1)]
    x = x[x['s_ms'] < TDEV].copy()
    legs.append(x)
L = pd.concat(legs, ignore_index=True)
L['period'] = L['s_ms'].map(per)
R['bad_csv_lines'] = bad_lines
R['n_legs'] = int(len(L))
L = L.sort_values(['seed', 's_ms', 'row'], kind='mergesort')
L['is_first'] = ~L.duplicated(['seed', 'sym', 'e_ms'], keep='first')
R['n_first'] = int(L['is_first'].sum())
R['n_dca'] = int((L['level'] == 'DCA_LEVEL1').sum())
R['n_first_dca'] = int((L['is_first'] & (L['level'] == 'DCA_LEVEL1')).sum())
R['n_nonfirst_nondca'] = int((~L['is_first'] & (L['level'] != 'DCA_LEVEL1')).sum())
R['levels'] = L['level'].value_counts().to_dict()
ev = L.groupby(['sym', 's_ms']).agg(med=('margin', 'median')).reset_index()
a1 = L[L['seed'] == 'a1']
R['a1_dup_symstart'] = int(a1.duplicated(['sym', 's_ms']).sum())
a1m = a1.groupby(['sym', 's_ms'])['margin'].first().rename('a1m')
ev = ev.merge(a1m, on=['sym', 's_ms'], how='left')
ev['N'] = ev['a1m'].fillna(ev['med'])
ev['period'] = ev['s_ms'].map(per)
ev['day'] = (ev['s_ms'] + 7 * H) // DAY
R['n_events'] = int(len(ev)); R['n_syms'] = int(ev['sym'].nunique())
R['by_period_counts'] = {p: dict(legs=int((L.period == p).sum()), first=int(((L.period == p) & L.is_first).sum()),
                                 events=int((ev.period == p).sum())) for p, _, _ in PB}
CE = pd.read_parquet(W + '/out/events.parquet')
m = ev.merge(CE, on=['sym', 's_ms'], how='outer', indicator=True, suffixes=('', '_c'))
R['events_vs_claw'] = dict(both=int((m._merge == 'both').sum()), only_me=int((m._merge == 'left_only').sum()),
                           only_claw=int((m._merge == 'right_only').sum()),
                           N_maxreldiff=float(((m.N - m.N_c).abs() / m.N).max()))
ev = ev.merge(CE[['sym', 's_ms', 'eid']], on=['sym', 's_ms'], how='left')

def load_agg(sym):
    fs = sorted(glob.glob(W + '/out/agg/%s_*.npz' % sym))
    T, P, Q, M, CE_, CT, CP = [], [], [], [], [], [], []
    for f in fs:
        z = np.load(f)
        day = f.rsplit('_', 1)[1][:-4]
        d0 = int(pd.Timestamp(day).value // 10**6)
        t = z['t']
        if len(t):
            assert t.min() >= d0 and t.max() < d0 + DAY, f
        T.append(t); P.append(z['p']); Q.append(z['q']); M.append(z['m'])
        CE_.append(z['close_eid']); CT.append(z['close_t']); CP.append(z['close_p'])
    t = np.concatenate(T); o = np.argsort(t, kind='stable')
    assert len(t) == 0 or t.max() < TMAX
    return dict(t=t[o], p=np.concatenate(P)[o], q=np.concatenate(Q)[o], m=np.concatenate(M)[o].astype(bool),
                ce=np.concatenate(CE_), ct=np.concatenate(CT), cp=np.concatenate(CP))
def load_kl(sym):
    fs = sorted(glob.glob(W + '/out/kl/%s_*.npz' % sym))
    if not fs: return None
    zs = [np.load(f) for f in fs]
    t = np.concatenate([z['t'] for z in zs]); o = np.argsort(t, kind='stable')
    t = t[o]
    u, iu = np.unique(t, return_index=True)
    c = np.concatenate([z['c'] for z in zs])[o][iu]; q = np.concatenate([z['q'] for z in zs])[o][iu]
    tb = np.concatenate([z['tbq'] for z in zs])[o][iu]
    assert len(u) == 0 or u.max() < TMAX
    return dict(t=u, c=c, q=q, tb=tb)

def vwap(t, p, q, m, start, N):
    a = np.searchsorted(t, start, 'left'); b = np.searchsorted(t, start + 30000, 'right')
    tt, pp, qq = t[a:b][~m[a:b]], p[a:b][~m[a:b]], q[a:b][~m[a:b]]
    if len(tt) == 0: return np.nan, 'noprint'
    nt = pp * qq
    k3 = int(np.searchsorted(tt, start + 3000, 'right'))
    if nt[:k3].sum() >= N: flag, n_use = 'ok', k3
    elif nt.sum() >= N: flag, n_use = 'thin', len(tt)
    else:
        return N / (qq.sum() + (N - nt.sum()) / pp.max()), 'short'
    cum = 0.0; qs = 0.0
    for i in range(n_use):
        if cum + nt[i] >= N:
            qs += (N - cum) / pp[i]; return N / qs, flag
        cum += nt[i]; qs += qq[i]
    raise RuntimeError

rows = []; aggstat = dict(n_prints=0, n_taker_buy=0); klsan = dict(n=0, tb_gt_q=0)
close_chk = dict(n=0, eid_window_ok=0)
for sym, g in ev.groupby('sym'):
    A = load_agg(sym); K = load_kl(sym)
    aggstat['n_prints'] += len(A['t']); aggstat['n_taker_buy'] += int((~A['m']).sum())
    if K is not None:
        klsan['n'] += len(K['t']); klsan['tb_gt_q'] += int((K['tb'] > K['q'] * (1 + 1e-9)).sum())
    cmap = {int(e): (int(tt), float(pp)) for e, tt, pp in zip(A['ce'], A['ct'], A['cp'])}
    for e in g.itertuples():
        s = int(e.s_ms)
        ct, cp = cmap.get(int(e.eid), (-1, np.nan))
        close_chk['n'] += 1
        if ct >= 0 and ct < s + MN and ct >= s - 10 * MN: close_chk['eid_window_ok'] += 1
        klc = np.nan; klc_prev = np.nan
        if K is not None:
            i = np.searchsorted(K['t'], s)
            if i < len(K['t']) and K['t'][i] == s: klc = float(K['c'][i])
            j = np.searchsorted(K['t'], s - MN)
            if j < len(K['t']) and K['t'][j] == s - MN: klc_prev = float(K['c'][j])
        a = np.searchsorted(A['t'], s + MN, 'left'); b = np.searchsorted(A['t'], s + 2 * MN, 'left')
        c_next = float(A['p'][b - 1]) if b > a else np.nan
        cM = klc if np.isfinite(klc) else cp
        rec = dict(eid=int(e.eid), sym=sym, s_ms=s, N=float(e.N), period=e.period, day=int(e.day),
                   cM_kl=klc, cM_claw=cp, c_prev=klc_prev, c_next=c_next)
        for L_ in (0.25, 0.10, 0.50):
            for tau in (64.5, 66.5):
                P_, fl = vwap(A['t'], A['p'], A['q'], A['m'], s + int(round((tau + L_) * 1000)), float(e.N))
                rec['c_%s_%s' % (tau, L_)] = (P_ / cM - 1) * 1e4
                rec['f_%s_%s' % (tau, L_)] = fl
        for L_ in ('0.25', '0.1', '0.5'):
            rec['d_' + L_] = rec['c_66.5_' + L_] - rec['c_64.5_' + L_]
        rows.append(rec)
X = pd.DataFrame(rows)
R['agg_sanity'] = dict(aggstat, share_taker_buy=aggstat['n_taker_buy'] / max(aggstat['n_prints'], 1))
R['kl_sanity'] = klsan
R['close_eid_window_check'] = close_chk
ok = X.cM_kl.notna() & X.cM_claw.notna()
R['V3_recalc'] = dict(n=int(ok.sum()), share_le_1e6=float(((X.cM_kl[ok] / X.cM_claw[ok] - 1).abs() <= 1e-6).mean()))

a1e = a1.merge(X[['sym', 's_ms', 'cM_kl', 'cM_claw', 'c_prev', 'c_next']], on=['sym', 's_ms'], how='left')
def share(col):
    v = a1e[['entry', col]].dropna(); return dict(n=int(len(v)), eq=float(((v.entry / v[col] - 1).abs() <= 1e-6).mean()))
R['convention_entry_eq'] = {c: share(c) for c in ('c_prev', 'cM_kl', 'cM_claw', 'c_next')}

rng = np.random.default_rng(20261203)
def boot(df, col):
    v = df[[col, 'day']].dropna()
    u, inv = np.unique(v.day.values, return_inverse=True)
    sd = np.bincount(inv, weights=v[col].values); cd = np.bincount(inv)
    idx = rng.integers(0, len(u), (2000, len(u)))
    bm = sd[idx].sum(1) / cd[idx].sum(1)
    return dict(n=int(len(v)), mean=float(v[col].mean()), lo=float(np.percentile(bm, 5)), hi=float(np.percentile(bm, 95)), n_day=int(len(u)))
T = {}
for p in ('2021H2', '2022', '2023', '2024H1'):
    g = X[X.period == p]
    T[p] = dict(main=boot(g, 'd_0.25'), d010=float(g['d_0.1'].mean()), d050=float(g['d_0.5'].mean()))
T['POOLED'] = dict(main=boot(X, 'd_0.25'), d010=float(X['d_0.1'].mean()), d050=float(X['d_0.5'].mean()))
T['flags_main'] = X['f_66.5_0.25'].value_counts().to_dict()
Sn = float(a1['margin'].sum()); Sp = float(a1['pnl'].sum())
md = T['POOLED']['main']['mean']
T['cond'] = dict(a=bool(md >= 2 and T['POOLED']['main']['lo'] > 0),
                 b_npos=int(sum(T[p]['main']['mean'] > 0 for p in ('2021H2', '2022', '2023', '2024H1'))),
                 c=bool(T['POOLED']['d050'] > 0), S_notional_a1=Sn, S_pnl_a1=Sp, gain=md / 1e4 * Sn, thr=0.01 * Sp,
                 d=bool(md / 1e4 * Sn >= 0.01 * Sp), delta_needed_bps=0.01 * Sp / Sn * 1e4, n_a1_legs=int(len(a1)))
R['timing'] = T
TE = pd.read_parquet(W + '/out/timing_events.parquet')[['eid', 'd_main', 'd_050', 'd_010', 'close_M']]
J = X.merge(TE, on='eid', how='inner')
both = J['d_0.25'].notna() & J['d_main'].notna()
R['timing_vs_claw_all'] = dict(n=int(len(J)), n_both=int(both.sum()),
                               maxabsdiff=float((J['d_0.25'] - J['d_main'])[both].abs().max()),
                               n_diff_gt_1e6=int(((J['d_0.25'] - J['d_main'])[both].abs() > 1e-6).sum()),
                               nan_mismatch=int((J['d_0.25'].isna() != J['d_main'].isna()).sum()))
r2 = np.random.default_rng(20261203)
pick = J.iloc[r2.choice(len(J), 30, replace=False)]
R['timing_sample30'] = [dict(eid=int(r.eid), sym=r.sym, s_ms=int(r.s_ms), N=round(r.N, 2),
                             d_me=round(float(r['d_0.25']), 4) if np.isfinite(r['d_0.25']) else None,
                             d_claw=round(float(r.d_main), 4) if np.isfinite(r.d_main) else None) for _, r in pick.iterrows()]
X.to_parquet(AUD + '/a1_timing_events.parquet', index=False)

F = L[(L.seed == 'a1') & L.is_first].copy()
KC = {}
def feats(sym, s):
    if sym not in KC: KC[sym] = load_kl(sym)
    K = KC[sym]
    if K is None: return np.nan, np.nan
    tt = s + MN * np.arange(-14, 1)
    idx = np.minimum(np.searchsorted(K['t'], tt), len(K['t']) - 1)
    if not (K['t'][idx] == tt).all(): return np.nan, np.nan
    q = K['q'][idx]; tb = K['tb'][idx]
    f1 = 1 - 2 * tb.sum() / q.sum()
    num = (q - tb).sum()
    tw = s + MN * np.arange(-10094, -14)
    assert len(tw) == 10080
    j = np.minimum(np.searchsorted(K['t'], tw), len(K['t']) - 1)
    have = K['t'][j] == tw
    if have.mean() < 0.8 or num <= 0: return f1, np.nan
    x = np.where(have, K['q'][j] - K['tb'][j], 0.0)
    cs = np.convolve(x, np.ones(15), 'valid'); okw = np.convolve(have.astype(float), np.ones(15), 'valid') == 15
    med = np.median(cs[okw]) if okw.any() else np.nan
    return f1, (np.log(num) - np.log(med)) if med > 0 else np.nan
ff = [feats(r.sym, int(r.s_ms)) for r in F.itertuples()]
F['F1'] = [a for a, b in ff]; F['F2'] = [b for a, b in ff]
F['day'] = (F.s_ms + 7 * H) // DAY
S = F[F.period.isin(['2022', '2023', '2024H1'])]
rngf = np.random.default_rng(20261203)
FL = dict(n_first_a1=int(len(F)), n_sample=int(len(S)), n_days=int(S.day.nunique()))
for nm in ('F1', 'F2'):
    v = S[[nm, 'profit', 'day']].dropna()
    ic = float(spearmanr(v[nm], v.profit).statistic)
    u = v.day.unique(); grp = {d: np.flatnonzero(v.day.values == d) for d in u}
    bs = []
    for b in range(2000):
        ii = np.concatenate([grp[u[k]] for k in rngf.integers(0, len(u), len(u))])
        bs.append(spearmanr(v[nm].values[ii], v.profit.values[ii]).statistic)
    bs = np.array(bs)
    byp = {p: float(spearmanr(*S[S.period == p][[nm, 'profit']].dropna().values.T).statistic) for p in ('2022', '2023', '2024H1')}
    v2 = v[v.profit < v.profit.nlargest(int(np.floor(0.05 * len(v)))).min()]
    FL[nm] = dict(n=int(len(v)), ic=ic, lo025=float(np.percentile(bs, 2.5)), lo05=float(np.percentile(bs, 5)),
                  hi95=float(np.percentile(bs, 95)), p_le0=float((bs <= 0).mean()), by_period=byp,
                  drop_top5=float(spearmanr(v2[nm], v2.profit).statistic),
                  corr_pred15m=float(spearmanr(*S[[nm, 'pred15m']].dropna().values.T).statistic),
                  corr_symbolPred=float(spearmanr(*S[[nm, 'symbolPred']].dropna().values.T).statistic))
CA = pd.read_parquet(W + '/out/flow_a1.parquet')
mm = F.merge(CA[['sym', 's_ms', 'F1', 'F2', 'profit']], on=['sym', 's_ms'], how='outer', indicator=True, suffixes=('', '_c'))
b = mm[mm._merge == 'both']
FL['vs_claw'] = dict(both=int(len(b)), only_me=int((mm._merge == 'left_only').sum()), only_claw=int((mm._merge == 'right_only').sum()),
                     F1_maxabs=float((b.F1 - b.F1_c).abs().max()), F2_maxabs=float((b.F2 - b.F2_c).abs().max()),
                     F2_nan_mismatch=int((b.F2.isna() != b.F2_c.isna()).sum()), profit_maxabs=float((b.profit - b.profit_c).abs().max()))
Fs = F.sort_values(['s_ms', 'sym']).reset_index(drop=True)
for nm in ('F1', 'F2'):
    x = Fs[nm].values; z = np.full(len(x), np.nan); vals = []
    for i in range(len(x)):
        if len(vals) >= 200 and np.isfinite(x[i]):
            z[i] = (x[i] - np.mean(vals)) / np.std(vals, ddof=1)
        if np.isfinite(x[i]): vals.append(x[i])
    Fs['z' + nm] = z
    ss = Fs[Fs.period.isin(['2022', '2023', '2024H1'])][['z' + nm, 'profit']].dropna()
    FL[nm]['ic_on_causal_z_sens'] = float(spearmanr(ss['z' + nm], ss.profit).statistic)
FL['F1_range'] = [float(F.F1.min()), float(F.F1.max())]
FL['F2_nan_first_a1'] = int(F.F2.isna().sum())
R['flow'] = FL

ex = []
r3 = np.random.default_rng(20261203)
cand = a1e[a1e.cM_kl.notna()].reset_index(drop=True)
for k in r3.choice(len(cand), 3, replace=False):
    r = cand.iloc[k]; s = int(r.s_ms)
    A = load_agg(r.sym)
    cm = {int(e): (int(t), float(p)) for e, t, p in zip(A['ce'], A['ct'], A['cp'])}
    eid = int(ev[(ev.sym == r.sym) & (ev.s_ms == s)].eid.iloc[0])
    a = np.searchsorted(A['t'], s + MN)
    nxt = [(int(A['t'][i] - s), float(A['p'][i]), bool(A['m'][i])) for i in range(a, min(a + 5, len(A['t'])))]
    ex.append(dict(sym=r.sym, start_gmt7=str(pd.Timestamp(s, unit='ms') + pd.Timedelta(hours=7)), s_ms=s,
                   utc=str(pd.Timestamp(s, unit='ms')), entry=float(r.entry), kl_close_M_minus1=float(r.c_prev),
                   kl_close_M=float(r.cM_kl), close_M_agg_last_print_relms_p=(cm[eid][0] - s, cm[eid][1]),
                   close_M_plus1_agg=float(r.c_next), first5_prints_after_s60_relms_p_isbm=nxt))
R['convention_examples'] = ex
with open(AUD + '/a1_recalc.json', 'w') as f:
    json.dump(R, f, indent=1, default=float)
print(json.dumps(R, indent=1, default=float))
