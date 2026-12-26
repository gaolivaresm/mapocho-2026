"""Resume work/mc.pkl en results/modelo/pronostico.json y results/modelo/contraste_*.csv.
Percentiles 10, 50 y 90 de todas las simulaciones (la versión 2 no filtra).
Uso: python scripts/analiza.py"""
import json, pickle
import numpy as np, pandas as pd
from rutas import DATA, RES, WORK

D = pickle.load(open(WORK / 'mc.pkl', 'rb')); R, H = D['R'], D['H']; PTS = D['PTS'][:20]
Q = (10, 50, 90)
pc = lambda a, n=1: [round(float(x), n) for x in np.percentile(np.asarray(a, float), Q)]
A = np.stack([r['op'] for r in R]); tot, bg, ex = A.sum(1), A[:, 0], A[:, 1]        # simulación x hora x punto
days = pd.date_range('2026-11-25', '2027-01-21'); dn = [d.strftime('%Y-%m-%d') for d in days]
daily = lambda a: np.stack([a[:, np.asarray((H >= d) & (H < d + pd.Timedelta('1D'))), :].mean(1) for d in days], 1)
dt, de, db = daily(tot), daily(ex), daily(bg)
out = dict(version='2.0.0', n=len(R), days=dn, pts=PTS, X=np.round(D['X'], 2).tolist())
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
json.dump(out, open(RES / 'modelo' / 'pronostico.json', 'w'), ensure_ascii=False)

# contraste con mediciones oficiales de Mn disuelto
C = [('Los Almendros (DGA)', '2026-12-04 12:58', 15.4, 'DGA 405/26', 'calibración'), ('Los Almendros (DGA)', '2026-12-10 11:35', 1.34, 'DGA 411-A/26', 'calibración'),
     ('Los Almendros (DGA)', '2026-12-17 11:05', .898, 'DGA 423/26', 'calibración')]
C += [('San Enrique (SMA 9-268)', t, v, 'SMA MP-016-2026', 'calibración') for t, v in (('2026-12-17 11:20', 1.06), ('2026-12-18 11:22', .894), ('2026-12-19 11:39', 48.24),
      ('2026-12-20 11:24', 17.45), ('2026-12-21 10:56', 2.94), ('2026-12-22 11:22', 1.85), ('2026-12-23 11:16', 1.15))]
C += [('DGA Hualtatas (05730060)', '2026-12-17 09:50', .675, 'DGA 424/26', 'independiente'), ('Rinconada / canal Las Mercedes', '2026-12-07 11:54', 5.74, 'DGA 407/26', 'independiente')]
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
