"""Modelo 1D de transporte de Mn disuelto: Mapocho (Los Almendros) -> Maipo -> mar. Versión 2.

Volúmenes finitos, advección upwind explícita, dispersión centrada e intercambio con el lecho.
La entrada en Los Almendros sale solo de mediciones oficiales (SMA y DGA). Se siguen dos trazadores
por separado: el Mn previo al derrame (fondo) y el exceso.
Uso: python scripts/modelo.py [N=800]   -> work/mc.pkl  (~2 min con 2 núcleos)"""
import json, pickle, sys
import numpy as np, pandas as pd, numba as nb
from rutas import DATA, RES, WORK
def setup():
    g={}
    g['CAD']=json.load(open(RES / 'modelo' / 'cadena.json')); P={p['nombre']:p['km'] for p in g['CAD']['puntos']}
    lin=np.array(g['CAD']['linea'])
    def km_de(lon,lat): return float(lin[np.argmin(((lin[:,0]-lon)*np.cos(np.radians(33.4)))**2+(lin[:,1]-lat)**2),2])
    P['DGA Hualtatas (05730060)']=km_de(-70.52083,-33.37111); P['Rinconada / canal Las Mercedes']=P['Rinconada de Maipú (DGA)']
    P['San Enrique (SMA 9-268)']=km_de(-70.4735,-33.36263)
    g['P']=P; g['L']=g['CAD']['Ltot_km']*1000
    H=pd.date_range('2026-11-25','2027-01-22',freq='h',inclusive='left'); g['HOURS']=H
    # el 2-12 la estación no transmitió caudal (queda vacío en el CSV) y se interpola
    d=pd.read_csv(DATA / 'dga' / 'dga_los_almendros_horario.csv',parse_dates=['t']).set_index('t').reindex(H)
    a=pd.read_csv(DATA / 'dga' / 'dga_horario_2026.csv',parse_dates=['t']).set_index('t').reindex(H)
    g['Q']=d.Q.where(d.Q>0).interpolate(limit_area='inside'); g['CE']=d.CE_media.interpolate(limit=30,limit_area='inside'); g['QA']=a['Q_AR'].interpolate(limit_area='inside')
    m=pd.read_csv(DATA / 'muestras' / 'mn_oficial.csv',parse_dates=['fecha_hora']); g['rm']=m[m.punto=='RM-LA'].set_index('fecha_hora').sort_index()
    return g
DX=500.0; DT=120.0; T_OBS_END=pd.Timestamp('2026-12-23 20:00'); T_FC0=pd.Timestamp('2026-12-24'); CLOSE=pd.Timestamp('2026-12-19 12:00'); T_CE=pd.Timestamp('2026-12-02 14:00')
def sample(rng):
    lu=lambda a,b: float(np.exp(rng.uniform(np.log(a),np.log(b)))); u=rng.uniform
    return dict(k1=u(.015,.024),k2=u(.019,.032),ce_base=u(245,265),f=u(.50,.70),r_scale=u(.8,1.25),bg=u(.20,.35),tau_fc=lu(4,20),
        q_sc=u(0,4),q_zan=u(1,4),q_far=u(5.5,8.8),q_tre=u(3,6.6),q_canal=u(3,10),q_maipo=u(140,190),v1=u(1.3,2.0),v2=u(.7,1.3),v3=u(.6,1.2),Dd=lu(10,80),
        ks=lu(.05,.6),tau_r=lu(5,40),fperm=u(.2,.7),q_fc=u(7.4,9.0),q_trend=u(-.15,0))
# Mn disuelto medido en agua mezclada sin pulso (DGA 10 y 17-12; SMA San Enrique 17, 18 y 23-12)
R_T=pd.to_datetime(['2026-12-08','2026-12-10 11:35','2026-12-17 11:10','2026-12-18 11:22','2026-12-20 12:00','2026-12-21 10:00','2026-12-23 11:16'],format='mixed'); R_V=np.array([1.45,1.34,0.98,0.89,0.89,0.60,0.60])  # 21 al 23-12: muestra menos k2*dCE
def boundary(g,p):
    H=g['HOURS']; Q=g['Q'].copy().ffill().bfill(); fc=np.asarray(H>=T_FC0); days=np.asarray((H-T_FC0)/pd.Timedelta('1D'))
    Q=Q.values.copy(); Q[fc]=np.maximum(5.0,p['q_fc']+p['q_trend']*days[fc])
    QA=g['QA'].fillna(6.0).values.copy(); QA[fc]=3.4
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
    last=C[obs][-12:].mean(); aft=np.asarray(H>T_OBS_END); C[aft]=last*np.exp(-np.clip(days,0,None)/p['tau_fc'])[aft]
    can=np.where(H<CLOSE,p['q_canal'],0.0)
    return Q,QA,C,can
@nb.njit(cache=False)
def core(QLA,QAR,Cex,bg,can,vref,qref,iA,iSC,iZ,iF,iT,iM,qs,iC,Dd,ks,rr,fex,pc,ph,DX,DT,h23):
    N=len(vref);NH=len(QLA);m=np.zeros((2,N));M=np.zeros((2,N));op=np.zeros((2,NH,len(pc)));prof=np.zeros((len(ph),N));bud=np.zeros(4);b23=np.zeros(4);bed=0.0
    # estado inicial en equilibrio de fondo
    ip=0;st=int(3600/DT)
    for h in range(-480,NH):
        hh=max(h,0);qin=np.zeros(N);cin=np.zeros(N);qo=np.zeros(N)
        for i,q,c in ((iA,QAR[hh],.05),(iSC,qs[0],.05),(iZ,qs[1],.08),(iF,qs[2],.03),(iT,qs[3],.03),(iM,qs[4],.05)): qin[i]+=q;cin[i]+=q*c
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
        if h>=0:
            for z in range(2):
                for j in range(len(pc)): op[z,h,j]=m[z,pc[j]]/V[pc[j]]
            if ip<len(ph) and h==ph[ip]: prof[ip]=(m[0]+m[1])/V;ip+=1
            if h==h23: b23[:]=bud;bed=M[1].sum()
    return op,prof,bud/1e6,b23/1e6,bed/1e6
def run(g,seed):
    p=sample(np.random.default_rng(seed));Q,QA,C,can=boundary(g,p);P=g['P'];N=int(np.ceil(g['L']/DX));X=(np.arange(N)+.5)*DX/1000;cell=lambda km:min(N-1,int(km*1000//DX));KM=P['Confluencia Maipo']
    vref=np.where(X<30,p['v1'],np.where(X<KM,p['v2'],p['v3']));qref=np.where(X<30,12.,np.where(X<KM,25.,60.));H=g['HOURS']
    ph=np.array([i for i,t in enumerate(H) if t.hour==12 and t>=pd.Timestamp('2026-12-19')])
    iC=np.array([cell(k) for k in (60.,70.,P['Peñaflor (canal Tronco)'],78.,85.)])
    o=core(Q,QA,C,p['bg'],can.astype(float),vref,qref,cell(P['Confluencia El Arrayán']),cell(18.),cell(P['Zanjón de la Aguada']),cell(P['PTAS La Farfana']),cell(P['PTAS Mapocho-Trebal']),cell(KM),np.array([p['q_sc'],p['q_zan'],p['q_far'],p['q_tre'],p['q_maipo']]),iC,p['Dd'],p['ks']/86400,1/(p['tau_r']*86400),1-p['fperm'],np.array([cell(k) for k in P.values()]),ph,DX,DT,list(H).index(pd.Timestamp('2026-12-23 23:00')))
    ld=Q*(C)*3600/1e6
    return dict(p=p,op=o[0].astype(np.float32),prof=o[1].astype(np.float32),bud=o[2],b23=o[3],bed=o[4],load=ld,C=C)
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 800
    g = setup(); N = int(np.ceil(g['L'] / DX))
    R = [run(g, s) for s in range(n)]   # una semilla por simulación: 0 a n-1
    pickle.dump(dict(R=R, PTS=list(g['P']), KM=list(g['P'].values()), H=g['HOURS'], X=(np.arange(N) + .5) * DX / 1000), open(WORK / 'mc.pkl', 'wb'))
    print('ok', n)
