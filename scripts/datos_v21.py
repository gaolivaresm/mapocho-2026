"""Datos nuevos de la versión 2.1 (corte: 29-12-2026).
1. Extiende data/dga/dga_los_almendros_horario.csv desde el 23-12 21:00 hasta el 28-12 con la serie DGA
   de 30 minutos (red en tiempo real, provisional) en la copia publicada por Snowdata.
   La conductividad coincide exactamente con la serie anterior en las horas comunes; el caudal no
   (ver docs/metodo.md, sección de datos 2.1), por eso solo se agregan horas nuevas.
2. Extrae el Mn de los informes del Laboratorio Ambiental DGA (informes_2026-12-28.json) a
   data/dga/laboratorio_mn_2026.csv, sin modificar valores.
Uso: python scripts/datos_v21.py"""
import json
import pandas as pd
from rutas import DATA

f = DATA / 'dga' / 'dga_los_almendros_horario.csv'
o = pd.read_csv(f, parse_dates=['t']).set_index('t')
s = pd.read_csv(DATA / 'snowdata' / 'calidad_agua_mapocho_almendros.csv', comment='#', parse_dates=['fecha_hora']).set_index('fecha_hora')
h = pd.DataFrame({'Q': s.caudal_m3s.resample('h').mean(), 'CE_media': s.conductividad_uS_cm_25C.resample('h').mean(),
                  'CE_max': s.conductividad_uS_cm_25C.resample('h').max(), 'pH_min': s.ph.resample('h').min()})
h = h[(h.index > o.index.max()) & (h.index < '2026-12-29')].dropna(how='all').round(3)
pd.concat([o, h]).rename_axis('t').to_csv(f)
print('Los Almendros: +', len(h), 'horas hasta', h.index.max())

J = json.load(open(DATA / 'dga' / 'laboratorio' / 'informes_2026-12-28.json'))
num = lambda v: v.strip().replace(',', '.') if isinstance(v, str) else v
rows = []
for inf in J['informes']:
    mn = [p for p in inf['parametros'] if 'mangan' in p['nombre'].lower()]
    ce = next((p for p in inf['parametros'] if p['clave'] == 'conductividad'), None)
    if not mn:
        continue
    for e in inf['estaciones']:
        r = dict(informe=inf['numero'], emision=inf['fechaEmision'], estacion=e['nombre'], codigo=e.get('codigo', ''),
                 fecha_hora=pd.to_datetime(e.get('fecha', '') + ' ' + e.get('hora', ''), dayfirst=True, errors='coerce'))
        for p in mn:
            r['mn_disuelto_mg_L' if 'disuel' in (p['grupo'] + p['nombre']).lower() else 'mn_total_mg_L'] = num(p['valores'][e['n'] - 1]) if e['n'] <= len(p['valores']) else ''
        r['ce_uS_cm'] = num(ce['valores'][e['n'] - 1]) if ce and e['n'] <= len(ce['valores']) else ''
        rows.append(r)
T = pd.DataFrame(rows)
T = T[(T.fecha_hora >= '2026-11-01') & ((T.mn_total_mg_L.fillna('') != '') | (T.mn_disuelto_mg_L.fillna('') != ''))].sort_values('fecha_hora')
T.to_csv(DATA / 'dga' / 'laboratorio_mn_2026.csv', index=False)
print('Laboratorio DGA:', len(T), 'muestras con Mn,', T.informe.nunique(), 'informes, hasta', T.fecha_hora.max())
