from phot import *
from functools import lru_cache
from scipy.spatial import cKDTree
def bb(w,t):
    return np.asarray(w,dtype=float)**(-3)/np.expm1(14387.76877/np.asarray(w)/t)
W,*law=np.loadtxt('g23.csv',delimiter=',').T
RV=np.array([2.3,3.1,4.,5.,5.6])
E=np.r_[np.arange(15)*.025,np.arange(4,31)*.1]
SCREEN=np.log(10)*.4*np.array(law)*RV[:,None]
MODE=['epsf','aperture']
def extra(w,t=800,factor=2.):
    return 1+factor*(bb(w,t)/bb(4.70,t))/(bb(w,4500)/bb(4.70,4500))
@lru_cache
def library(mode):
    spectra=[];temps=[]
    if mode=='epsf':
        for p in sorted(Path('raw').glob('ck*.fits')):
            z=fits.getdata(p,1)
            for g in ['g20','g35','g45','g50']:
                f=np.interp(W,z['WAVELENGTH'].astype(float)/10000,z[g])
                if f.min()<=0:continue
                spectra.append(f*W**2);temps.append(int(p.stem.split('_')[1]))
    else:
        for t in np.r_[np.arange(2000,8050,100),np.arange(8500,20500,500),25000,30000]:
            spectra.append(bb(W,t));temps.append(t)
    s=np.array(spectra)
    assert len(s)==(354 if mode=='epsf'else 87)
    return s,np.array(temps)
def model(mode,w):
    s,_=library(mode)
    def interp(z):
        j=np.searchsorted(W,w)-1
        t=(w-W[j])/(W[j+1]-W[j])
        return z[:,j]*(1-t)+z[:,j+1]*t
    return np.log(interp(s)),interp(SCREEN)
def components(mode,blue,red):
    b,extb=model(mode,blue);r,extr=model(mode,red)
    return r-b,(extb-extr)[:,None,:]*E[None,:,None]
def predictions(mode,blue,red):
    s,ext=components(mode,blue,red)
    return (s[:,None,None,:]+ext[None,:,:,:]).reshape(-1,len(red))
def evaluate(data,mode,injected=False,details=False):
    k=2 if mode=='epsf'else 3
    errors=[]
    for v in data:
        ratio=np.log(v[:,k])
        if injected:ratio+=np.log(extra(v[:,1])/extra(v[:,0]))
        values=predictions(mode,v[:,0],v[:,1])
        diff=ratio[None,:]-values
        errors.append(np.median(diff,axis=1,overwrite_input=True))
    allerr=np.array(errors).T
    def fit(q):
        j=abs(q).max(axis=1).argmin()
        return q[j]
    best=fit(allerr)
    if not details:return best
    trimmed=allerr.reshape(-1,len(E),3)[:,:15,:].reshape(-1,3)
    return best,fit(trimmed),abs(allerr).min(axis=0),int((abs(allerr).max(axis=1)<=np.log(1.25)).sum())
def synthetic(mode):
    rng=np.random.default_rng(38141);N=3000
    b=np.array([.92,1.34,1.90]);r=np.array([2.95,4.10,4.70])
    grid=predictions(mode,b,r)
    tree=cKDTree(grid)
    _,temps=library(mode)
    eligible=np.where((temps>=4000)&(temps<=5000))[0]
    s,ext=components(mode,b,r)
    chosen=rng.choice(eligible,size=N)
    rv=rng.integers(5,size=N);eb=rng.integers(15,size=N)
    noise=rng.normal(size=(N,3))*.04
    null=s[chosen]+ext[rv,eb]+noise
    varying=s[chosen]+noise
    for d in range(3):varying[:,d]+=ext[rv,rng.integers(0,24,size=N),d]
    out=[]
    def test(case,q):
        dist=tree.query(q,k=1,p=np.inf)[0]
        for j in range(4):
            np.testing.assert_allclose(dist[j],abs(grid-q[j]).max(axis=1).min(),atol=1e-12)
        out.append([mode,case,len(q),np.mean(dist>np.log(1.25)),np.exp(np.median(dist))])
    test('null',null);test('varying_screen',varying)
    for t in [450,600,800,1000,1200,1600]:
        for f in [.5,1.,2.]:
            test(f'extra_{t}_{f:.1f}',null+np.log(extra(r,t,f)/extra(b,t,f)))
    test('late_colour_bias',null+np.array([0.,0.,np.log(2.)]))
    return out
if __name__=='__main__':
    out=sum([synthetic(m)for m in MODE],[])
    write('synthetic.csv','method case n flagged median_factor',out)
