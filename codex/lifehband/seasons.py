from prep import *
from scipy.optimize import minimize
def run():
 t,d,p,w0,a,f=spectra()
 X=[q for q in read('inputs/summer.csv')if q['detector']=='3']
 t=np.r_[[float(q['t'])for q in zobs()],t,[float(q['mjd'])for q in X]]
 d=np.r_[0,0,d,np.full(9,3)]
 assert len(set(zip(d,t)))==len(t)
 w,l,h,x,r,o=obs()
 n=len(w)
 season=np.digitize(t,[61000.,61200.])
 assert set(season[:2])=={1}
 e=np.linspace(0,.35,3501)
 grid=[483.34,555.,581.,627.,630.,684.]
 tables=[];stars=[]
 for T in grid:
  S,D,k=terms(x,r,T);tables.append(D)
 stack=np.stack([S,*tables])
 assert np.all(r>=0) and np.all(k>=0)
 V=np.zeros((len(stack),n,len(e)))
 for i in range(n):
  sel=r[i]>0
  V[:,i,:]=stack[:,i,sel]@np.exp(-e[None,:]*k[i,sel,None])
 rows=[];witness=[]
 mag0=np.array([float(z['raw_zp'])for z in o])
 ref=read('inputs/thermal.csv')[0]
 for u,label in enumerate(['sum25','jan26','sum26']):
  I=np.where((season==u)&(d>0))[0]
  star=V[0]
  limit=h[I,None]/star[I,1:]
  Amax=limit.min(0)
  Tmax=float(ref['grain_K'])*(Amax.max()/A)**.25*(float(ref['M'])/.6)**(1/6)
  for optical in ([False,True]if u==1 else [False]):
   pairs=[(j,m)for j in I if 1.8<=w[j]<=4.2 for m in I if w[m]>4.5]
   if optical:pairs.extend((j,m)for j in [0,1]for m in I if .72<=w[m]<=1.1)
   j,m=np.array([(j,m)for j,m in pairs if x[j].max()<x[m].min()]).T
   for idx,T in enumerate(grid,1):
    d0=V[idx]
    Q=d0[j,:-1]/d0[m,1:]
    hi=Q*h[m,None]+Amax[None,:]*np.maximum(0,star[j,:-1]-Q*star[m,1:])
    b=hi/l[j,None];best=b.min(0).argmax()
    p=b[:,best].argmin()
    bindI=I[limit[:,best].argmin()]
    bound=b[p,best]
    rows.append(dict(season=label,optical=int(optical),n=len(I),first=t[I].min(),last=t[I].max(),pairs=len(j),cap=T,Amax=Amax.max(),Tmax=Tmax,bound=bound,E=e[best],anchor=bindI,j=j[p],m=m[p]))
    if bound<1:continue
    # Direct constrained fit. A failed optimizer is never an exclusion.
    D=stack[idx]
    def spec(x):
     E,s,y=x
     return ((s*S+y*D)*np.exp(-k*E)).sum(1)
    def residual(x):
     y=spec(x)
     a=np.r_[np.log(l[I]/y[I]),np.log(y[I]/h[I])]
     if optical:a=np.r_[a,abs(ztf(o,y[:2])-mag0)-.1]
     return a
    def optimize(x):
     q=minimize(lambda z:z[-1],np.r_[x,max(residual(x))],method='SLSQP',constraints={'type':'ineq','fun':lambda v:v[-1]-residual(v[:-1])},bounds=[(0,.35),(0.,60.),(0.,100.),(-1,1)],options={'ftol':1.e-10})
     return q.x[:-1]
    z=min([optimize([u,30,30])for u in [.01,.1,.3]],key=lambda y:max(residual(y)))
    y=spec(z);gap=max(residual(z))
    if gap<0:assert z[1]<=Amax.max()
    witness.append(dict(season=label,optical=int(optical),T=T,E=z[0],A=z[1],C=z[2],worst_factor=max(max(l[I]/y[I]),max(y[I]/h[I]))*1.25,mag=max(abs(ztf(o,y[:2])-mag0))if optical else '',passes=int(gap<=0)))
 save('seasons.csv',rows);save('switness.csv',witness)
if __name__=='__main__':run()
