"""Actualiza report/pron.json desde results/modelo/pronostico.json.
Conserva la geometría de pron.json (imagen base, línea del cauce, coordenadas de los puntos).
Llegada, pico y paso del pulso del 19-12: cruce del 50 % entre el nivel del 19-12 06:00 y el pico, sobre la mediana horaria.
Uso: python scripts/build_pron.py"""
import json
from rutas import RES, REPORT
o = json.load(open(RES / 'modelo' / 'pronostico.json')); new = json.load(open(REPORT / 'pron.json'))
i0 = o['days'].index(new['days'][0]); nd = len(new['days']); H = o['hours']
w = [i for i, h in enumerate(H) if '2026-12-19 06' <= h <= '2026-12-23 23']
fmt = lambda h: h[8:10] + '-' + h[5:7] + ' ' + h[11:13] + ':00'
pts = []; arr = {}
for j, p in enumerate(new['pts']):
    assert p['n'] == o['pts'][j], (p['n'], o['pts'][j])
    q = {k: p[k] for k in ('n', 'km', 'lon', 'lat') if k in p}
    for k in ('p10', 'p50', 'p90'): q[k] = [o[k][i0 + d][j] for d in range(nd)]
    q.update(fondo=o['fondo'][j], bajo=o['bajo02'][j], rec=o['retorno'][j])
    s = o['h50'][j]; ip = max(w, key=lambda i: s[i]); thr = s[w[0]] + .5 * (s[ip] - s[w[0]]); a = [i for i in w if s[i] >= thr]
    q['arr'] = arr[p['n']] = dict(llega=fmt(H[a[0]]), pico=fmt(H[ip]), cpico=round(s[ip], 2), pasa=fmt(H[a[-1]])); pts.append(q)
new.update(pts=pts, prof=[[round(x, 2) for x in r] for r in o['prof50']], bud=o['bud'], bud23=o['bud23'], bed23=o['bed23_tot'], n=o['n'], par=o['parametros'], v=o['version'])
for k in ('lb4', 'qn4'): new.pop(k, None)
json.dump(new, open(REPORT / 'pron.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(arr, open(RES / 'modelo' / 'arribo_1912.json', 'w'), ensure_ascii=False, indent=1); print('ok', o['n'], 'simulaciones')
