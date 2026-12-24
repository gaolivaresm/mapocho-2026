"""Modelo 1D de transporte de Mn disuelto: Mapocho (Los Almendros) -> Maipo -> mar.
Volumen finito, advección upwind + dispersión + intercambio con el lecho (depósito / removilización).
Monte Carlo con filtro de plausibilidad (GLUE) contra las muestras del 4-12 (Lo Barnechea 18,8; Quinta Normal 14,4 mg/L)."""
import json, sys, numpy as np, pandas as pd
from multiprocessing import Pool
from rutas import DATA, RES, WORK

CAD = json.load(open(RES / 'modelo' / 'cadena.json'))
P = {p['nombre']: p['km'] for p in CAD['puntos']}
L = CAD['Ltot_km'] * 1000; KM_CONF = P['Confluencia Maipo']
DX = 500.0; N = int(np.ceil(L / DX)); X = (np.arange(N) + 0.5) * DX / 1000  # km centro de celda
DT = 120.0
T0 = pd.Timestamp('2026-11-25 00:00'); T_OBS_END = pd.Timestamp('2026-12-23 21:00')
T_FC0 = pd.Timestamp('2026-12-24 00:00'); T1 = pd.Timestamp('2027-01-22 00:00')
HOURS = pd.date_range(T0, T1, freq='h', inclusive='left'); NH = len(HOURS)
CLOSE = pd.Timestamp('2026-12-19 12:00')  # cierre de las 19 bocatomas (gobierno, tras la descarga del 19-12)
BG = 0.05  # Mn de fondo (mg/L)

d = pd.read_csv(DATA / 'dga' / 'dga_horario_2026.csv', parse_dates=['t']).set_index('t')
d = d.reindex(HOURS)
QLA_obs = d['Q'].interpolate(limit_area='inside')
QAR_obs = d['Q_AR'].interpolate(limit_area='inside')
CE = d['CE_max'].interpolate(limit=3, limit_area='inside')
cell = lambda km: min(N - 1, int(km * 1000 // DX))
PTS = list(P.keys()); PCELL = np.array([cell(P[k]) for k in PTS])

def sample(rng):
    lu = lambda a, b: float(np.exp(rng.uniform(np.log(a), np.log(b))))
    return dict(
        kce=rng.uniform(0.022, 0.042), ce_base=rng.uniform(235, 265),
        vol_reb=rng.uniform(6500, 8500), c_pls=rng.uniform(500, 1500),
        qeff_pre=rng.uniform(0.10, 0.20), c_eff=rng.uniform(995, 1371),
        r_la=rng.uniform(1.5, 3.5), r0_fc=rng.uniform(1.0, 3.0), tau_fc=lu(4, 20),
        q_sc=rng.uniform(0, 4), q_zan=rng.uniform(1, 4), q_far=rng.uniform(5.5, 8.8), q_tre=rng.uniform(3, 6.6),
        q_canal=rng.uniform(3, 10), q_maipo=rng.uniform(140, 190),
        v1=rng.uniform(1.3, 2.0), v2=rng.uniform(0.7, 1.3), v3=rng.uniform(0.6, 1.2), Dd=lu(10, 80),
        ks=lu(0.05, 0.6), tau_r=lu(5, 40), fperm=rng.uniform(0.2, 0.7),
        q_fc=rng.uniform(7.4, 9.0), q_trend=rng.uniform(-0.15, 0.0))

def boundary(p, reabre):
    """Series horarias: Q_LA, Q_AR, C_LA (mg/L), y caudal de canales activos."""
    Q = QLA_obs.copy(); Q[Q.index < pd.Timestamp('2026-12-03')] = Q[Q.index < pd.Timestamp('2026-12-03')].fillna(21.4)
    fc = Q.index >= T_FC0; days = (Q.index - T_FC0) / pd.Timedelta('1D')
    Q[fc] = np.maximum(5.0, p['q_fc'] + p['q_trend'] * days[fc]); Q = Q.ffill().bfill()
    QA = QAR_obs.copy(); QA[QA.index < pd.Timestamp('2026-12-02')] = QA[QA.index < pd.Timestamp('2026-12-02')].fillna(6.0)
    QA[fc] = 3.4; QA = QA.ffill().bfill()
    C = pd.Series(BG, index=HOURS)
    # 25-11: rebalse de PLS, llega a Los Almendros ~18:00-24:00
    reb = (HOURS >= pd.Timestamp('2026-11-25 18:00')) & (HOURS < pd.Timestamp('2026-11-26 00:00'))
    C[reb] += p['vol_reb'] * p['c_pls'] / (6 * 3600) / Q[reb]
    # 27-11 a 02-12 14:00: descarga "neutralizada" declarada (~150 L/s)
    pre = (HOURS >= pd.Timestamp('2026-11-27')) & (HOURS < pd.Timestamp('2026-12-02 14:00'))
    C[pre] += p['qeff_pre'] * p['c_eff'] / Q[pre]
    # 02-12 14:00 a 23-12 21:00: conductividad DGA
    obs = (HOURS >= pd.Timestamp('2026-12-02 14:00')) & (HOURS <= T_OBS_END)
    dce = (CE[obs] - p['ce_base']).clip(lower=0).fillna(0)
    C[obs] += p['kce'] * dce
    # Mn removilizado del lecho aguas arriba (muestras del 10 y 13-12: 3-4 mg/L con CE de base)
    rem = (HOURS >= pd.Timestamp('2026-12-08')) & (HOURS <= T_OBS_END)
    C[rem] += p['r_la']
    # pronóstico: lo que hay hoy decae exponencialmente (sin nuevas descargas)
    last = float(p['kce'] * max(0.0, CE[(HOURS > T_OBS_END - pd.Timedelta('12h')) & (HOURS <= T_OBS_END)].mean() - p['ce_base']))
    tt = ((HOURS - T_FC0) / pd.Timedelta('1D'))[HOURS > T_OBS_END].values
    C[HOURS > T_OBS_END] = BG + (last + p['r0_fc']) * np.exp(-np.clip(tt, 0, None) / p['tau_fc'])
    canal = np.where(HOURS < CLOSE, p['q_canal'], 0.0)
    if reabre is not None: canal = np.where(HOURS >= reabre, p['q_canal'], canal)
    return Q.values, QA.values, C.values, canal

def run(args):
    seed, reabre = args
    rng = np.random.default_rng(seed); p = sample(rng)
    QLA, QAR, CLA, CAN = boundary(p, reabre)
    # tramos de velocidad
    vref = np.where(X < 30, p['v1'], np.where(X < KM_CONF, p['v2'], p['v3']))
    qref = np.where(X < 30, 12.0, np.where(X < KM_CONF, 25.0, 60.0))
    lat = [(P['Confluencia El Arrayán'], None, BG), (18.0, p['q_sc'], BG), (P['Zanjón de la Aguada'], p['q_zan'], 0.08),
           (P['PTAS La Farfana'], p['q_far'], 0.03), (P['PTAS Mapocho-Trebal'], p['q_tre'], 0.03), (KM_CONF, p['q_maipo'], BG)]
    canal_km = [60.0, 70.0, P['Peñaflor (canal Tronco)'], 78.0, 85.0]
    ks = p['ks'] / 86400; rr = 1 / (p['tau_r'] * 86400); fexch = 1 - p['fperm']
    m = np.zeros(N); M = np.zeros(N)  # masa en agua y lecho intercambiable (g por celda)
    out_pts = np.zeros((NH, len(PTS)), np.float32)
    prof = {}; bud = dict(mar=0.0, canales=0.0, perm=0.0, entrada=0.0)
    steps = int(3600 / DT)
    for h in range(NH):
        qin = np.zeros(N); cin = np.zeros(N); qout = np.zeros(N)
        qin[cell(P['Confluencia El Arrayán'])] += QAR[h]
        for km, q, c in lat[1:]:
            qin[cell(km)] += q; cin[cell(km)] += q * c
        cin[cell(P['Confluencia El Arrayán'])] += QAR[h] * BG
        for km in canal_km: qout[cell(km)] += CAN[h] / len(canal_km)
        Q = np.maximum(0.5, QLA[h] + np.cumsum(qin - qout))  # caudal a la salida de cada celda
        v = vref * (Q / qref) ** 0.4; A = Q / v
        Dfac = p['Dd'] * 0.5 * (A[:-1] + A[1:]) / DX
        for _ in range(steps):
            C = m / (A * DX)
            F = Q * C                                   # flujo advectivo saliendo de cada celda (upwind)
            dm = -F; dm[1:] += F[:-1]; dm[0] += QLA[h] * CLA[h]
            dm += cin; dm -= qout * C
            Fd = Dfac * (C[:-1] - C[1:]); dm[:-1] -= Fd; dm[1:] += Fd
            dep = ks * m; rel = rr * M
            dm += rel - dep
            m = np.maximum(0, m + dm * DT); M = M + (fexch * dep - rel) * DT
            bud['mar'] += F[-1] * DT; bud['canales'] += float((qout * C).sum()) * DT
            bud['perm'] += float(((1 - fexch) * dep).sum()) * DT; bud['entrada'] += QLA[h] * CLA[h] * DT
        C = m / (A * DX)
        out_pts[h] = C[PCELL]
        t = HOURS[h]
        if t.hour == 12 and t >= pd.Timestamp('2026-12-19'):
            prof[t.strftime('%Y-%m-%d')] = C.astype(np.float32)
        if t == pd.Timestamp('2026-12-23 23:00'): bud_23 = {k: v / 1e6 for k, v in bud.items()}; bed_23 = M.copy()
    bud = {k: v / 1e6 for k, v in bud.items()}
    tt_hours = {}  # tiempo de viaje advectivo desde Los Almendros con caudales de hoy
    tt = np.cumsum(DX / v) / 3600
    for k in PTS: tt_hours[k] = float(tt[cell(P[k])])
    return dict(seed=seed, p=p, pts=out_pts, prof=prof, bud=bud, bud_23=bud_23, bed_23=(bed_23 / 1e6).astype(np.float32),
                bed_end=(M / 1e6).astype(np.float32), water_end=(m / 1e6).astype(np.float32), tt=tt_hours)

if __name__ == '__main__':
    n = int(sys.argv[1]); scen = sys.argv[2]
    reabre = None if scen == 'cerradas' else pd.Timestamp('2026-12-26 08:00')
    with Pool(12) as pool:
        res = pool.map(run, [(s, reabre) for s in range(n)], chunksize=1)
    import pickle; pickle.dump(dict(res=res, X=X, PTS=PTS, HOURS=HOURS), open(WORK / f'mc_{scen}.pkl', 'wb'))
    print('ok', len(res))
