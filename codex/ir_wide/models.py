from astropy.io import fits
import numpy as np
from scipy.optimize import linprog
import hashlib,csv,json
assert hashlib.sha256(open('vega.fits','rb').read()).hexdigest()=='60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa'
vega=fits.getdata('vega.fits')
def color(T,alt=False):
 out=[]
 for k in range(1,5):
  w,r,_=np.loadtxt(f'W{k}.txt').T
  assert np.all(np.diff(w)>0) and (k<3 or np.diff(w).max()>.04)
  v=np.interp(w*1e4,vega['WAVELENGTH'],vega['FLUX'])
  def integrate(z):
   if not alt:return np.trapezoid(z*w*r,x=w,axis=-1)
   return np.sum(z*w*r*np.r_[np.diff(w)[0],w[2:]-w[:-2],np.diff(w)[-1]]*.5,axis=-1)
  flux=w**-5/np.expm1(14387.76877/w/np.asarray(T)[:,None])
  out.append(integrate(flux)/integrate(v))
 v=np.array(out).T
 return v[:,1:]/v[:,0,None]
def interval(s,c,y,tol):
 scale=10**(tol*.4)
 assert np.all(c>s)
 low=np.maximum(0,((y/scale-s)/(c-s)).max(axis=-1))
 high=np.minimum(1,((y*scale-s)/(c-s)).min(axis=-1))
 return low,high
def checks():
 rng=np.random.default_rng(8469)
 s=color(np.arange(4000,5001,50));c=color(np.arange(200,2201,5))
 assert abs(color(np.arange(200,2201,5),True)/c-1).max()<1.e-12
 x=s[rng.integers(0,len(s),4096)]
 z=c[rng.integers(0,len(c),4096)]
 f=rng.uniform(.1,.9,len(x))
 y=x+(z-x)*f[:,None]
 def test(y):
  a,b=interval(x,z,y,.01)
  return a<=b
 assert test(y).all()
 u=y.copy();u[:,0]=x[:,0]*.6
 assert not test(u).any()
 v=y.copy();v[:,2]=rng.permutation(y[:,2])
 assert test(v).sum()<200
 for target in [y,v,u]:
  for i in range(32):
   d=(z[i]-x[i])[:,None]
   sf=10**.004
   l=linprog([0.],A_ub=np.r_[d,-d],b_ub=np.r_[sf*target[i]-x[i],x[i]-target[i]/sf],bounds=[(0.,1.)])
   assert l.success==test(target)[i]
 print('planted, excluded, scrambled accepted',*[test(i).sum() for i in [y,u,v]])
def best(s,c,y):
 left=0;right=4
 for _ in range(28):
  m=(right+left)/2
  a,b=interval(s,c,y,m)
  if (a<=b).any():right=m
  else:left=m
 a,b=interval(s,c,y,right)
 i,j=np.argwhere(a<=b)[0]
 return right,i,j,a[i,j]
def main():
 checks()
 star=np.arange(4000,5001,25);cool=np.arange(100,2201,2)
 s=color(star)[:,None,:];c=color(cool)[None,:,:]
 assert np.all(c>s)
 meta=json.load(open('prior.json'))['ir']
 m=np.array([meta[f'w{i}mpro']for i in [1,2,3,4]])
 assert meta['ph_qual']=='AAAA'
 with open('sensitivity.csv','w')as file:
  o=csv.writer(file);o.writerow('offset3 offset4 min_max_mag star extra weight1 n01 n02'.split())
  for d3 in [0,.05,-.05]:
   for d4 in [0,.1,-.1]:
    y=10**(-.4*(m[1:]-m[0]+[0,d3,d4]))
    err,i,j,f=best(s,c,y)
    count=[]
    for t in [.1,.2]:
     a,b=interval(s,c,y,t);count.append(int((a<=b).sum()))
    print(d3,d4,round(err,4),star[i],cool[j],count)
    o.writerow([d3,d4,round(err,7),star[i],cool[j],round(f,8),*count])
 y=10**(-.4*(m[1:]-m[0]))
 with open('pairs.csv','w')as file:
  o=csv.writer(file);o.writerow('star warm cool W1_warm W1_cool max_error'.split())
  for t1 in [500,650,800,950,1100,1300,1500]:
   for t2 in [150,200,250,300,350,400]:
    x,a,b=color([4500,t1,t2])
    d=np.array([a-x,b-x]).T/y[:,None]
    w=np.linalg.lstsq(d,1-x/y,rcond=None)[0]
    if min(w)>=0 and sum(w)<=1:
     err=max(abs(2.5*np.log10(d@w+x/y)))
     o.writerow([4500,t1,t2,*np.round(w,12),round(err,7)])
if __name__=='__main__':main()
