from common import *
from astropy.io import fits
from astropy.table import Table
from functools import lru_cache
bands=['Gbp','Grp','J','H','Ks']
@lru_cache
def optics():
    vegan=fits.getdata('raw/vega.fits',1)
    veg=np.interp(W,vegan['WAVELENGTH']*1e-4,vegan['FLUX'])
    weights=[]
    for b in bands:
        w,t=np.array(Table.read('raw/'+b+'.xml',format='votable').as_array().tolist()).T
        trans=np.interp(W,w*1e-4,t,left=0.,right=0.)
        a=trans*W;weights.append(a/(veg@a))
    return np.array(weights)
@lru_cache
def library(mode):
    flux=[];params=[]
    if mode=='ck':
        for p in sorted(Path('raw').glob('ck*.fits')):
            code,temp=p.stem.split('_')
            z=fits.getdata(p,1)
            for g in ['g20','g35','g45','g50']:
                curve=np.interp(W,z['WAVELENGTH'].astype(float)/10000,z[g])
                if np.min(curve)<=0:continue
                flux.append(curve);params.append(p.stem+'_'+g)
    else:
        for t in np.r_[np.arange(2000,8050,100),np.arange(8500,20500,500),25000,30000]:
            flux.append(bb(W,t)/W**2);params.append(f'planck_{t}')
    spectra=np.array(flux)
    wt=optics()
    colors=np.empty((len(spectra),len(RV),len(E),2))
    for ir,r in enumerate(RV):
        dim=10**(-.4*law[ir][None,:]*r*E[:,None])
        f=[]
        for a in wt:
            keep=a>0;f.append(spectra[:,keep]@(a[keep]*dim[:,keep]).T)
        colors[:,ir,:,0]=-2.5*np.log10(f[0]/f[1])
        colors[:,ir,:,1]=-2.5*np.log10(f[2]/f[4])
    print(mode,len(params),'photospheres',colors.shape,flush=True)
    return spectra*W**2,colors,np.array(params)
def subset(mode,anchors,scenario):
    _,colors,_=library(mode)
    keep=np.ones(colors.shape[:3],bool)
    if scenario not in ['extended','unrestricted']:keep[:,:,15:]=False
    if scenario in ['anchors','extended']:keep &= (abs(colors-anchors)<=.25).all(axis=3)
    if scenario=='optical':keep &= abs(colors[:,:,:,0]-anchors[0])<=.25
    return np.where(keep)
def predictions(mode,idx,obs):
    s,_,_=library(mode);stars,ir,ie=idx
    values=[]
    for d in [3,4,5,6]:
        w=obs[d][:,0]
        i=np.searchsorted(W,w)-1
        f=(w-W[i])/(W[i+1]-W[i])
        raw=(s[:,i]*(1-f)+s[:,i+1]*f)/bb(w,4500)
        dim=factors(w,True)
        v=np.median(raw[stars]*10**(-.4*dim[ir,ie]),axis=1)
        values.append(v)
    v=np.array(values).T
    return v[:,1:]/v[:,:1]
def measured(obs,mode,inject=None):
    vals=[]
    for d in [3,4,5,6]:
        a=obs[d];w=a[:,0]
        f=a[:,1 if mode=='ck' else 2]/bb(w,4500)
        if inject:
            t,factor=inject
            if t==0:f=f*(factor if d==3 else 1.)
            else:f=f*(1+factor*(bb(w,t)/bb(4.7,t))/(bb(w,4500)/bb(4.7,4500)))
        vals.append(np.median(f))
    return np.array(vals[1:])/vals[0]
def positive(relative):
    return np.all(relative[...,1:]>1.25,axis=-1)
