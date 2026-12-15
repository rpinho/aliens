from standard import *
from collections import defaultdict
from functools import lru_cache
def read(k):return list(csv.DictReader(open(k+'.csv')))
def save(k,arr):
 if not arr:return
 with open(k+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=arr[0],lineterminator='\n');w.writeheader()
  for r in arr:w.writerow({k:'%.10g'%v if isinstance(v,(float,np.floating))else v for k,v in r.items()})
A={q['source']:q for q in read('matches')}
bands=[4,5,1,2]
windows={4:(2.4,3.9,2.98,3.45,5,2.95,3.60),5:(3.76,4.48,4.05,4.18,4,3.98,4.25),1:(.72,1.14,.91,.98,5,.85,1.04),2:(1.08,1.68,1.25,1.40,4,1.22,1.43)}
def interval(t):return 0 if 60880<=t<=60910 else 1 if 61240<=t<=61275 else 2 if 61050<t<61100 else -1
def source(k):
 d=defaultdict(list)
 for q in read(k):
  s=q['source'];assert (s==ID)==(k=='object')
  b=int(q['detector']);w=float(q['wavelength']);t=float(q['mjd'])
  if s not in A or float(q['peak_snr'])<15 or interval(t)<0:continue
  if not windows[b][0]<=w<=windows[b][1]:continue
  d[b,s].append((w,float(q['aperture']),float(q['epsf']),interval(t),int(q['frame'])))
 return {k:np.array(sorted(r))for k,r in d.items()}
def gains(F):
 work=defaultdict(list)
 for (b,s),a in F.items():
  assert s!=ID
  if len(a)<8:continue
  x=np.log(a[:,0]);y=np.log(a[:,1:3]);P=np.stack([np.ones(len(x)),x,x*x],axis=1)
  resid=y-P@np.linalg.lstsq(P,y,rcond=None)[0]
  for i,z in zip(a[:,4],resid):work[int(i)].append(z)
 return {i:np.exp(np.median(v,axis=0))for i,v in work.items()if len(v)>=10}
def supports(a,b):
 _,_,l,h,n,_,_=windows[b]
 return len(a)>=n and len(np.unique(a[:,0]))>=4 and a[:,0].min()<=l and a[:,0].max()>=h
def periods(a,b,factor=None):
 if factor is not None:
  a=a[[int(i)in factor for i in a[:,4]]].copy()
  if len(a):a[:,1:3]/=np.array([factor[int(i)]for i in a[:,4]])
 parts=[a[a[:,3]==j]for j in range(3)]
 if all(supports(x,b)for x in parts[:2]):return parts
 return []
@lru_cache
def grid(b,center):
 l,h=windows[b][-2:]
 if b==4:
  w,r,_=np.loadtxt('W1.txt').T
  if center:r=r*((w>=l)&(w<=h))
  r=r/w*np.gradient(w)
  r[[0,-1]]*=.5
 else:
  w=np.geomspace(l,h,121)
  r=np.ones(len(w));r[[0,-1]]*=.5
 return np.log(w),r/r.sum()
def integrate(a,b,method='linear',slope=0,center=0):
 q,z=grid(b,center);x=np.log(a[:,0]);y=np.log(a[:,1:3])
 edges=q.clip(x.min(),x.max())
 if method=='linear':p=np.array([np.interp(edges,x,v)for v in y.T])
 else:
  P=np.stack([np.ones(len(x)),x,x*x],axis=1)
  R=np.vstack([np.ones(len(q)),edges,edges*edges])
  p=np.linalg.lstsq(P,y,rcond=None)[0].T@R
 return np.exp(p+(q-edges)*slope)@z
def ratios(a,b):
 out={}
 if not a:return out
 for method in ['linear','quad']:
  for slope in [0,-2]:
   for center in ([0,1]if b==4 else [1]):
    v=[integrate(z,b,method,slope,center)for z in a[:2]]
    out[method,slope,center]=v[0]/v[1]
 return out
def tables(F,b,sens=False):
 offset=gains(F) if sens else None
 return {s:q for (d,s),a in F.items()if d==b and(q:=ratios(periods(a,b,offset),b))}
def classify(b,v):
 if b==4:return (v>1.04).all(1)
 if b==5:return (v<.98).all(1)
 return (v>1.04).all(1)|(v<.96).all(1)
def group(k,b):
 u=A[k];q='w2'if b in (2,5)else 'w1'
 names=['all','east'if float(G[k]['ra'])>float(G[ID]['ra'])else'west']
 if abs(float(u['color'])-1.3538151)<.5:names+=['color']
 if abs(float(u[q])-float(A[ID][q]))<1.5:names+=['bright']
 return names
def decide(b,n,q):
 m=q.mean()
 return n>=30 and m<.05
def estimate(b,M,rng):
 v=np.array([x/np.median(np.delete(M,i,axis=0),axis=0) for i,x in enumerate(M)])
 inj=[1.07]if b==4 else [.96]if b==5 else [1.07,.93]
 n=len(M);ii=rng.integers(n,size=16384);null=classify(b,v);sample=null[ii]
 data=[classify(b,v*k)for k in inj];sens=min(r[ii].mean()for r in data)
 ok=decide(b,n,sample)and decide(b,n,null)and sens>=.80 and min(r.mean() for r in data)>=.8
 return dict(n=n,a=np.median(M[:,0]),p=np.median(M[:,1]),fp=int(null.sum()),inj=min(int(r.sum())for r in data),null=sample.mean(),sensitivity=sens,passed=int(ok),q025a=np.quantile(v[:,0],.025),q975a=np.quantile(v[:,0],.975),q025p=np.quantile(v[:,1],.025),q975p=np.quantile(v[:,1],.975))
def qualify(F):
 rng=np.random.default_rng(890542);out=[];counts=[]
 for b in bands:
  for correction in [0,1]:
   T=tables(F,b,correction)
   for g in ['bright','all','color','east','west']:
    keys=sorted(s for s in T if g in group(s,b))
    counts.append(dict(b=b,correction=correction,group=g,n=len(keys)))
    if len(keys)<3:continue
    for m,v,c in sorted(T[keys[0]]):
     X=np.array([T[s][m,v,c]for s in keys])
     out.append(dict(b=b,correction=correction,group=g,method=m,slope=v,central=c,**estimate(b,X,rng)))
 save('counts',counts);save('gate',out)
 return out
if __name__=='__main__':
 F=source('field');r=qualify(F)
 for b in bands:print(b,[(g,sum(q['passed']for q in r if q['b']==b and q['group']==g))for g in ['bright','all','color','east','west']])
