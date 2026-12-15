from pair import inputs,ID
from input import *
from astropy.table import Table
from scipy.optimize import linprog
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
temps=np.r_[np.arange(2000,8050,100),np.arange(8500,20500,500),25000,30000]
rv=np.array([2.3,3.1,4.,5.,5.6])
wl,*laws=np.loadtxt('g23.csv',delimiter=',').T
coef=np.log(10)*.4*np.array(laws)*rv[:,None]
def bb(w,t):return np.asarray(w,dtype=float)**(-3)/np.expm1(14387.76877/np.asarray(w)/t)
def ext(w):return np.array([np.interp(w,wl,c)for c in coef])
p=Table.read('pass/g.xml',format='votable')
wave=np.array(p['Wavelength'])*1.e-4
weight=np.array(p['Transmission'])/wave*np.gradient(wave)
weight/=weight.sum()
kopt=ext(wave)
egrid=np.linspace(0.,3.,3001)
@lru_cache
def opt():
 B=bb(wave[None,:],temps[:,None])*weight
 return np.stack([np.log(B@np.exp(-k[:,None]*egrid)) for k in kopt],axis=1)
def optical(t,r,e,s):
 y=np.clip(e*1000,0,3000)
 i=np.minimum(y.astype(int),2999)
 a=opt()[t[:,None],r[:,None],i]
 b=opt()[t[:,None],r[:,None],i+1]
 return -2.5/np.log(10)*(s+a+(y-i)*(b-a)-np.log(3.631e6))
def samples(data):
 z=np.vstack(data);order=np.argsort(z[:,7]);t=z[order,7]
 assert np.all(np.diff(t)>0)
 flux=z[order,9:11]*1.e9*(6.15/206264.806247)**2
 w=z[order,:2]
 pair=np.repeat([1,2,3],list(map(len,data)))[order]
 return t,w,flux,pair
def bounds(w,f,factor):
 y=np.log(f)-np.log(bb(w[None,:,:],temps[:,None,None]))
 k=ext(w.ravel()).reshape(len(rv),len(w),2)
 assert np.all(kopt.min(1)>k.max(axis=(1,2)))and np.all(k[:,:,0]>k[:,:,1])
 d=k[:,None,:,0]-k[:,None,:,1]
 eta=y[None,:,:,1]-y[None,:,:,0]
 ep=np.log(factor)
 low=np.maximum(0,(eta-2*ep)/d)
 high=np.minimum(3,(eta+2*ep)/d)
 ok=low<=high+1e-10
 r,t=np.where(ok.all(2))
 e1=low[r,t];e2=high[r,t]
 s1=(y[t]+k[r]*e1[:,:,None]-ep).max(2)
 s2=(y[t]+k[r]*e2[:,:,None]+ep).min(2)
 bright=(y[t]+k[r]*e1[:,:,None]+ep).min(2)
 faint=(y[t]+k[r]*e2[:,:,None]-ep).max(2)
 g1=optical(t,r,e1,bright)
 g2=optical(t,r,e2,faint)
 for e,s in [(e1,s1),(e2,s2),(e1,bright),(e2,faint)]:
  assert np.all(np.abs(y[t]+k[r]*e[:,:,None]-s[:,:,None])<=ep+1e-8)
 return t,r,dict(g=(g1,g2),ebv=(e1,e2),lnscale=(s1,s2))
def solve(x,a,b):
 assert np.all(a<=b+1e-8)
 dist=abs(x[:,None]-x)
 d=dist.copy();np.fill_diagonal(d,np.inf)
 u=np.maximum(0,(a[:,:,None]-b[:,None,:])/d)
 sp=u.max((1,2));z=sp.argmin();i,j=np.unravel_index(np.argmax(u[z]),d.shape)
 v=(a[z][:,None]-sp[z]*dist).max(0)
 assert np.all(v<=b[z]+1e-8)and np.all(v>=a[z]-1e-8)
 assert (abs(np.diff(v))<=sp[z]*np.diff(x)+1e-8).all()
 return sp[z],z,i,j
def lp(x,a,b):
 n=len(x)
 A=np.diff(np.eye(n),axis=0)
 mat=np.c_[np.r_[A,-A],-np.tile(np.diff(x),2)]
 o=linprog(np.r_[np.zeros(n),1.],A_ub=mat,b_ub=np.zeros(2*n-2),bounds=list(zip(a,b))+[(0,None)],method='highs')
 assert o.success
 return o.fun
def run(args):
 name,data,factor,drop=args
 x,w,f,kind=samples(data);k=np.ones(len(x),bool)
 if drop<0:k=kind!=-drop
 if drop>0:k[drop-1]=False
 x=x[k];t,r,interval=bounds(w[k],f[k],factor)
 rows=[]
 for key,(a,b)in interval.items():
  row=dict(source=name,factor=factor,drop=drop,n=len(x),shapes=len(t),quantity=key)
  if len(t):
   speed,z,i,j=solve(x,a,b)
   row.update(rate=speed,temp=int(temps[t[z]]),rv=rv[r[z]],high=x[i],low=x[j],hours=abs(x[i]-x[j])*24)
  rows.append(row)
 return rows
def panel():
 target=inputs(True)[ID];field=inputs(False);opt()
 x,w,f,kind=samples(target)
 t,r,b=bounds(w,f,1.25)
 i,j=[np.argmin(abs(x-k))for k in [61069.66197,61070.74920]]
 assert len(t)==255 and abs((b['g'][0][:,i]-b['g'][1][:,j]).min()-.8090189643)<1e-5
 for a,d in b.values():
  v,z,_,_=solve(x,a,d);assert abs(v-lp(x,a[z],d[z]))<1e-6
 jobs=[(ID,target,h,0)for h in [1.15,1.2,1.25,1.3,1.35]]+[(ID,target,1.25,h)for h in list(range(-3,0))+list(range(1,54))]
 jobs+=[(name,arr,1.25,0)for name,arr in field.items()]
 with ThreadPoolExecutor(3)as pool:result=sum(pool.map(run,jobs),[])
 write('rates.csv',result)
 print('stars',len(field))
 for row in result[:15]:print(row['quantity'],row['factor'],row.get('rate'),row.get('hours'))
if __name__=='__main__':panel()
