from certificate import *
from kernel import profile
def obs(kind='Cent',trim=3.):
 t,d,p,w,a,f=spectra()
 add=[q for q in read('inputs/summer.csv')if q['detector']=='3']
 assert len(add)==9
 convert=1.e9*(6.15/206264.806247)**2
 w=np.r_[w,[float(q['wavelength'])for q in add]]
 a=np.r_[a,[float(q['aperture'])*convert for q in add]]
 f=np.r_[f,[float(q['epsf'])*convert for q in add]]
 d=np.r_[d,np.full(len(add),3)]
 assert len(w)==165
 z=[q for q in read('inputs/measure.csv') if q['method']=='psf']
 Y=ztf_inverse(z)
 # Both coefficients are convex in the 2 measured pseudo-mags
 c=np.array([float(q['c'])for q in z]);M=np.eye(2)+c[:,None]*np.array([1.,-1.])/(1-c[0]+c[1])
 assert min(M.ravel())>0 and np.allclose(M.sum(1),1)
 l=np.r_[Y/10**.04,np.maximum(a,f)/1.25]
 h=np.r_[Y*10**.04,np.minimum(a,f)*1.25]
 bands=[]
 for j in ['g','r']:
  x,r=band(j);bands.append((x,r))
 for i,mu in zip(d,w):
  if kind=='mono':x=np.array([mu-1.e-8,mu+1.e-8]);r=np.ones_like(x)
  else:
   x,r,_,_=profile(int(i),mu,kind,truncate=trim)
  bands.append((x,r/x))
 width=max(len(x)for x,r in bands)
 x=np.zeros((len(bands),width)); weight=np.zeros_like(x)
 for i,(v,r) in enumerate(bands):
  z=r*.5*(np.r_[0,np.diff(v)]+np.r_[np.diff(v),0])
  weight[i,:len(v)]=z/z.sum()
  x[i]=np.pad(v,(0,width-len(v)),mode='edge')
 assert np.allclose(weight.sum(1),1.)
 return np.r_[.48,.62,w],l,h,x,weight,zobs()
def zobs():return [q for q in read('inputs/measure.csv') if q['method']=='psf']
def terms(x,weights,cap):
 star=weights*np.interp(x,aw,surface)*scale/A
 dust=weights*bb(x,cap)/bb(5000/cap,cap)
 k=np.interp(x,gx,gy)*.4*np.log(10)*3.1
 return star,dust,k
def proof(i,j,k,u,v,S,D):
 # X_i limits stellar weight and X_k limits cool flux. If j is shorter than k,
 # every cooler companion has ≤ the cap's j/k ratio at any given common screen.
 q=D[j]/D[k]
 return v[i]*np.maximum(0,S[j]-q*S[k])/S[i]+q*v[k]-u[j]
def con(seed=256):
 rng=np.random.default_rng(seed);n=8192
 x=np.sort(rng.uniform(.4,5,(3,n)),axis=0);hot=rng.uniform(3600,5100,n)
 cool=rng.uniform(450,1300,n)
 opacity=rng.uniform(.01,.1,n)
 S=bb(x,hot)*np.exp(-opacity/x)
 D=bb(x,cool)*np.exp(-opacity/x)
 X=np.array([bb(x,cool*rng.uniform(.5,1,n))*np.exp(-opacity/x)for _ in range(4)])
 y=S*rng.uniform(.5,2,n)+X.sum(0)*rng.uniform(1,200,n)
 delta=proof(0,1,2,y,y,S,D)
 assert delta.min()>-1.e-10
 trial=y.copy();trial[1]+=delta+0.1
 assert (proof(0,1,2,trial,trial,S,D)<0).all()
 y[1]=rng.permutation(y[1])
 print('scramble cuts',sum(proof(0,1,2,y,y,S,D)<0))
 # Saturation with a blue flux allowing the full actual star and no cool constraint at that band
 y=S+D;y[0]=S[0]
 assert np.max(abs(proof(0,1,2,y,y,S,D)))<1.e-8
if __name__=='__main__':con()
