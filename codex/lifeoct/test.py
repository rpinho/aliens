import numpy as np,csv,datetime as dt
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download=False
def read(f):return list(csv.DictReader(open(f)))
def write(f,l):
 with open(f,'w')as h:
  w=csv.DictWriter(h,list(l[0]),lineterminator='\n');w.writeheader();w.writerows(l)
L,R=2461332.2,2461337.3
A=np.linspace(L,R,241)
def bjd(v):
 t=Time(v,format='jd',scale='utc',location=EarthLocation.from_geocentric(0,0,0,unit='m'))
 return (t.tdb+t.light_travel_time(SkyCoord(301.564386*u.deg,44.456886*u.deg))).jd
def process():
 a=read('photo.csv');assert len(a)==284 and len({tuple(r.values())[1:]for r in a})==284
 assert sum(int(r['rows'])for r in read('archive.csv'))==284 and all(int(r['partial'])==0 for r in read('archive.csv'))
 b=bjd(np.array([float(r['jd'])for r in a]))
 valid=[];summary=[]
 for r,t in zip(a,b):
  try:m,e=float(r['mag']),float(r['err'])
  except ValueError:continue
  if e>0 and np.isfinite(m+e):valid.append((r['observer']+'_'+r['band'][-1],r['date'][:10],t,m,e))
 out=[]
 for g in sorted(set(r[0]for r in valid)):
  h=[r for r in valid if r[0]==g];train=[r for r in h if r[2]<L-1.4375 or r[2]>R+1.4375]
  med=np.array([np.median([r[3]for r in train if r[1]==d])for d in sorted({r[1]for r in train})])
  if len(med)<3:continue
  ref=np.median(med);scatter=max(.003,1.4826*np.median(abs(med-ref)))
  summary.append(dict(group=g,nights=len(med),base=round(ref,6),mad=round(scatter,6)))
  for _,d,t,m,e in h:
   if L-.4375<=t<=R+.4375:
    out.append(dict(group=g,night=d,t=round(t,8),mag=m,err=e,delta=round(m-ref,7),sigma=round(max(e,scatter),7),base_err=round(1.2533*max(scatter,np.median([r[4]for r in train]))/np.sqrt(len(med)),7)))
 write('baseline.csv',summary);write('epochs.csv',out)
 print('rows, finite positive errors, event, observers, nights',len(a),len(valid),len(out),len({r['group'].split('_')[0]for r in out}),len({r['night']for r in out}))
 return out
def run(rows,k,amp,box=False):
 g=np.array([r['group']for r in rows]);n=np.array([r['group'].split('_')[0]+r['night']for r in rows])
 t,y,s,h=np.array([[r[i]for i in ['t','delta','sigma','base_err']]for r in rows]).T
 def eq(v):return v[:,None]==v[None,:]
 C=np.diag(s*s)+eq(n)*amp**2+eq(g)*h[:,None]*h[None,:]
 rng=np.random.default_rng(5529753)
 x=np.maximum(0,.4375-abs(A[:,None]-t))
 shape=(x>0).astype(float)if box else np.minimum(1,x/.18)
 model=-2.5*np.log10(1-(.01 if box else .011)*shape)
 W=np.linalg.solve(C,model.T);norm=np.sqrt((W*model.T).sum(0));Q=W/np.where(norm>0,norm,1)
 observed=y@Q
 def draw():
  z=rng.standard_normal((8192,len(t)))@np.linalg.cholesky(C).T
  return z@Q
 threshold=np.quantile(draw().max(1),.99);sim=draw()
 recovery=((sim+norm)>threshold).mean(0)
 sham=((sim-norm)>threshold).mean(0)
 print(k,'any exposure',sum(norm>0),'flat exposure',sum(shape.max(1)==1),'peak',round(observed.max(),3),round(A[observed.argmax()],5),'min',round(observed.min(),3),'threshold',round(threshold,3),'null',sum(sim.max(1)>threshold),'of 8192')
 print('sensitivity avg max n95, sham',round(recovery.mean(),4),round(recovery.max(),4),sum(recovery>=.95),round(sham.mean(),4))
 groups=np.unique(n);assert all(len(r)>0 for r in groups)
 # Exchange signs once per entire observer-night. A sensitivity check, not a new threshold.
 signs=rng.choice([-1.,1.],(8192,len(groups)))
 blocks=np.stack([y[n==name]@Q[n==name]for name in groups])
 assert np.allclose(blocks.sum(0),observed)
 print('sign shams >= peak',sum((signs@blocks).max(1)>=observed.max()-1e-9),'blocks',len(groups))
 if k=='base':
  write('window.csv',[dict(bjd=round(a,8),n=int(sum(m>0)),score=round(o,6),expected=round(w,6),recovery=round(p,6))for a,m,o,w,p in zip(A,model,observed,norm,recovery)])
  for f in np.array_split(np.arange(len(A)),2):print('half avg',round(recovery[f].mean(),4))
 return recovery
if __name__=='__main__':
 rows=process()
 run(rows,'base',.004);run(rows,'double',.008);run(rows,'box',.004,True)
 for who in sorted({r['group'].split('_')[0]for r in rows}):run([r for r in rows if not r['group'].startswith(who+'_')],'omit'+who,.004)
