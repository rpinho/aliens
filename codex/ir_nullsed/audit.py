"""Secondary native passband quadrature and F_lambda interpolation, after the frozen tests."""
from models import *
from binary import sequence
from statistics import median
def native():
    assert permitted('single')
    star=observations(True)[ID]
    m=match(ID,'twomass')
    optical=np.array([float(G[ID]['bp_rp']),float(m['j_m'])-float(m['k_m'])])
    vega=fits.getdata('raw/vega.fits',1)
    raw=[];waves=[]
    for p in sorted(Path('raw').glob('ck*.fits')):
        z=fits.getdata(p,1);w=z['WAVELENGTH'].astype(float)/10000
        for g in ['g20','g35','g45','g50']:
            if np.any(np.interp(W,w,z[g])<=0):continue
            raw.append(z[g].astype(float));waves.append(w)
    def flux(w,screen):
        return np.array([np.interp(w,u,v)for u,v in zip(waves,raw)])@screen.T
    def transmission(w):
        return 10**(-.4*factors(w,True).reshape(-1,len(w)))
    mags={}
    for b in ['Gbp','Grp','J','Ks']:
        profile=Table.read('raw/'+b+'.xml',format='votable')
        wave=np.array(profile['Wavelength'])*1e-4
        response=np.array(profile['Transmission'])*wave
        # Trapezoidal quadrature, including half-interval endpoint weights
        delta=np.diff(wave);weights=.5*(np.r_[0,delta]+np.r_[delta,0])*response
        ref=np.interp(wave,vega['WAVELENGTH']*1e-4,vega['FLUX'])@weights
        mags[b]=-2.5*np.log10(flux(wave,transmission(wave)*weights)/ref)
    anchors=np.stack((mags['Gbp']-mags['Grp'],mags['J']-mags['Ks']),axis=-1)
    err=abs(anchors-optical).max(axis=-1)
    rv,eb=np.broadcast_arrays(RV[:,None],E[None,:])
    eb=np.broadcast_to(eb.ravel(),err.shape)
    obs=[];grid=[]
    for d in [3,4,5,6]:
        a=star[d];w=a[:,0]
        obs.append(median(a[:,1]/bb(w,4500)))
        flux0=np.array([np.interp(w,u,v)for u,v in zip(waves,raw)])*w**2/bb(w,4500)
        val=np.median(flux0[:,None,:]*transmission(w)[None,:,:],axis=2)
        grid.append(val)
    obs=np.array(obs[1:])/obs[0]
    pred=np.stack(grid[1:],axis=-1)/grid[0][:,:,None]
    metric=np.maximum(obs/pred,pred/obs).max(axis=-1)
    out=[]
    for key,mask in [('anchors',(eb<=.35001)&(err<=.25)),('extended',err<=.25),('relaxed',err<=.50),('unrestricted',np.ones_like(err,bool))]:
        allow=mask&(metric<=1.25)
        out.append([key,mask.sum(),*(obs/pred[mask].max(axis=0)),metric[mask].min(),allow.sum(),eb[allow].min() if allow.any() else np.nan,err[allow].min() if allow.any() else np.nan])
    assert min(out[0][3:5])>1.25
    write('secondary.csv','scenario n over4 over5 over6 best_factor within_1p25 min_E_compatible min_anchor_error_compatible',out)
def paircheck():
    assert permitted('binary')
    v=sequence();r=rows('holdout_binary.csv')[0];abs_K=float(r['M_Ks'])
    K=v[:,0];M=K-v[:,1]-v[:,2]
    # Independent magnitude addition relative to a primary
    Ak,Aw=factors([2.159,4.60]).reshape(-1,2).T
    best=-np.inf
    for i in range(len(v)):
        for j in range(i,len(v)+1):
            k=K[i] if j==len(v) else K[i]-2.5*np.log10(1+10**(-.4*(K[j]-K[i])))
            w=M[i] if j==len(v) else M[i]-2.5*np.log10(1+10**(-.4*(M[j]-M[i])))
            sel=abs(k+Ak-abs_K)<=.60
            if np.any(sel):best=max(best,max((k-w+Ak-Aw)[sel]))
    assert abs(best-float(r['max_color']))<1e-8
if __name__=='__main__':native();paircheck()
