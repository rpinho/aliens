from prep import *
from bound import envelope
# For each numerator wavelength separately, discard all denominator
# weights at shorter or equal wavelengths. Use the resulting conservative
# upper ratio only if every retained numerator has positive longer mass.
def weak_ratio(x,y,u,v):
 assert np.all(np.diff(y)>0) and x.max()<y.max()
 return (u/np.cumsum(v[:,::-1],axis=1)[:,::-1][:,np.searchsorted(y,x,side='right')]).sum(1)
def checks():
 n=8192
 rng=np.random.default_rng(341987)
 # Random overlapping 8 point bands, numerator all shorter than longest denominator.
 x=np.array([1.,1.5,2.,2.3,2.8,3.,3.6,4.4])
 y=np.array([2.,2.2,2.9,3.2,3.5,3.8,4.6,5.])
 u=rng.dirichlet(np.ones(8),n);v=rng.dirichlet(np.ones(8),n)
 cap=rng.uniform(420.,1200.,(n,1))
 def shape(z,T):
  return bb(z,T)/bb(5000/T,T)
 kx=rng.uniform(.1,3,(n,8));ky=rng.uniform(.1,3,(n,8))
 a=rng.uniform(0,.35,(n,1));b=a+rng.uniform(.0001,.01,(n,1))
 e=a+rng.random((n,1))*(b-a)
 hi=weak_ratio(x,y,u*shape(x,cap)*np.exp(-a*kx),v*shape(y,cap)*np.exp(-b*ky))
 F=np.zeros((2,n))
 for _ in range(3):
  T=rng.uniform(.5,1,(n,1))*cap
  coef=rng.uniform(.1,2,(n,1))
  for i,(z,w,k) in enumerate([(x,u,kx),(y,v,ky)]):
   F[i]+=(w*shape(z,T)*np.exp(-e*k)*coef).sum(1)
 assert np.all(F[0]<=hi*F[1])
 assert (F[1]*(hi+.01)>hi*F[1]).all()
 shuffled=(F[0]>hi*rng.permutation(F[1])).sum()
 # Counterexample to using whole overlapping bands as ordered.
 nx=np.array([1.,4.4]);ny=np.array([2.,5.])
 w=np.array([.999,.001]);v=np.array([.999999,.000001])
 f=lambda t:bb(nx,t)@w/(bb(ny,t)@v)
 assert f(300)>f(800)
 print('overlap controls',n,'scramble cuts',shuffled,'invalid whole-band Q at 300K vs 800K',f(300),f(800))
def allwings(kind,T):
 w,l,h,x,r,o=obs(kind,trim=99.)
 S,D,k=terms(x,r,T)
 i=[23,12,154,14,88,54,60]
 j=[0,1,7,15,15,15,51]
 m=[23,23,58,58,44,52,58]
 assert min(k.ravel())>=0 and np.all(r>=0)
 e=np.linspace(0,.35,3501)[:,None]
 def tab(a):
  valid=r[a]>0
  mat=np.exp(-e*k[a,valid])
  return x[a,valid],mat*S[a,valid],mat*D[a,valid]
 table={q:tab(q) for q in set(i+j+m)}
 smax=np.min([h[q]/table[q][1][1:].sum(1) for q in i],axis=0)
 out=[];n=0
 for a,b in zip(j,m):
  xj,Sj,Dj=table[a];xm,Sm,Dm=table[b]
  assert xj.max()<xm.max()
  n+=int(xj.max()>=xm.min())
  Q=weak_ratio(xj,xm,Dj[:-1],Dm[1:])
  hi=Q*h[b]+smax*np.maximum(0,Sj[:-1].sum(1)-Q*Sm[1:].sum(1))
  out.append(hi/l[a])
 B=np.array(out)
 return dict(kind=kind,cap=T,overlap=n,maxstellar=smax.max(),joint=B.min(0).max(),ir=B[2:].min(0).max())
def feedback():
 ref=read('inputs/thermal.csv')[0]
 rows=[]
 for kind in ['Cent','Allpix','mono']:
  w,l,h,x,r,o=obs(kind)
  S,D,k=terms(x,r,555.)
  assert np.all(k>=0) and np.all(r>=0)
  maxA=h[154]/(S[154]*np.exp(-k[154]*.35)).sum()
  def info(s,tag):
   L=float(ref['L'])*s/A
   Tmax=float(ref['grain_K'])*(s/A)**.25*(float(ref['M'])/.6)**(1/6)
   rows.append(dict(kind=kind,tag=tag,A=s,L=L,Tmax=Tmax,Tref=Tmax*(.6/float(ref['M']))**(1/6)))
   return Tmax
  assert info(maxA,'upper')<555
  for row in read('search.csv'):
   if row['kind']==kind and row['passes']=='1':
    assert float(row['stellar'])<=maxA
    info(float(row['stellar']),row['T'])
  for delta in [.0001,.00005]:
   for cap in [555.,627.] if kind!='mono' else [555.]:
    e,calc=envelope(x,r,cap,delta=delta)
    assert calc(l,h).min(1).max()<1
  assert any(row['kind']==kind and float(row['T'])==630. and float(row['worst'])<=1.25 and float(row['optical'])<.1 for row in read('certificate.csv'))
 save('feedback.csv',rows)
 save('wings.csv',[allwings(k,T) for k in ['Cent','Allpix'] for T in [483.34,555.,581.,610.,627.,630.]])
if __name__=='__main__':checks();feedback()
