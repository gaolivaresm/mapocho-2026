"""Resume work/mc.pkl en results/modelo/pronostico.json y results/modelo/contraste_*.csv.
Versión 2.1: cada simulación recibe un peso por su ajuste a las 10 muestras DGA de Mn disuelto bajo Santiago
(Mapocho 18 y 21-12, Maipo 20 y 22-12; informes 428, 430, 431 y 433/26). Los percentiles se calculan sobre un
remuestreo sistemático según esos pesos. Con 6 muestras del Mapocho solas, la pérdida calibrada dejaba el Maipo
del 22-12 tres veces bajo lo medido (ver docs/metodo.md), por eso entran todas.
Uso: python scripts/analiza.py"""
import json, pickle
import numpy as np, pandas as pd
from rutas import DATA, RES, WORK

D = pickle.load(open(WORK / 'mc.pkl', 'rb')); R, H = D['R'], D['H']; PTS = D['PTS'][:20]; NPRE = len(R)
SIG = 0.6   # error en log natural: muestras puntuales bajo confluencias, hora y laboratorio (factor ~1,8)
DGA = pd.read_csv(DATA / 'muestras' / 'mn_dga_aguas_abajo.csv'); CAL = DGA[DGA.uso == 'calibración']
def simulado(r, p, t):
    return float(r['op'][:, H.get_loc(pd.Timestamp(t).floor('h')), D['PTS'].index(p)].sum())
ll = np.array([sum(-0.5 * (np.log((simulado(r, c.punto, c.fecha_hora) + .02) / (c.mn_disuelto_mg_L + .02)) / SIG) ** 2 for c in CAL.itertuples()) for r in R])
w = np.exp(ll - ll.max()); w /= w.sum(); ESS = float(1 / (w ** 2).sum())
u = (np.arange(NPRE) + .5) / NPRE; idx = np.minimum(np.searchsorted(np.cumsum(w), u), NPRE - 1)   # remuestreo sistemático
PRIOR = [r['p'] for r in R]; R = [R[i] for i in idx]
print(f'peso: ESS {ESS:.0f} de {NPRE}; {len(set(idx))} simulaciones distintas')
Q = (10, 50, 90)
pc = lambda a, n=1: [round(float(x), n) for x in np.percentile(np.asarray(a, float), Q)]
A = np.stack([r['op'] for r in R]); tot, bg, ex = A.sum(1), A[:, 0], A[:, 1]        # simulación x hora x punto
days = pd.date_range('2026-11-25', '2027-01-21'); dn = [d.strftime('%Y-%m-%d') for d in days]
daily = lambda a: np.stack([a[:, np.asarray((H >= d) & (H < d + pd.Timedelta('1D'))), :].mean(1) for d in days], 1)
dt, de, db = daily(tot), daily(ex), daily(bg)
out = dict(version='2.1.0', n=len(R), n_previo=NPRE, ess=round(ESS), sigma_log=SIG, days=dn, pts=PTS, X=np.round(D['X'], 2).tolist())
for q in Q: out[f'p{q}'] = np.round(np.percentile(dt[:, :, :20], q, axis=0).astype(float), 3).tolist()
hw = np.asarray(H >= pd.Timestamp('2026-12-18')); out['hours'] = [h.strftime('%Y-%m-%d %H') for h in H[hw]]
for q in Q: out[f'h{q}'] = np.round(np.percentile(tot[:, hw, :20], q, axis=0).astype(float), 3).T.tolist()
out['prof_days'] = [h.strftime('%Y-%m-%d') for h in H if h.hour == 12 and h >= pd.Timestamp('2026-12-19')]
P = np.stack([r['prof'] for r in R])
for q in Q: out[f'prof{q}'] = np.round(np.percentile(P, q, axis=0).astype(float), 3).tolist()


def desde(a, umbral):
    """Primer día desde el cual la media diaria queda bajo el umbral hasta el fin de la simulación."""
    f = np.array([(np.where(r > umbral)[0][-1] + 1 if (r > umbral).any() else 0) for r in a])
    d = lambda i: dn[int(i)] if i < len(dn) else '>2027-01-21'
    return [d(int(np.percentile(f, q))) for q in Q] + [round(float((f >= len(dn)).mean()), 2)]


out['bajo02'] = [desde(dt[:, :, j], .2) for j in range(20)]            # bajo 0,2 mg/L (NCh 1333)
out['retorno'] = [desde(de[:, :, j], .1) for j in range(20)]           # a menos de 0,1 mg/L sobre el nivel previo
out['fondo'] = [pc(db[:, dn.index('2026-12-31'), j], 3) for j in range(20)]
K = ('mar', 'canales', 'perm', 'entrada')
out['bud'] = {k: pc([r['bud'][i] for r in R]) for i, k in enumerate(K)}
out['bud23'] = {k: pc([r['b23'][i] for r in R]) for i, k in enumerate(K)}
out['bed23_tot'] = pc([r['bed'] for r in R])
out['parametros'] = {k: pc([r['p'][k] for r in R], 3) for k in R[0]['p']}
out['parametros_previos'] = {k: pc([p[k] for p in PRIOR], 3) for k in PRIOR[0]}
# escenarios de filtración desde los diques: recuperación según el caudal de filtración muestreado
qf = np.array([r['p']['q_fil'] * r['p']['c_fil'] / 1000 for r in R])   # g/s de Mn
grp = {'sin_o_baja (<0,15 g/s)': qf < .15, 'media (0,15-0,6 g/s)': (qf >= .15) & (qf < .6), 'alta (>=0,6 g/s)': qf >= .6}
out['filtracion'] = {k: dict(n=int(m.sum()), retorno={PTS[j]: desde(de[m][:, :, j], .1) for j in (2, 6, 14)}) for k, m in grp.items()}
json.dump(out, open(RES / 'modelo' / 'pronostico.json', 'w'), ensure_ascii=False)

# contraste con mediciones oficiales de Mn disuelto
C = [('Los Almendros (DGA)', '2026-12-04 12:58', 15.4, 'DGA 405/26', 'calibración'), ('Los Almendros (DGA)', '2026-12-10 11:35', 1.34, 'DGA 411-A/26', 'calibración'),
     ('Los Almendros (DGA)', '2026-12-17 11:05', .898, 'DGA 423/26', 'calibración')]
C += [('San Enrique (SMA 9-268)', t, v, 'SMA MP-016-2026', 'calibración') for t, v in (('2026-12-17 11:20', 1.06), ('2026-12-18 11:22', .894), ('2026-12-19 11:39', 48.24),
      ('2026-12-20 11:24', 17.45), ('2026-12-21 10:56', 2.94), ('2026-12-22 11:22', 1.85), ('2026-12-23 11:16', 1.15))]
C += [('DGA Hualtatas (05730060)', '2026-12-17 09:50', .675, 'DGA 424/26', 'independiente'), ('Rinconada / canal Las Mercedes', '2026-12-07 11:54', 5.74, 'DGA 407/26', 'independiente')]
C += [('Los Almendros (DGA)', '2026-12-19 14:50', 32.4, 'DGA 429/26', 'independiente')]
C += [(c.punto, c.fecha_hora, c.mn_disuelto_mg_L, 'DGA ' + c.informe_dga, c.uso) for c in DGA.itertuples()]
SE = pd.read_csv(DATA / 'aguasandinas' / 'san_enrique_reporte_mapocho.csv').dropna(subset=['mn_mg_L'])
C += [('San Enrique (SMA 9-268)', f + (' 07:00' if '07:00' in str(n) else ' 09:00'), v, 'Aguas Andinas (Mn total), Reporte Mapocho', 'entrada')
      for f, v, n in zip(SE.fecha, SE.mn_mg_L, SE.nota) if f >= '2026-12-24']
rows = []
for p, t, v, f, u in C:
    m = pc(tot[:, H.get_loc(pd.Timestamp(t).floor('h')), D['PTS'].index(p)], 2)
    rows.append(dict(punto=p, fecha_hora=t, medido_mg_L=v, modelo_p10=m[0], modelo_p50=m[1], modelo_p90=m[2], fuente=f, uso=u))
T = pd.DataFrame(rows); T.to_csv(RES / 'modelo' / 'contraste_mediciones.csv', index=False); print(T.to_string(index=False))
# contraste con el Maipo el 20-12 (CAC-PUCV): Mn total medido, sin hora, frente a Mn disuelto del modelo a las 12:00
M = pd.read_csv(DATA / 'muestras' / 'maipo_cac_2026-12-20.csv').dropna(subset=['km_modelo_aprox']).sort_values('km_modelo_aprox')
i12 = out['prof_days'].index('2026-12-20'); rows = []
for _, r in M.iterrows():
    m = pc(P[:, i12, np.abs(D['X'] - r.km_modelo_aprox).argmin()], 2)
    rows.append(dict(punto=r.punto, km=r.km_modelo_aprox, total_pucv=r.mn_total_pucv_mg_L, total_upla=r.mn_total_upla_mg_L, modelo_disuelto_p10=m[0], modelo_disuelto_p50=m[1], modelo_disuelto_p90=m[2]))
T = pd.DataFrame(rows); T.to_csv(RES / 'modelo' / 'contraste_maipo_2026-12-20.csv', index=False); print(T.to_string(index=False))
print('destino al 21-01 (t):', out['bud'], 'lecho al 23-12:', out['bed23_tot'])
for p, f, r in zip(PTS, out['fondo'], out['retorno']): print(f'{p[:38]:38s} nivel previo {f[1]:.2f}  vuelve {r}')
# caudal futuro en Los Almendros (curvas del deshielo usadas por el modelo)
from modelo import setup
g = setup(); qf = g['QFC']; Hh = g['HOURS']; m = np.asarray(Hh.hour == 12); fut = Hh[m] > g['Q'].dropna().index.max()
for k in ('derretimiento_p25_mm_dia', 'derretimiento_mm_dia', 'derretimiento_p75_mm_dia'): qf[k] = np.where(np.asarray(Hh > g['Q'].dropna().index.max()), qf[k], np.nan)
pd.DataFrame({'fecha': Hh[m].strftime('%Y-%m-%d'), 'q_medido': g['Q'].values[m].round(2), 'q_p25': qf['derretimiento_p25_mm_dia'][m].round(2),
              'q_p50': qf['derretimiento_mm_dia'][m].round(2), 'q_p75': qf['derretimiento_p75_mm_dia'][m].round(2)}).to_csv(RES / 'modelo' / 'caudal_pronostico.csv', index=False)
print('ajuste Q = a + b*media7(derretimiento), residuo inicial:', {k: v for k, v in qf.items() if k.startswith('fit_')})
for k, v in out['filtracion'].items(): print('filtración', k, v)
