"""Actualiza report/pron.json (datos del mapa y la tabla de pronóstico del informe) desde results/modelo/pronostico.json.
Conserva la geometría ya calculada en pron.json (bbox, imagen base, línea del cauce, coordenadas de los puntos)
y reemplaza percentiles, probabilidades, fechas bajo 0,2 mg/L, tiempos de viaje, perfiles y balance de masa.
Llegada / pico / paso del pulso del 19-12: cruce del 50 % entre el nivel del 19-12 06:00 y el pico, sobre la mediana horaria.
Uso: python scripts/build_pron.py"""
import json
from rutas import RES, REPORT
o = json.load(open(RES / 'modelo' / 'pronostico.json'))['cerradas']
new = json.load(open(REPORT / 'pron.json'))
r3 = lambda v: round(float(v), 3)
i0 = o['days'].index(new['days'][0]); nd = len(new['days'])
P, H = o['pts'], o['hours']
w = [i for i, h in enumerate(H) if '2026-12-19 06' <= h <= '2026-12-23 23']
fmt = lambda h: h[8:10] + '-' + h[5:7] + ' ' + h[11:13] + ':00'
for j, pt in enumerate(new['pts']):
    assert pt['n'] == P[j], (pt['n'], P[j])
    for k in ('p10', 'p50', 'p90', 'pr02'):
        pt[k] = [r3(o[k][i0 + d][j]) for d in range(nd)]
    pt['bajo'] = o['bajo02'][j]; pt['tt'] = o['tt'][P[j]]
    s = o['h50'][j]; base = s[w[0]]; ip = max(w, key=lambda i: s[i]); pk = s[ip]; thr = base + 0.5 * (pk - base)
    l = next(i for i in w if s[i] >= thr); p = max(i for i in w if s[i] >= thr)
    pt['arr'] = dict(llega=fmt(H[l]), pico=fmt(H[ip]), cpico=round(pk, 2), pasa=fmt(H[p]))
new['prof'] = [[round(x, 2) for x in pr] for pr in o['prof50']]
new.update(bud=o['bud'], bud23=o['bud23'], bed23=o['bed23_tot'], n=o['n'], par=o['par_acc'], lb4=o['lb4'], qn4=o['qn4'])
json.dump(new, open(REPORT / 'pron.json', 'w'), separators=(',', ':'))
print('ok', new['n'], 'simulaciones aceptadas')
