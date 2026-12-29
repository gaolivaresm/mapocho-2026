"""Sensibilidad: correlación de rango de Spearman entre cada parámetro y la fecha en que Santiago centro (Estación Mapocho)
vuelve a menos de 0,1 mg/L sobre su nivel previo.  Uso: python scripts/sens.py -> results/modelo/sensibilidad.csv"""
import pickle
import numpy as np, pandas as pd
from rutas import RES, WORK
D = pickle.load(open(WORK / 'mc.pkl', 'rb')); j = D['PTS'].index('Estación Mapocho (Santiago)')
f = [np.where(r['op'][1][:, j].reshape(-1, 24).mean(1) > .1)[0][-1] for r in D['R']]
par = pd.DataFrame([r['p'] for r in D['R']]); s = par.apply(lambda c: c.rank().corr(pd.Series(f).rank())).sort_values(key=abs, ascending=False).round(2)
s.rename('spearman').rename_axis('parametro').to_csv(RES / 'modelo' / 'sensibilidad.csv'); print(s.head(8))
