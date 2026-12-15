from pathlib import Path
import csv,hashlib,json,sys
import numpy as np
from astropy import log
from astropy.io import fits
from astropy.wcs import WCS
log.setLevel('ERROR')
ID='5628404318169472'
G={r['source_id']:r for p in ['validation_gaia.csv','target_reference.csv'] for r in csv.DictReader(open("../"+p))}
def pair(ids,fields):
    return np.array([[float(G[k][c]) for c in fields] for k in ids])
def positions(ids):return pair(ids,['ra','dec'])
def speed(ids):return pair(ids,['pmra','pmdec'])/1000
PM=speed([ID])[0];S=np.linalg.norm(PM);U=PM/S;V=np.array([-U[1],U[0]])
def select():
    keys=list(G);sky=positions(keys)
    good=[]
    for j,k in enumerate(keys):
        p=sky[j];fac=3600*np.array([np.cos(np.deg2rad(p[1])),1])
        if k!=ID and np.linalg.norm((p-[43.548375,5.88245])*fac)<=.35*3600:continue
        if not 8<=float(G[k]['phot_g_mean_mag'])<=16 or np.linalg.norm(speed([k]))>.2:continue
        if np.sum(np.linalg.norm((sky-p)*fac,axis=1)<=20)>1:continue
        good.append(k)
    assert ID in good
    return sorted(set(good)-{ID})
REF=select()
assert not set(REF).intersection(np.load('../field.npz')['keys'])
def write(path,h,values):
    with open(path,'w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(h.split())
        for r in values:w.writerow([f'{a:.10g}' if isinstance(a,(float,np.floating)) else a for a in r])
def cut(root,target,enabled):
    if target and not enabled:raise RuntimeError('holdout closed')
    keys=[ID] if target else REF
    if not target:assert ID not in keys
    xy=positions(keys);catalog=json.loads(Path('files.json').read_text())
    meta=[];stamps=[];flags=[];errors=[];psf=[];header=[];logdata=[]
    dedup={}
    for i,r in enumerate(catalog):
        path=root/r['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
        with fits.open(path) as h:
            hh=h['IMAGE'].header
            assert hh['DETECTOR']==6 and hh['BUNIT'].strip()=='MJy / sr'
            header.append(hh.tostring())
            if not (hh.get('L2DQAFLG')=='Pass' and hh.get('L1DQAFLG')=='Pass' and hh.get('ASTRONETSOLVED')):continue
            w=WCS(hh,key=' ');bw=WCS(hh,fobj=h,key='W');active=WCS(hh,fobj=h,key='A')
            pix=w.all_world2pix(xy,0)
            ps=np.rint(pix).astype(int)
            loc=active.wcs_pix2world(pix,0)
            lam=bw.wcs_pix2world(pix,0)
            im=h['IMAGE'].data;fl=h['FLAGS'].data;sig=h['VARIANCE'].data
            psfgrid=h['EPSF'].data
            assert h['EPSF'].header['OVSMPX']==h['EPSF'].header['OVSMPY']==5
            bins=np.stack((psfgrid['XCENTER'],psfgrid['YCENTER']),axis=1)
            meta0=len(meta)
            for j,(x,y) in enumerate(ps):
                if min(x,y,im.shape[1]-1-x,im.shape[0]-1-y)<4:continue
                wavelength=lam[j,0]
                if not np.isfinite(wavelength) or not 4.37<wavelength<5.07:continue
                sub=np.s_[y-4:y+5,x-4:x+5]
                kk=np.argmin(np.sum((bins-loc[j])**2,axis=1))
                eps=psfgrid[kk]['EPSF'].astype('f4')
                assert eps.shape==(33,33) and abs(eps.sum()-1)<.001
                sha=hashlib.sha256(eps.tobytes()).hexdigest()
                if sha not in dedup:dedup[sha]=len(psf);psf.append(eps.copy())
                width=hh['PSF_FWHM']/6.15/2.354820045
                meta.append([i,j,x,y,wavelength,dedup[sha],width,hh['MJD-AVG']])
                stamps.append(im[sub].copy());flags.append(fl[sub].copy());errors.append(sig[sub].copy())
            logdata.append([i,r['release'],r['obs_id'],r['mjd'],len(meta)-meta0])
    tag='object' if target else 'field'
    np.savez_compressed(tag+'.npz',keys=np.array(keys),meta=np.array(meta),stamps=np.array(stamps),flags=np.array(flags),errors=np.array(errors),psf=np.array(psf),header=np.array(header,dtype='S'))
    write(tag+'_coverage.csv','frame release obs_id mjd stamps',logdata)
    print(tag,len(logdata),'images',len(meta),'stamps',len(psf),'local PSF models')
Y,X=np.mgrid[-4:5,-4:5]
ring=np.hypot(X,Y)>=3.5
x=X[2:7,2:7].ravel().astype(float)
y=Y[2:7,2:7].ravel().astype(float)
def quality(stamps,flags,var):
    good=np.isfinite(stamps)&np.isfinite(var)&(var>0)&((flags&~((1<<21)|(1<<12)))==0)
    bg=np.where(good[:,ring],stamps[:,ring],np.nan)
    present=np.isfinite(bg).any(axis=1)
    bg[~present,:]=0
    sky=np.nanmedian(bg,axis=1)
    mad=1.4826*np.nanmedian(abs(bg-sky[:,None]),axis=1)
    noise=np.maximum(mad,np.sqrt(np.nanmedian(np.where(present[:,None,None],np.where(good,var,np.nan),1),axis=(1,2))))
    peak=np.max(stamps[:,3:6,3:6],axis=(1,2))-sky
    ok=present&good[:,3:6,3:6].all(axis=(1,2))&(good[:,2:7,2:7].sum((1,2))>=20)&(peak>=8*noise)&(noise>0)
    return ok,good[:,2:7,2:7].reshape(len(ok),25),peak/noise,sky
def template(psfs,k,u,v):
    # Spatially nearest effective PSF, bilinearly interpolated in subpixel phase.
    # Return intensity per unit amplitude and derivatives in fitted x and y.
    xx=16+5*(x-u[:,None]);yy=16+5*(y-v[:,None])
    ix=np.clip(np.floor(xx).astype(int),0,31);iy=np.clip(np.floor(yy).astype(int),0,31)
    a=xx-ix;b=yy-iy
    z=k[:,None]
    A=psfs[z,iy,ix];B=psfs[z,iy,ix+1]
    C=psfs[z,iy+1,ix];D=psfs[z,iy+1,ix+1]
    mask=((xx>=0)&(xx<=32)&(yy>=0)&(yy<=32))*25.
    f=mask*((1-a)*(1-b)*A+a*(1-b)*B+(1-a)*b*C+a*b*D)
    fx=-5*mask*((1-b)*(B-A)+b*(D-C))
    fy=-5*mask*((1-a)*(C-A)+a*(D-B))
    return f,fx,fy
def fit(z,mask,psfs,k,width,mode):
    z=np.where(mask,z,0)
    # Independent initial guess from the brightest inner 3x3 pixel.
    center=np.where((abs(x)<=1)&(abs(y)<=1),z,-np.inf).argmax(1)
    u=x[center].copy();v=y[center].copy()
    amp=np.maximum(z.sum(1),z.max(1));sky=np.zeros(len(u))
    for _ in range(12):
        if mode=='epsf':f,dx,dy=template(psfs,k,u,v)
        else:
            q=x-u[:,None];r=y-v[:,None];w2=width[:,None]**2
            f=np.exp(-.5*(q*q+r*r)/w2)/(2*np.pi*w2)
            dx=f*q/w2;dy=f*r/w2
        # Use scaled derivative columns to keep the normal equations well-conditioned.
        design=np.stack([f,dx,dy,np.ones_like(f)],axis=2)*mask[:,:,None]
        jt=design.swapaxes(1,2)
        a,b,c,d=np.linalg.solve(jt@design+np.eye(4)*1e-10,jt@z[...,None])[...,0].T
        denom=np.maximum(a,.3*amp)
        denom=np.maximum(denom,1e-12)
        u=np.clip(u+np.clip(b/denom,-.4,.4),-1.6,1.6)
        v=np.clip(v+np.clip(c/denom,-.4,.4),-1.6,1.6)
    a[(np.hypot(u,v)>1.5)|(a<=0)]=np.nan
    return np.column_stack((u,v,a))
def measure(target,modes):
    if target and not modes:raise RuntimeError('closed')
    tag='object' if target else 'field'
    z=np.load(tag+'.npz',allow_pickle=False)
    ids=z['keys'];psf=z['psf'];header=z['header']
    assert list(ids)==([ID] if target else REF)
    ok,mask,snr,sky=quality(z['stamps'],z['flags'],z['errors'])
    stamps=z['stamps'][ok,2:7,2:7].reshape(ok.sum(),25).astype(float)-sky[ok,None]
    meta=z['meta'][ok];frames=meta[:,0].astype(int)
    keys=ids[meta[:,1].astype(int)]
    coord=positions(keys);vel=speed(keys)
    years=(meta[:,7]-57388.5)/365.25
    result=[]
    for mode in modes:
        fitted=fit(stamps,mask[ok],psf,meta[:,5].astype(int),meta[:,6],mode)
        xy=np.zeros((len(fitted),2))
        for i in sorted(set(frames)):
            select=frames==i
            w=WCS(fits.Header.fromstring(header[i].decode('ascii')))
            xy[select]=w.all_pix2world(meta[select,2:4]+fitted[select,:2],0)
        offset=(xy-coord)*3600;offset[:,0]*=np.cos(np.deg2rad(coord[:,1]));offset-=vel*years[:,None]
        for j,(k,m,xy,q) in enumerate(zip(keys,meta,offset,fitted)):
            if np.isfinite(q).all():result.append([mode,k,frames[j],m[7],m[4],*xy,q[2],snr[ok][j],*q[:2]])
    write(tag+'.csv','mode source frame mjd wavelength east north amplitude peak_snr dx dy',result)
