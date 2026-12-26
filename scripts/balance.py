"""Balance de Mn disuelto en Los Almendros: masa por periodo y comparación con la descarga declarada.
Usa work/mc.pkl (entrada del modelo) y data/sma/descargas_declaradas.csv.
Uso: python scripts/balance.py -> results/balance/"""
import pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from rutas import DATA, RES, WORK

OUT = RES / 'balance'; D = pickle.load(open(WORK / 'mc.pkl', 'rb')); H = D['H']
L = np.array([r['load'] for r in D['R']])                      # t por hora, exceso sobre el nivel previo
pc = lambda a: np.percentile(a, [10, 50, 90])
PER = [('Rebalse del 25-11', '2026-11-25 00:00', '2026-11-26 12:00', 1.20), ('26 al 27-11, sin registro en los balances', '2026-11-26 12:00', '2026-11-27 22:00', 1.20),
       ('27-11 al 02-12', '2026-11-27 22:00', '2026-12-02 14:00', 1.20), ('02-12 al 07-12', '2026-12-02 14:00', '2026-12-08 00:00', 1.15),
       ('08-12 al 18-12', '2026-12-08 00:00', '2026-12-19 00:00', 1.10), ('19-12', '2026-12-19 00:00', '2026-12-20 00:00', 1.03),
       ('20-12', '2026-12-20 00:00', '2026-12-21 00:00', 2.55), ('21-12', '2026-12-21 00:00', '2026-12-22 00:00', 1.12)]
rows = []; tot = 0.0
for n, a, b, f in PER:                                         # f: razón Mn total / disuelto en las muestras del periodo
    m = L[:, np.asarray((H >= a) & (H < b))].sum(1); q = pc(m); rows.append((n, a, b, *q.round(1), f, round(q[1] * f, 1)))
q = pc(L[:, np.asarray(H < '2026-12-22')].sum(1)); rows.append(('Total 25-11 al 21-12', '2026-11-25 00:00', '2026-12-22 00:00', *q.round(1), None, round(sum(r[-1] for r in rows), 0)))
T = pd.DataFrame(rows, columns=['periodo', 'inicio', 'fin', 'Mn_dis_t_p10', 'Mn_dis_t_p50', 'Mn_dis_t_p90', 'razon_total_disuelto', 'Mn_total_t_aprox'])
T.to_csv(OUT / 'masa_mn_periodos.csv', index=False)

d = pd.read_csv(DATA / 'sma' / 'descargas_declaradas.csv', parse_dates=['inicio', 'fin'])
s = d[d.caudal_L_s.notna()].copy(); s['V'] = s.caudal_L_s * (s.fin - s.inicio).dt.total_seconds() / 1000
g = pd.date_range('2026-11-25', '2026-12-22', freq='15min', inclusive='left'); dq = pd.Series(0.0, index=g)
for _, r in s.iterrows(): dq[(g >= r.inicio) & (g < r.fin)] = r.caudal_L_s
CE = (822., 1000., 1371.)                                      # Mn disuelto del efluente, mg/L (SMA, 3 al 6-12)
rows = []
for x in ('2026-11-27', '2026-12-01', '2026-12-03', '2026-12-04', '2026-12-05', '2026-12-06', '2026-12-19', '2026-12-20'):
    t = pd.Timestamp(x); q = pc(L[:, np.asarray((H >= t) & (H < t + pd.Timedelta('1D')))].sum(1)); k = 1e6 / 86400 * 1000
    rows.append((x, round(dq[x].mean()), round(q[1] / CE[1] * k), round(q[0] / CE[2] * k), round(q[2] / CE[0] * k), *q.round(1)))
B = pd.DataFrame(rows, columns=['fecha', 'declarado_L_s', 'deducido_L_s', 'deducido_min', 'deducido_max', 'Mn_t_p10', 'Mn_t_p50', 'Mn_t_p90'])
B.to_csv(OUT / 'balance_mn.csv', index=False)
# pulsos de conductividad: masa = suma de Q·k·(CE media - CE base), con los k y CE base de cada simulación
P = pd.read_csv(DATA / 'dga' / 'dga_pulsos_horarios.csv'); h = pd.read_csv(DATA / 'dga' / 'dga_los_almendros_horario.csv', parse_dates=['t']).set_index('t'); h['Q'] = h.Q.interpolate()
rows = []
for _, r in P.iterrows():
    a, b = (pd.to_datetime('2026-' + x[3:5] + '-' + x[:2] + x[5:]) for x in (r.inicio, r.fin)); w = h[a:b]; k = 'k2' if a >= pd.Timestamp('2026-12-19') else 'k1'
    q = pc([(w.Q * z['p'][k] * (w.CE_media - z['p']['ce_base']).clip(lower=0)).sum() * .0036 for z in D['R']])
    rows.append((r.inicio, r.fin, r.horas, r.CE_pico, r.hora_pico, r.pH_min, *q.round(1), 'no' if r.inicio == '11-12 01:00' else 'sí'))
P = pd.DataFrame(rows, columns=['inicio', 'fin', 'horas', 'CE_pico', 'hora_pico', 'pH_min', 'Mn_dis_t_p10', 'Mn_dis_t_p50', 'Mn_dis_t_p90', 'descarga_en_balances'])
P.to_csv(OUT / 'pulsos.csv', index=False); print(P.to_string(index=False))
c = s[(s.inicio >= '2026-11-27 14:00') & (s.fin <= '2026-12-07 14:00')].V.sum(); m = pc(L[:, np.asarray((H >= '2026-11-27 21:00') & (H < '2026-12-08'))].sum(1))
txt = (T.to_string(index=False) + '\n\n' + B.to_string(index=False) + f'\n\nVolumen declarado 27-11 al 20-12: {s.V.sum():,.0f} m3\n'
       f'Del 27-11 al 07-12: {c:,.0f} m3 -> {c*CE[0]/1e6:.0f}-{c*CE[2]/1e6:.0f} t de Mn disuelto; por el rio pasaron {m[1]:.0f} t ({m[0]:.0f}-{m[2]:.0f})\n')
open(OUT / 'balance_resumen.txt', 'w').write(txt); print(txt)
fig, ax = plt.subplots(figsize=(10, 4.2)); ax.step(dq.index, dq.values, where='post', color='#222', lw=1.4, label='Declarada (balances del titular ante la SMA)')
x = pd.to_datetime(B.fecha) + pd.Timedelta('12h')
ax.errorbar(x, B.deducido_L_s, yerr=[B.deducido_L_s - B.deducido_min, B.deducido_max - B.deducido_L_s], fmt='o', color='#b3261e', capsize=3, label='Deducida del Mn que pasó por Los Almendros')
ax.set_ylabel('L/s'); ax.set_ylim(0, 800); ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%m')); ax.spines[['top', 'right']].set_visible(False)
ax.set_title('Descarga al estero San Francisco (barras: efluente de 822 a 1.371 mg/L y percentiles 10–90)', fontsize=10, loc='left')
ax.legend(fontsize=8, frameon=False, loc='upper center', ncol=2); fig.tight_layout(); fig.savefig(OUT / 'balance_descarga.png', dpi=150)
