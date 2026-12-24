import pickle, numpy as np, pandas as pd, json
from rutas import RES, WORK
D = pickle.load(open(WORK / 'mc_cerradas.pkl','rb')); R=D['res']; H=D['HOURS']; PTS=D['PTS']
d4=(H>=pd.Timestamp('2026-12-04'))&(H<pd.Timestamp('2026-12-05')); jLB,jQN=PTS.index('Lo Barnechea / La Dehesa'),PTS.index('Renca / Quinta Normal')
A=[r for r in R if 12<=r['pts'][d4,jLB].mean()<=26 and 0.6<=r['pts'][d4,jQN].mean()/r['pts'][d4,jLB].mean()<=0.95]
j=PTS.index('Talagante'); days=pd.date_range('2026-11-25','2027-01-21')
def fin(r):
    dm=np.array([r['pts'][(H>=d)&(H<d+pd.Timedelta('1D')),j].mean() for d in days]); a=np.where(dm>0.2)[0]; return a[-1]+1 if len(a) else 0
f=np.array([fin(r) for r in A]); par=pd.DataFrame([r['p'] for r in A])
print(par.apply(lambda c: pd.Series(c).rank().corr(pd.Series(f).rank())).sort_values(key=abs,ascending=False).head(8).round(2))
# arrival of the 19-12 pulse at each point (median run series): first hour after 19-12 06:00 where C > 2x value at 19-12 06:00 + 1
hw=(H>=pd.Timestamp('2026-12-19 06:00'))&(H<pd.Timestamp('2026-12-24'))
med=np.median(np.stack([r['pts'][hw] for r in A]),0); hh=H[hw]
arr={}
for k,col in zip(PTS,med.T):
    base=col[0]; pk=col.max(); thr=base+0.5*(pk-base)
    i=np.argmax(col>thr); ipk=np.argmax(col); i2=ipk+np.argmax(col[ipk:]<thr)
    arr[k]=dict(llega=hh[i].strftime('%d-%m %H:00'),pico=hh[ipk].strftime('%d-%m %H:00'),cpico=round(float(pk),2),pasa=hh[i2].strftime('%d-%m %H:00'))
    print(f"{k[:34]:34s}", arr[k])
json.dump(arr,open(RES / 'modelo' / 'arribo_1912.json','w'))
