from pathlib import Path
import csv
import numpy as np
from model import projection,design,inject,screen
p=Path('results');p.mkdir(exist_ok=True)
def table(name,header,rows):
    with (p/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split())
        for row in rows:w.writerow([f'{x:.8g}' if isinstance(x,float) else x for x in row])
with open('controls.csv') as f:rows=list(csv.DictReader(f))
assert len(rows)%17==0 and all(r['source']!='5628404318169472' for r in rows)
ids=np.array([r['source'] for r in rows]).reshape(-1,17)
assert np.all(ids==ids[:,:1]) and len(set(ids[:,0]))==len(ids)
ids=ids[:,0];n=len(ids)
def col(k):return np.array([float(r[k]) for r in rows]).reshape(n,17)
def bands(k):return np.stack([col(b+'_'+k) for b in ('w1','w2')],axis=-1)
mjd=bands('mjd')
assert np.max(np.abs(mjd[:,:,0]-mjd[:,:,1]))<=3
scan=bands('scan')
assert np.all(scan[:,:,0]==scan[:,:,1])
d=2*scan[:,:,1]-1
assert np.all(np.abs(d)==1)
t=(mjd[:,:,1]-mjd[:,:,1].mean(1,keepdims=True))/365.25
f=bands('flux')*[.309540,.171787]
c=np.stack([bands('east'),bands('north')],axis=-1)
pm=np.hypot(col('pmra'),col('pmdec'))[:,0]
mag=22.5-2.5*np.log10(np.median(bands('flux')[:,:,1],1))
M=projection(design(t,d))
assert np.max(np.abs(M@design(t,d)))<1e-9
def center(f,c):
    gf=f/np.median(f,axis=1,keepdims=True)
    gc=c-np.median(c,axis=1,keepdims=True)
    out=f.copy();pos=c.copy();refs=[]
    for b in range(2):
        for i in range(n):
            dates=mjd[i,:,b]
            for j,date in enumerate(dates):
                mask=(np.abs(mjd[:,:,b]-date)<=45)&(d==d[i,j])
                mask[i]=False
                # Ignore ambiguous references, one vote per source.
                mask &= (mask.sum(1,keepdims=True)==1)
                refs.append(mask.sum())
                assert refs[-1]>=20
                out[i,j,b]/=np.median(gf[:,:,b][mask])
                pos[i,j,b]-=np.median(gc[:,:,b,:][mask],axis=0)
    print('LOO refs min/median/max',*np.quantile(refs,[0,.5,1]))
    return out,pos
def unit(z):
    return z/np.maximum(1e-10,np.sqrt(np.sum(z*z,axis=-2,keepdims=True)))
def ranks(z):return np.argsort(np.argsort(z,axis=1),axis=1).astype(float)
def bias(F,C):
    coef=[];rank=[]
    for sign in (1,-1):
        flag=(d==sign)[...,None]
        k=flag.sum(axis=1)
        coef.append((unit(F*flag).swapaxes(-1,-2)@(C*flag))/np.sqrt(k[...,None]))
        # Rank within direction independently for each source, no ties expected.
        def scaled(a):
            z=ranks(np.where(flag,a,np.inf))
            return unit((z-(k[:,None,:]-1)/2)*flag)
        rank.append(scaled(F).swapaxes(-1,-2)@scaled(C))
    return np.stack(coef,1),np.stack(rank,1)
def combine(coef):
    return np.stack(((coef[...,0,:,:]+coef[...,1,:,:])/2,(coef[...,0,:,:]-coef[...,1,:,:])/2),axis=-3)
def permutations(F,C,coef):
    rng=np.random.default_rng(2927)
    s=combine(coef)
    obs=np.max(np.abs(np.median(s,axis=0)))
    perm=[];flips=[]
    # Map visits to a random index in the same scan direction.
    inverse=np.argsort(np.argsort(d,axis=1,kind='stable'),axis=1)
    for start in range(0,4999,50):
        m=min(50,4999-start)
        order=np.argsort(d[None,:,:]+rng.random((m,n,17)),axis=2)
        idx=np.take_along_axis(order,inverse[None,:,:],axis=2)
        ff=M[None]@np.take_along_axis(F[None],idx[...,None],axis=2)
        scores=[]
        for sign in (1,-1):
            mask=(d==sign)[...,None]
            scores.append((unit(ff*mask).swapaxes(-1,-2)@(C*mask))/np.sqrt(mask.sum(axis=1)[...,None]))
        v=combine(np.stack(scores,2))
        perm.extend(np.max(np.abs(np.median(v,axis=1)),axis=(1,2,3)))
        signs=rng.choice([-1,1],size=(m,n,1,1,1))
        flips.extend(np.max(np.abs(np.median(s*signs,axis=1)),axis=(1,2,3)))
    return [obs,(1+np.sum(perm>=obs))/5000,(1+np.sum(flips>=obs))/5000,np.quantile(perm,.95),np.quantile(flips,.95)]
def injection_grid(sig,cen):
    rng=np.random.default_rng(3631)
    boot=np.random.default_rng(3632).integers(n,size=(5000,n))
    summary=[]
    for case in ('co','shuffle','pair','0','0.5','1','1.25','2','shift','flip'):
        red,flag=inject(rng,*[np.repeat(x,100,axis=0) for x in (t,d,cen,sig)],case)
        total=red.reshape(n,100).sum(1);hits=flag.reshape(n,100).sum(1)
        rates=hits[boot].sum(1)/total[boot].sum(1)
        summary.append([case,n,100,total.sum(),hits.sum(),hits.sum()/total.sum(),*np.quantile(rates,[.025,.975]),np.median(hits/total)])
    table('overlay','case sources repeats red flags rate lo95 hi95 source_median',summary)
precision=[];fits=[];summary=[];fluxes=[];sources=[];globaltest=[]
groups={'all':np.ones(n,bool),'W2<10.5':mag<10.5,'10.5<=W2<11.5':(mag>=10.5)&(mag<11.5),'W2>=11.5':mag>=11.5,'pm>=80':pm>=80}
for label,fl,ce in [('raw',f,c),('corrected',*center(f,c))]:
    FF=M@fl;CC=M@ce.reshape(n,17,4)
    R=CC.reshape(n,17,2,2)
    sd=np.sqrt(np.sum(R**2,axis=(1,3))/(2*13))
    robust=np.median(np.abs(R)/np.sqrt(np.diagonal(M,axis1=1,axis2=2))[...,None,None],axis=(1,3))/.67448975
    offset=np.linalg.pinv(design(t,d))@ce.reshape(n,17,4)
    gap=2*np.linalg.norm(offset[:,2,:].reshape(n,2,2),axis=2)
    normalized=1.30*fl/np.median(fl[:,:,0],axis=1)[:,None,None]
    red,hit=screen(t,d,normalized,ce[:,:,1,:]/1000,sd[:,1]/1000)
    rms=np.sqrt(np.mean(FF**2,axis=1))/np.median(fl,axis=1)
    summary.append([label,n,red.sum(),hit.sum(),np.sum(pm>=80),np.sum(rms[:,1]>=.08)])
    for i in range(n):sources.append([label,ids[i],mag[i],pm[i],*sd[i],*robust[i],*gap[i],*rms[i],int(red[i]),int(hit[i])])
    for group,mask in groups.items():
        for b in range(2):
            if not mask.any():continue
            u=sd[mask,b]
            precision.append([label,group,b+1,len(u),*np.quantile(u,[.1,.5,.9]),np.median(robust[mask,b]),*[np.mean(u<=x) for x in [10,20,50]],np.median(gap[mask,b]),*np.quantile(rms[mask,b],[.5,.9])])
    coef,rank=bias(FF,CC)
    globaltest.append([label,*permutations(FF,CC,coef)])
    for kind,values in zip(['forward','reverse','even','odd'],[*np.moveaxis(coef,1,0),*np.moveaxis(combine(coef),1,0)]):
        for b in range(2):
            for a in range(2):
                v=values[:,b,2*a:2*a+2]
                rr=np.median(rank[:,int(kind=='reverse'),b,2*a:2*a+2],axis=0) if kind in ['forward','reverse'] else ['','']
                fits.append([label,kind,b+1,a+1,*np.median(v,0),*np.quantile(np.linalg.norm(v,axis=1),[.5,.95]),*rr])
    if label=='corrected':injection_grid(sd[:,1]/1000,R[:,:,1,:]/1000)
table('precision','mode group band n sd10 sd50 sd90 robust50 frac10 frac20 frac50 scan_gap50 rms_frac50 rms_frac90',precision)
table('bias','mode split flux_band centroid_band east_med north_med norm50 norm95 rank_east_med rank_north_med',fits)
table('global','mode max_abs_median p_shuffle p_flip q95_shuffle q95_flip',globaltest)
table('gate','mode n red flags motion80 w2_fractional_rms_ge08',summary)
table('sources','mode source mag2 pm sd1 sd2 mad1 mad2 gap1 gap2 rms1 rms2 red flag',sources)
