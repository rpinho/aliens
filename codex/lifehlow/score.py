from center import *
methods=['gauss','moment']
def design(v,epoch):
 scan=sense[epoch]
 a=np.column_stack([1-scan,scan])
 m=t[epoch]*speed
 f=v[epoch];h=-m*f
 B=np.column_stack([a,f,h])
 P=np.eye(len(m))-a@np.linalg.pinv(a)
 q=P@f
 W=np.linalg.pinv(B)
 C=W[-1]@(-m)
 return dict(B=B,w=W[-1],coef=W[-2],simple=q/(q@q),C=C,R=-q@h/(q@q),P=P)
def analyze(b,D,v=None):
 if v is None:v=fractional(b)
 rows=[]
 for s,e,y,snr in D:
  d=design(v,e)
  for j,m in enumerate(methods):
   V=y[:,j,:];a=d['w']@V;l=d['coef']@V;r=d['simple']@V
   rms=np.sqrt(np.mean((d['P']@V)**2,axis=0))
   rows.append(dict(b=b,m=m,source=s,n=len(e),snr=snr,C=d['C'],effective=d['R'],norm=1/np.linalg.norm(d['w']),eta=a[0],cross=a[1],u=l[0],v=l[1],disp_u=r[0],disp_v=r[1],rms_u=rms[0],rms_v=rms[1]))
 return rows
def srcmonths(b,obj=False):
 data=defaultdict(list)
 for r in read('months_'+tag(b,obj)):data[r['source']].append(r)
 out=[]
 for s,R in sorted(data.items()):
  e=np.array([int(q['visit'])for q in R])
  y=np.array([[float(q[k])for k in ['ga_u','ga_v','mo_u','mo_v']]for q in R]).reshape(-1,2,2)
  out.append((s,e,y,float(R[0]['snr'])))
 return out
def force(b):
 v=fractional(b);e=np.arange(len(t));d=design(v,e)
 for r in [-1400,-100,0,350,1100]:
  for a,B in [(0.,0.),(1.,0.),(.5,.5),(1.,.35)]:
   f=a*v+B*(1-v)
   x=(r-t*speed)*f
   assert abs(d['w']@x-(a+B*(d['C']-1)))<1.e-9
   if B==0:assert abs(d['simple']@x-a*(r-d['R']))<1e-7
 return d
def calibration(b):
 D=srcmonths(b);r=analyze(b,D);save(f'field_stats{b}',r)
 d=force(b)
 rng=np.random.default_rng(4578+b);N=32768
 out=[];floors=[];station=[]
 for method in methods:
  data=[q for q in r if q['m']==method]
  for name,limit in [('main',30),('mid',60),('high',100)]:
   sel=[q for q in data if q['snr']>=limit]
   if len(sel)<8:continue
   n=len(sel);a=np.array([q['eta']for q in sel]);c=np.array([q['C']for q in sel])
   draw=rng.integers(n,size=N);eta=a[draw];clock=(a>.5).mean();miss=(a<=-.5).mean()
   # Random permutations of visit residuals, preserve scan direction.
   alt=[]
   for s,e,y,snr in D:
    if snr<limit:continue
    q=design(fractional(b),e)
    z=y[:,methods.index(method),0]
    p=np.tile(z,(1+N//n,1))
    for h in [0,1]:
     where=sense[e]==h;xx=p[:,where]
     p[:,where]=np.take_along_axis(xx,rng.random(xx.shape).argsort(1),axis=1)
    alt.extend(p@q['w'])
   alt=np.array(alt)
   out.append(dict(b=b,m=method,group=name,n=n,minimum_C=c.min(),median=np.median(a),q025=np.quantile(a,.025),q975=np.quantile(a,.975),fp=int(np.sum(a>.5)),miss=int(np.sum(a<=-.5)),null=(eta>.5).mean(),sensitivity=(eta>-.5).mean(),shuffle=(alt>.5).mean(),shufrec=(alt>-.5).mean(),usable=int(n>=30 and clock<.05 and miss<=.15)))
   for vary in [0,.25,.5,.75,1]:
    for base in [0,.025,.05,.1,.2,.35,.5]:
     if vary+base==0:continue
     score=eta+vary+base*(c[draw]-1)
     station.append(dict(b=b,m=method,group=name,eta=vary,beta=base,peak=vary*fractional(b).max()+base*(1-fractional(b).max()),sensitivity=(score>.5).mean(),p05=np.quantile(score,.05)))
   if n<45:continue
   # Draw independent calibration and validation groups of stars once.
   Q=np.array([[q['disp_u'],q['disp_v']]for q in sel])
   idx=rng.permutation(n);cal,test=idx[:n//2],idx[n//2:]
   thr=np.quantile(np.linalg.norm(Q[cal],axis=1),.975)
   raw=np.linalg.norm(Q[test],axis=1)
   z=Q[rng.choice(test,size=N)]
   ang=rng.uniform(-np.pi,np.pi,N);u=np.stack([np.cos(ang),np.sin(ang)],axis=1)
   for delta in np.arange(0,1501,25):
    amp=np.linalg.norm(z+delta*u,axis=1)
    floors.append(dict(b=b,m=method,group=name,train=len(cal),test=len(test),threshold=thr,fp=np.sum(raw>thr),offset=delta,peak_shift=delta*fractional(b).max(),detection=(amp>thr).mean()))
 save(f'cal{b}',out);save(f'floor{b}',floors);save(f'station{b}',station)
 print('control',b,d['C'],d['R'],[x for x in out if x['group']=='main'],flush=True)
if __name__=='__main__':calibration(int(sys.argv[1]))
