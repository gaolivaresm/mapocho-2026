"""Modelo 1D de transporte de Mn disuelto: Mapocho (Los Almendros) -> Maipo -> mar. Versión 2.1.

Volúmenes finitos, advección upwind explícita, dispersión centrada e intercambio con el lecho.
La entrada en Los Almendros sale solo de mediciones oficiales (SMA, DGA y, desde el 24-12, Aguas Andinas
en San Enrique). Se siguen dos trazadores por separado: el Mn previo al derrame (fondo) y el exceso.
Cambios 2.1: pérdida de Mn disuelto de primer orden por tramo (oxidación y adsorción), caudal futuro
desde el derretimiento de nieve (Snowdata SWEET), filtración desde los diques como escenario incierto,
concentración de fondo del Maipo como parámetro.
Uso: python scripts/modelo.py [N=800] [núcleos=4]   -> work/mc.pkl"""
import json, pickle, sys, multiprocessing as mp
import numpy as np, pandas as pd, numba as nb
from rutas import DATA, RES, WORK
def setup():
    g={}
    g['CAD']=json.load(open(RES / 'modelo' / 'cadena.json')); P={p['nombre']:p['km'] for p in g['CAD']['puntos']}
    lin=np.array(g['CAD']['linea'])
    def km_de(lon,lat): return float(lin[np.argmin(((lin[:,0]-lon)*np.cos(np.radians(33.4)))**2+(lin[:,1]-lat)**2),2])
    P['DGA Hualtatas (05730060)']=km_de(-70.52083,-33.37111); P['Rinconada / canal Las Mercedes']=P['Rinconada de Maipú (DGA)']
    P['San Enrique (SMA 9-268)']=km_de(-70.4735,-33.36263)
    # muestras DGA aguas abajo (informes 428 a 433/26); el km de cada punto está en el CSV
    for _,r in pd.read_csv(DATA / 'muestras' / 'mn_dga_aguas_abajo.csv').drop_duplicates('punto').iterrows(): P[r.punto]=float(r.km_modelo)
    g['P']=P; g['L']=g['CAD']['Ltot_km']*1000
    H=pd.date_range('2026-11-25','2027-01-22',freq='h',inclusive='left'); g['HOURS']=H
    # el 2-12 la estación no transmitió caudal (queda vacío en el CSV) y se interpola
    d=pd.read_csv(DATA / 'dga' / 'dga_los_almendros_horario.csv',parse_dates=['t']).set_index('t').reindex(H)
    a=pd.read_csv(DATA / 'dga' / 'dga_horario_2026.csv',parse_dates=['t']).set_index('t').reindex(H)
    g['Q']=d.Q.where(d.Q>0).interpolate(limit_area='inside'); g['CE']=d.CE_media.interpolate(limit=30,limit_area='inside'); g['QA']=a['Q_AR'].interpolate(limit_area='inside')
    m=pd.read_csv(DATA / 'muestras' / 'mn_oficial.csv',parse_dates=['fecha_hora']); g['rm']=m[m.punto=='RM-LA'].set_index('fecha_hora').sort_index()
    # Mn en San Enrique después del 23-12 (Aguas Andinas, mediciones puntuales de Mn total; hora 09:00 supuesta salvo el 29-12, 07:00)
    se=pd.read_csv(DATA / 'aguasandinas' / 'san_enrique_reporte_mapocho.csv',parse_dates=['fecha']).dropna(subset=['mn_mg_L'])
    se=se[se.fecha>=pd.Timestamp('2026-12-24')]; t=se.fecha+pd.Timedelta('9h'); t[se.nota.fillna('').str.contains('07:00')]=se.fecha+pd.Timedelta('7h')
    g['SE']=pd.Series(se.mn_mg_L.values,index=t.values)
    g['QFC']=caudal_futuro(H,g['Q'])
    return g
def caudal_futuro(H,Qobs):
    """Caudal diario en Los Almendros desde el derretimiento medio de 7 días de la cuenca (Snowdata SWEET):
    Q = a + b * media7(derretimiento), ajustado con los días medidos del 24-11 al 28-12. El residuo del último
    día medido se disipa con 5 días de constante. Devuelve las curvas horarias para p25, p50 y p75 del ensamble."""
    n=pd.read_csv(DATA / 'snowdata' / 'nieve_swe_derretimiento.csv',comment='#',parse_dates=['fecha']).set_index('fecha')
    c='_mapocho_almendros'; qd=Qobs.resample('D').mean().dropna()
    out={}
    for k in ('derretimiento_p25_mm_dia','derretimiento_mm_dia','derretimiento_p75_mm_dia'):
        x=n[k+c].rolling(7).mean(); d=pd.concat([qd,x],axis=1,sort=True).dropna(); d=d[d.index>='2026-11-24']
        b,a=np.polyfit(d.iloc[:,1],d.iloc[:,0],1); res0=qd.iloc[-1]-(a+b*x.loc[qd.index[-1]])
        days=(x.index-qd.index[-1])/pd.Timedelta('1D'); q=a+b*x+res0*np.exp(-np.clip(days,0,None)/5.)
        out[k]=q.reindex(H.floor('D')).values; out['fit_'+k]=(round(a,3),round(b,3),round(float(res0),3))
    return out
DX=500.0; DT=120.0; T_OBS_END=pd.Timestamp('2026-12-23 20:00'); T_SE_END=pd.Timestamp('2026-12-29 07:00'); T_FC0=T_SE_END; CLOSE=pd.Timestamp('2026-12-19 12:00'); T_CE=pd.Timestamp('2026-12-02 14:00')
def sample(rng):
    lu=lambda a,b: float(np.exp(rng.uniform(np.log(a),np.log(b)))); u=rng.uniform
    return dict(k1=u(.015,.024),k2=u(.019,.032),ce_base=u(245,265),f=u(.50,.70),r_scale=u(.8,1.25),bg=u(.20,.35),tau_fc=lu(2.5,10),
        q_sc=u(0,4),q_zan=u(1,4),q_far=u(5.5,8.8),q_tre=u(3,6.6),q_canal=u(3,10),q_maipo=u(140,190),v1=u(1.3,2.0),v2=u(.7,1.8),v3=u(.6,1.2),Dd=lu(10,80),
        ks=lu(.05,.6),tau_r=lu(5,40),fperm=u(.2,.7),
        rd=u(.80,.95),kox1=lu(.05,10),kox2=lu(.01,2),c_mai=u(.01,.05),
        z_q=float(rng.normal()),q_err=u(.85,1.15),q_fil=u(0,1.5),c_fil=u(300,900),t_fil=u(0,24))
# Mn disuelto medido en agua mezclada sin pulso (DGA 10 y 17-12; SMA San Enrique 17, 18 y 23-12)
R_T=pd.to_datetime(['2026-12-08','2026-12-10 11:35','2026-12-17 11:10','2026-12-18 11:22','2026-12-20 12:00','2026-12-21 10:00','2026-12-23 11:16'],format='mixed'); R_V=np.array([1.45,1.34,0.98,0.89,0.89,0.60,0.60])  # 21 al 23-12: muestra menos k2*dCE
def boundary(g,p):
    H=g['HOURS']; Q=g['Q'].copy().ffill().bfill(); days=np.asarray((H-T_FC0)/pd.Timedelta('1D'))
    # caudal futuro: después del último dato medido, curva del deshielo con el cuantil del ensamble de esta simulación
    qf=g['QFC']; z=p['z_q']; s=(qf['derretimiento_p75_mm_dia']-qf['derretimiento_p25_mm_dia'])/1.349
    fq=np.asarray(H>g['Q'].dropna().index.max()); Q=Q.values.copy(); Q[fq]=np.maximum(4.0,(qf['derretimiento_mm_dia']+z*s)[fq]*p['q_err'])
    QA=g['QA'].values.copy(); QA[np.isnan(QA)&np.asarray(H<pd.Timestamp('2026-12-24'))]=6.0; QA[np.isnan(QA)]=3.4
    rm=g['rm']; mn=rm.mn_disuelto_mg_L.copy()
    mn=mn.fillna(rm.mn_total_mg_L*0.88).fillna(.55+p['k2']*(rm.ce_uS_cm-280)); mn=mn.groupby(level=0).mean()
    tj=(mn.index+pd.Timedelta('90min')).values.astype('datetime64[s]').astype(float); th=(H+pd.Timedelta('30min')).values.astype('datetime64[s]').astype(float)
    # antes del rebalse, fondo; llegada interpolada entre las muestras de 08:35 y 12:27 del 25-11
    ex=p['f']*np.maximum(0,np.interp(th,tj,mn.values)-.6)
    pre=np.asarray(H<T_CE); arr=np.asarray(H<pd.Timestamp('2026-11-25 12:00')); ex[arr]=0
    C=np.where(pre,ex,0.0)
    obs=np.asarray((H>=T_CE)&(H<=T_OBS_END)); k=np.where(H>=pd.Timestamp('2026-12-19'),p['k2'],p['k1'])
    dce=np.nan_to_num(np.clip(g['CE'].values-p['ce_base'],0,None)); C[obs]+=(k*dce)[obs]
    r=p['r_scale']*np.interp(th,R_T.values.astype('datetime64[s]').astype(float),R_V); tail=np.asarray(H>=pd.Timestamp('2026-12-08'))&obs
    C[tail]+=np.maximum(0,r-p['bg'])[tail]
    # 23-12 20:00 a 29-12 07:00: la conductividad ya no distingue exceso; la entrada sale del Mn medido en San Enrique
    # (Aguas Andinas, total por rd = disuelto/total), en el mismo convenio que R_V para las muestras SMA de San Enrique
    se=g['SE']; ts=np.r_[R_T.values[-1:].astype('datetime64[s]').astype(float),se.index.values.astype('datetime64[s]').astype(float)]
    vs=np.r_[R_V[-1:]+p['k2']*max(0.0,351.0-p['ce_base']),se.values*p['rd']]   # 23-12 11:16: muestra SMA completa (1,15 mg/L disuelto)
    mid=np.asarray((H>T_OBS_END)&(H<=T_SE_END)); C[mid]=np.maximum(0,p['r_scale']*np.interp(th,ts,vs)-p['bg'])[mid]
    # después: el exceso decae con tau_fc; la filtración desde los diques (q_fil L/s, c_fil mg/L) sigue t_fil días
    # y su parte ya presente en la última medición no decae
    aft=np.asarray(H>T_SE_END); last=C[mid][-1]; Qa=Q[aft]; dd=days[aft]
    fil0=min(last,p['q_fil']/1000*p['c_fil']/Q[mid][-1]); fil=np.where(dd<p['t_fil'],p['q_fil']/1000*p['c_fil']/Qa,0.0)*(fil0/max(1e-9,p['q_fil']/1000*p['c_fil']/Q[mid][-1]))
    C[aft]=(last-fil0)*np.exp(-np.clip(dd,0,None)/p['tau_fc'])+fil
    can=np.where(H<CLOSE,p['q_canal'],0.0)
    return Q,QA,C,can
@nb.njit(cache=False)
def core(QLA,QAR,Cex,bg,can,vref,qref,iA,iSC,iZ,iF,iT,iM,qs,iC,Dd,ks,rr,fex,pc,ph,DX,DT,h23,kox,cmai):
    N=len(vref);NH=len(QLA);m=np.zeros((2,N));M=np.zeros((2,N));op=np.zeros((2,NH,len(pc)));prof=np.zeros((len(ph),N));bud=np.zeros(4);b23=np.zeros(4);bed=0.0
    # estado inicial en equilibrio de fondo
    ip=0;st=int(3600/DT)
    for h in range(-480,NH):
        hh=max(h,0);qin=np.zeros(N);cin=np.zeros(N);qo=np.zeros(N)
        for i,q,c in ((iA,QAR[hh],.05),(iSC,qs[0],.05),(iZ,qs[1],.08),(iF,qs[2],.03),(iT,qs[3],.03),(iM,qs[4],cmai)): qin[i]+=q;cin[i]+=q*c
        for i in iC: qo[i]+=can[hh]/len(iC)
        Q=np.maximum(.5,QLA[hh]+np.cumsum(qin-qo));v=vref*(Q/qref)**.4;A=Q/v;V=A*DX
        for s in range(st):
            for z in range(2):
                cb=bg if z==0 else (Cex[hh] if h>=0 else 0.0);prev=QLA[hh]*cb;dm=np.empty(N);C=m[z]/V
                for i in range(N):
                    F=Q[i]*C[i];dm[i]=prev-F-qo[i]*C[i]+(cin[i] if z==0 else 0.0);prev=F
                for i in range(N-1):
                    G=Dd*.5*(A[i]+A[i+1])/DX*(C[i]-C[i+1]);dm[i]-=G;dm[i+1]+=G
                if z==1 and h>=0:
                    bud[0]+=Q[-1]*C[-1]*DT;bud[3]+=QLA[hh]*cb*DT
                    for i in range(N): bud[1]+=qo[i]*C[i]*DT;bud[2]+=(1-fex)*ks*m[z,i]*DT
                for i in range(N):
                    dep=ks*m[z,i];rel=rr*M[z,i];m[z,i]=max(0.0,m[z,i]+(dm[i]+rel-dep)*DT);M[z,i]+=(fex*dep-rel)*DT
                    # pérdida de Mn disuelto de primer orden (oxidación y adsorción a partículas), permanente
                    ox=m[z,i]*(1.0-np.exp(-kox[i]*DT));m[z,i]-=ox
                    if z==1 and h>=0: bud[2]+=ox
        if h>=0:
            for z in range(2):
                for j in range(len(pc)): op[z,h,j]=m[z,pc[j]]/V[pc[j]]
            if ip<len(ph) and h==ph[ip]: prof[ip]=(m[0]+m[1])/V;ip+=1
            if h==h23: b23[:]=bud;bed=M[1].sum()
    return op,prof,bud/1e6,b23/1e6,bed/1e6
def run(g,seed):
    p=sample(np.random.default_rng(seed));Q,QA,C,can=boundary(g,p);P=g['P'];N=int(np.ceil(g['L']/DX));X=(np.arange(N)+.5)*DX/1000;cell=lambda km:min(N-1,int(km*1000//DX));KM=P['Confluencia Maipo']
    vref=np.where(X<30,p['v1'],np.where(X<KM,p['v2'],p['v3']))
    kox=np.where(X<30,0.0,np.where(X<KM,p['kox1'],p['kox2']))/86400;qref=np.where(X<30,12.,np.where(X<KM,25.,60.));H=g['HOURS']
    ph=np.array([i for i,t in enumerate(H) if t.hour==12 and t>=pd.Timestamp('2026-12-19')])
    iC=np.array([cell(k) for k in (60.,70.,P['Peñaflor (canal Tronco)'],78.,85.)])
    o=core(Q,QA,C,p['bg'],can.astype(float),vref,qref,cell(P['Confluencia El Arrayán']),cell(18.),cell(P['Zanjón de la Aguada']),cell(P['PTAS La Farfana']),cell(P['PTAS Mapocho-Trebal']),cell(KM),np.array([p['q_sc'],p['q_zan'],p['q_far'],p['q_tre'],p['q_maipo']]),iC,p['Dd'],p['ks']/86400,1/(p['tau_r']*86400),1-p['fperm'],np.array([cell(k) for k in P.values()]),ph,DX,DT,list(H).index(pd.Timestamp('2026-12-23 23:00')),kox,p['c_mai'])
    ld=Q*(C)*3600/1e6
    return dict(p=p,op=o[0].astype(np.float32),prof=o[1].astype(np.float32),bud=o[2],b23=o[3],bed=o[4],load=ld,C=C)
G = {}
def _run(s): return run(G, s)
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 800
    nc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    g = setup(); N = int(np.ceil(g['L'] / DX)); G.update(g)
    with mp.get_context('fork').Pool(nc) as pool: R = pool.map(_run, range(n), chunksize=8)   # una semilla por simulación: 0 a n-1
    pickle.dump(dict(R=R, PTS=list(g['P']), KM=list(g['P'].values()), H=g['HOURS'], X=(np.arange(N) + .5) * DX / 1000), open(WORK / 'mc.pkl', 'wb'))
    print('ok', n)
