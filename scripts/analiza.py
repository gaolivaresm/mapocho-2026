import pickle, json, numpy as np, pandas as pd
from rutas import RES, WORK
out = {}
for scen in ('cerradas',):
    D = pickle.load(open(WORK / f'mc_{scen}.pkl', 'rb')); R = D['res']; H = D['HOURS']; PTS = D['PTS']; X = D['X']
    d4 = (H >= pd.Timestamp('2026-12-04')) & (H < pd.Timestamp('2026-12-05'))
    jLB, jQN = PTS.index('Lo Barnechea / La Dehesa'), PTS.index('Renca / Quinta Normal')
    ok = []
    for r in R:
        lb = r['pts'][d4, jLB].mean(); qn = r['pts'][d4, jQN].mean()
        r['lb4'], r['qn4'] = float(lb), float(qn)
        ok.append(12 <= lb <= 26 and 0.6 <= qn / lb <= 0.95)
    ok = np.array(ok); A = [r for r, o in zip(R, ok) if o]
    print(scen, 'aceptadas', ok.sum(), 'de', len(R))
    pts = np.stack([r['pts'] for r in A])  # runs x H x P
    q = lambda a, pc: np.percentile(a, pc, axis=0)
    # serie diaria (máx diario) por punto
    days = pd.date_range('2026-11-25', '2027-01-21')
    dmax = np.stack([pts[:, (H >= dd) & (H < dd + pd.Timedelta('1D')), :].max(1) for dd in days], 1)  # runs x days x P
    dmean = np.stack([pts[:, (H >= dd) & (H < dd + pd.Timedelta('1D')), :].mean(1) for dd in days], 1)
    res = dict(n=int(ok.sum()), days=[d.strftime('%Y-%m-%d') for d in days], pts=PTS,
               p50=np.round(q(dmean, 50), 3).tolist(), p10=np.round(q(dmean, 10), 3).tolist(), p90=np.round(q(dmean, 90), 3).tolist(),
               max50=np.round(q(dmax, 50), 3).tolist(),
               pr02=np.round((dmax > 0.2).mean(0), 3).tolist(), pr1=np.round((dmax > 1.0).mean(0), 3).tolist())
    # hourly median at points for forecast window + hindcast since 18-12
    hw = H >= pd.Timestamp('2026-12-18')
    res['hours'] = [h.strftime('%Y-%m-%d %H') for h in H[hw]]
    res['h50'] = np.round(q(pts[:, hw, :], 50), 3).T.tolist(); res['h10'] = np.round(q(pts[:, hw, :], 10), 3).T.tolist(); res['h90'] = np.round(q(pts[:, hw, :], 90), 3).T.tolist()
    # profiles
    pdays = sorted(A[0]['prof'].keys())
    res['prof_days'] = pdays; res['X'] = np.round(X, 2).tolist()
    res['prof50'] = [np.round(np.percentile([r['prof'][k] for r in A], 50, axis=0), 3).tolist() for k in pdays]
    res['prof90'] = [np.round(np.percentile([r['prof'][k] for r in A], 90, axis=0), 3).tolist() for k in pdays]
    res['prof10'] = [np.round(np.percentile([r['prof'][k] for r in A], 10, axis=0), 3).tolist() for k in pdays]
    # bed (t per km) at 23-12 and end
    res['bed23_50'] = np.round(np.percentile([r['bed_23'] for r in A], 50, axis=0) * 2, 3).tolist()  # celda 0,5 km -> t/km
    res['bed23_90'] = np.round(np.percentile([r['bed_23'] for r in A], 90, axis=0) * 2, 3).tolist()
    bud = pd.DataFrame([r['bud'] for r in A]); bud23 = pd.DataFrame([r['bud_23'] for r in A])
    res['bud'] = {k: [round(float(bud[k].quantile(x)), 1) for x in (.1, .5, .9)] for k in bud}
    res['bud23'] = {k: [round(float(bud23[k].quantile(x)), 1) for x in (.1, .5, .9)] for k in bud23}
    res['bed23_tot'] = [round(float(np.percentile([r['bed_23'].sum() for r in A], x)), 1) for x in (10, 50, 90)]
    tt = pd.DataFrame([r['tt'] for r in A]); res['tt'] = {k: [round(float(tt[k].quantile(x)), 1) for x in (.1, .5, .9)] for k in tt}
    par = pd.DataFrame([r['p'] for r in A]); parall = pd.DataFrame([r['p'] for r in R])
    res['par_acc'] = {k: [round(float(par[k].quantile(x)), 3) for x in (.1, .5, .9)] for k in par}
    res['lb4'] = [round(float(np.percentile([r['lb4'] for r in A], x)), 1) for x in (10, 50, 90)]
    res['qn4'] = [round(float(np.percentile([r['qn4'] for r in A], x)), 1) for x in (10, 50, 90)]
    # fecha en que la media diaria baja (y se mantiene) bajo 0,2 mg/L, por punto
    fin = []
    for j in range(len(PTS)):
        f = []
        for rr in range(dmean.shape[0]):
            above = np.where(dmean[rr, :, j] > 0.2)[0]
            f.append(above[-1] + 1 if len(above) else 0)
        f = np.array(f); fin.append([int(np.percentile(f, x)) for x in (10, 50, 90)] + [float((f >= len(days)).mean())])
    res['bajo02'] = [[days[min(i, len(days)-1)].strftime('%Y-%m-%d') if i < len(days) else '>2027-01-21' for i in v[:3]] + [round(v[3], 2)] for v in fin]
    out[scen] = res
json.dump(out, open(RES / 'modelo' / 'pronostico.json', 'w'))
c = out['cerradas']
print('LB4', c['lb4'], 'QN4', c['qn4']); print('bud total', c['bud']); print('bud al 23', c['bud23'], 'lecho23', c['bed23_tot'])
print('tt', {k: v[1] for k, v in c['tt'].items()})
print({k: v for k, v in c['par_acc'].items() if k in ('q_sc', 'ks', 'tau_r', 'fperm', 'kce', 'v1', 'v2')})
di = [c['days'].index(x) for x in ('2026-12-04', '2026-12-20', '2026-12-22', '2026-12-24', '2026-12-27', '2026-12-31', '2027-01-07')]
for j, k in enumerate(c['pts']):
    print(f"{k[:30]:30s}", ' '.join(f"{c['p50'][i][j]:6.2f}" for i in di), ' | P>0.2:', ' '.join(f"{c['pr02'][i][j]:.2f}" for i in di[3:]))
for k, v in zip(c['pts'], c['bajo02']): print(f"{k[:34]:34s} bajo 0,2: {v}")
