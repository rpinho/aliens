from fitlib import *
P=np.linspace(1295.725962904985,1295.860619654874,241)
def collect():
 for cycle in [-1,1]:
  lo,hi=sorted(T+cycle*P[[0,-1]])
  for prefix,tab in [('m','c'),('sha','check')]:
   v=read(prefix+str(cycle)+'.csv')[0];a,b=bjd([float(v[k])for k in 'ab'])
   print(cycle,prefix,'margin',round(lo-.4375-a,3),round(b-hi-.4375,3))
   assert a<lo-.4375 and b>hi+.4375
   assert all(abs(bjd(float(r['jd']))-(lo+hi)/2)>.4375+(hi-lo)/2 for r in read(tab+str(cycle)+'.csv'))
 rows=read('photo.csv');assert len(rows)==284
 valid=[]
 for r,t in zip(rows,bjd([float(r['jd'])for r in rows])):
  try:y,e=float(r['mag']),float(r['err'])
  except ValueError:continue
  if e>0 and np.isfinite(y+e):valid.append((r['observer']+'_'+r['band'],r['date'][:10],t,y,e))
 lo,hi=T+2*P[[0,-1]];out=[]
 for g in sorted(set(r[0] for r in valid)):
  a=[r for r in valid if r[0]==g]
  train=[r for r in a if not lo-1.4375<=r[2]<=hi+1.4375 and not 2461332.2-1.4375<=r[2]<=2461337.3+1.4375]
  nights=sorted(set(r[1] for r in train))
  if len(nights)<3:continue
  z=np.array([np.median([r[3]for r in train if r[1]==n])for n in nights])
  ref=np.median(z);scatter=max(.003,1.4826*np.median(abs(z-ref)))
  se=1.2533*max(scatter,np.median([r[4]for r in train]))/np.sqrt(len(z))
  for _,d,t,y,e in a:
   if lo-.45<=t<=hi+.45:
    out.append((g,d,t,y-ref,max(e,scatter),se));print(g,d,len(nights),round(t,6),np.round([y-ref,max(e,scatter),se],6))
 return out
def model(t,delta):return -2.5*np.log10(1-.011*np.clip((.4375-abs(T+delta+2*P[:,None]-t))/.18,0,1))
def run(rows,amp=.004,delta=0):
 t,y,e,h=np.array([i[2:]for i in rows]).T
 g=np.array([i[0]for i in rows])
 night=np.array([i[0].split('_')[0]+i[1]for i in rows]);N=np.unique(night)
 C=np.diag(e*e)+(night[:,None]==night)*amp**2+(g[:,None]==g)*np.outer(h,h)
 L=np.linalg.cholesky(C);m=model(t,delta);W=np.linalg.solve(C,m.T)
 norm=np.sqrt((W.T*m).sum(1));assert np.all(norm>0)
 Q=W/norm;score=y@Q
 z=np.linalg.solve(L,m.T)
 assert np.allclose(np.linalg.norm(z,axis=0),norm)
 assert np.allclose(np.linalg.solve(L,y)@z/norm,score)
 rng=np.random.default_rng(357891)
 def noise():return rng.standard_normal((8192,len(t)))@L.T@Q
 crit=np.quantile(noise().max(1),.99);sham=noise()
 rec=((sham+norm)>crit).mean(0);neg=((sham-norm)>crit).mean(0)
 assert np.max(neg)<.02 and abs((sham.max(1)>crit).mean()-.01)<.006
 assert np.min(((sham+7)>crit).mean(0))>.99
 block=np.array([y[night==n]@Q[night==n]for n in N]);assert np.allclose(block.sum(0),score)
 signs=rng.choice([-1,1],(8192,len(N)))@block
 print(len(N),amp,delta,'scores min/max, threshold, strength, sensitivity min mean max',np.round([score.min(),score.max(),crit,norm.min(),norm.max(),rec.min(),rec.mean(),rec.max()],4),'null detections, sign >= peak',sum(sham.max(1)>crit),sum(signs.max(1)>=score.max()-1e-9))
 if len(N)==2 and amp==.004 and delta==0:
  np.savetxt('period.csv',np.stack([P,norm,score,rec,neg],1),delimiter=',',fmt='%.9f',header='period_days,expected,observed,recovery,wrong_sign',comments='')
if __name__=='__main__':
 a=collect();assert len(a)==6
 for amp in [.004,.008]:
  for delta in [0,-.004,.004]:run(a,amp,delta)
 for who in ['SJMJ','DFS']:
  b=[i for i in a if i[0].startswith(who)]
  print(who,'covered',sum(model(np.array([r[2]for r in b]),0).max(1)>0))
  if np.all(model(np.array([r[2]for r in b]),0).max(1)>0):run(b)
