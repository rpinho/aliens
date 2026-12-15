from compare import *
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
o=read('measure.csv')[0];tm=float(o['t']);observed=float(o['raw_zp']);co=float(o['c']);assert o['method']=='psf'and o['band']=='zi'
def cases(name):
 d=inputs(True)[ID]
 if name=='epsf':d=profile(d)
 a=read('candidate.csv');rows=[]
 for u,v in zip(a[::2],a[1::2]):
  assert abs(float(u['mjd'])-float(v['mjd']))*86400<1
  t=float(u['mjd'])
  rows.append([float(u['wavelength']),float(v['wavelength']),0,0,0,0,1 if t<61000 else 3,t,0,float(u[name]),float(v[name])])
 d[2]=np.vstack([d[2],rows])
 x,w,f,p=samples(d)
 assert len(x)==62
 for label,mask in [('single',abs(x-61260.79611)<1e-5),('summer26',x>=61200),('both',(x<61000)|(x>=61200))]:
  assert not np.any((x[mask]>=61000)&(x[mask]<61200))
  yield label,x[mask],w[mask],f[mask]
grid=np.arange(601)*.005
@lru_cache
def curves(name):
 a=Table.read('pass/'+name+'.xml',format='votable')
 w=np.asarray(a['Wavelength'])*1e-4
 b=np.asarray(a['Transmission'])/w*np.gradient(w)
 b[[0,-1]]*=.5
 assert b.min()>=0
 b/=b.sum();k=ext(w)
 v=bb(w,temps[:,None])*b
 z=np.stack([-2.5*np.log10((v@np.exp(-q[:,None]*grid))/3.631e6) for q in k],axis=1)
 err=(2.5/np.log(10))*(np.ptp(k[:,b>0],axis=1)**2/4)*.005**2/8
 return z,err
@lru_cache
def curve(c):
 a,h=curves('i');b,u=curves('r')
 return (1+c)*a-c*b,(1+c)*h+c*u
K=2.5/np.log(10)
def analytic(x,w,f,fac,c,cap):
 T,R,h=bounds(w,f,fac)
 z,err=curve(c);n=len(T);k=ext(w.ravel())[R].reshape(n,len(x),2)
 y=np.log(f)-np.log(bb(w,temps[T,None,None]))
 dt=abs(x-tm)*cap
 slope=np.min(np.diff(z[T,R],axis=1)/.005,axis=1)-8*err[R]/.005
 assert np.min(slope)>0
 i=np.argmin(abs(x-61260.79611))
 assert np.all(slope>K*k[:,i,0])
 lo,hi=h['ebv']
 e0=np.clip(dt[i],lo[:,i],hi[:,i])
 s=np.min(y[:,i]+k[:,i]*e0[:,None],axis=1)+np.log(fac)+dt[i]
 e=np.maximum(0,e0-dt[i]);pos=e/.005; j=np.minimum(599,pos.astype(int))
 val=z[T,R,j]+(pos-j)*(z[T,R,j+1]-z[T,R,j])-K*s-err[R]
 return val,T,R
def main():
 out=[]
 for name in ['aperture','epsf']:
  for sample,x,w,f in cases(name):
   for fac in [1.25,1.30]:
    for c in [co,0.]:
     v,t,r=analytic(x,w,f,fac,c,.25)
     i=np.argmin(v)
     out.append(dict(method=name,sample=sample,n=len(x),fac=fac,c=c,shapes=len(t),magmin=v[i],flux_over_bound=10**(.4*(v[i]-observed)),T=temps[t[i]],rv=rv[r[i]]))
 write('analytic.csv',out)
if __name__=='__main__':main()
