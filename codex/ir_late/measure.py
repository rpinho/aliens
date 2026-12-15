"""Band-2 image cutouts and decoupled, free two-axis position measurements."""
import csv,hashlib,json,warnings,sys
from pathlib import Path
import numpy as np
from astropy.wcs import WCS,FITSFixedWarning
from astropy.io import fits
warnings.filterwarnings('ignore',category=FITSFixedWarning,message='RADECSYS.*')
ID='5628404318169472'
G={r['source_id']:r for r in csv.DictReader(open('gaia.csv'))}
def col(ids,key):return np.array([float(G[i][key]) for i in ids])
def pos(ids):return np.stack([col(ids,i) for i in ('ra','dec')],axis=-1)
def pm(ids):return np.stack([col(ids,i) for i in ('pmra','pmdec')],axis=-1)
def unit(v):return v/np.linalg.norm(v)
MOTION=pm([ID])[0]
AX=unit(MOTION);CROSS=np.array([-AX[1],AX[0]])
YEAR=365.25;REF=57388.5
def authorized():
    # Always recompute the gates before opening the target series.
    from gates import checks
    summary=checks()
    if not any(summary.values()):raise RuntimeError('control gates closed')
    return summary
def cut(folder,target=False,validation=None):
    if target:authorized() if validation is None else validation.check_target()
    ids=[ID] if target else ([k for k in G if k!=ID] if validation is None else validation.selected)
    if not target:assert ID not in ids
    ref=pos(ids);rec=[];patches=[];headers=[]
    catalog=json.loads(Path('images.json').read_text())
    for i,r in enumerate(catalog):
        p=folder/r['file']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
        data,h=fits.getdata(p,header=True)
        assert int(h['BAND'])==2
        w=WCS(h,naxis=2)
        pix=np.rint(w.all_world2pix(ref,0)).astype(int)
        headers.append(h.tostring())
        for j,(x,y) in enumerate(pix):
            if min(x,y,data.shape[1]-1-x,data.shape[0]-1-y)<5:continue
            rec.append((i,j,x,y));patches.append(data[y-5:y+6,x-5:x+6])
    where='target' if target else ('controls' if validation is None else 'validation')
    np.savez_compressed(where+'.npz',ids=np.array(ids),records=np.array(rec),patches=np.array(patches,dtype='f4'),headers=np.array(headers,dtype='S'))
    print(where,'stamps',len(rec))
Y,X=np.mgrid[-5:6,-5:6];R=X**2+Y**2
core=R<=16
def measurements(stamps):
    im=stamps.astype(float)
    ring=im[:,R>=20]
    sky=np.nanmedian(ring,axis=1)
    noise=np.nanmedian(abs(ring-sky[:,None]),axis=1)*1.4826
    valid=np.isfinite(im[:,core])
    good=(valid.sum(1)>=39)&np.isfinite(im[:,4:7,4:7]).all(axis=(1,2))&(np.isfinite(ring).sum(1)>12)&(noise>0)
    amp=np.max(im[:,R<=2],axis=1)-sky
    snr=amp/np.maximum(noise,1e-7)
    good&=snr>=10
    z=(im[:,core]-sky[:,None])/np.where(good,amp,1)[:,None]
    z[~good]=0
    z[~valid]=0
    x=X[core].astype(float);y=Y[core].astype(float)
    # Independent first-moment estimator. The aperture stays fixed on the stamp.
    mx=np.zeros(len(z));my=mx.copy()
    for _ in range(20):
        w=z*np.exp(-((x-mx[:,None])**2+(y-my[:,None])**2)/(2*1.15**2))
        den=np.maximum(w.sum(1),1e-8)
        mx=np.clip((w*x).sum(1)/den,-3,3)
        my=np.clip((w*y).sum(1)/den,-3,3)
    # Five-parameter least squares in detector pixels, unweighted intensity.
    par=np.tile([1.,0.,0.,1.,0.],(len(z),1))
    for _ in range(12):
        a,q,u,s,b=[par[:,i,None] for i in range(5)]
        xx=x-q;yy=y-u;rr=xx**2+yy**2
        v=np.exp(-rr/(2*s*s));f=a*v;h=f/(s*s)
        jac=np.stack((v,h*xx,h*yy,h*rr/s,np.ones_like(v)),axis=-1)
        jac*=valid[...,None]
        jt=jac.swapaxes(-2,-1)
        step=np.linalg.solve(jt@jac+np.eye(5)*1e-9,jt@(z-f-b)[...,None])[...,0]
        par+=np.clip(step,-.55,.55)
        par[:,3]=np.clip(par[:,3],.35,2.5)
    gauss=par[:,1:3].copy();mom=np.column_stack((mx,my))
    gauss[~(good&(par[:,3]>=.65)&(par[:,3]<=1.55)&(par[:,0]>0)&(np.linalg.norm(gauss,axis=1)<=1.5))]=np.nan
    mom[~(good&(np.linalg.norm(mom,axis=1)<=1.5))]=np.nan
    return gauss,mom,par[:,3],snr
def reduce(target=False,validation=None):
    if target:authorized() if validation is None else validation.check_target()
    tag='target' if target else ('controls' if validation is None else 'validation')
    data=np.load(tag+'.npz',allow_pickle=False)
    frames=json.loads(Path('images.json').read_text())
    ids=data['ids']
    if target:assert list(ids)==[ID]
    else:assert ID not in ids
    if validation is not None and not target:assert list(ids)==validation.selected
    patches=data['patches'];records=data['records'];headers=data['headers']
    ref=pos(ids);dpm=pm(ids)
    table=[]
    for i,row in enumerate(frames):
        active=records[:,0]==i
        if not active.any():continue
        _,k,x,y=records[active].T
        h=fits.Header.fromstring(headers[i].decode('ascii'))
        w=WCS(h,naxis=2)
        g,m,width,snr=measurements(patches[active])
        for name,offset in zip(['gauss','moment'],[g,m]):
            if target and validation is not None and not validation.passed[name]:continue
            absolute=w.all_pix2world(np.column_stack((x,y))+offset,0)
            xy=(absolute-ref[k])*3.6e6
            xy[:,0]*=np.cos(np.deg2rad(ref[k,1]))
            for j,l in enumerate(k):
                if not np.isfinite(xy[j]).all():continue
                table.append([ids[l],name,i,row['mjd'],row['date'],int(np.sign(h['CD1_1'])),*xy[j],width[j],snr[j]])
    write(tag+'.csv','source method frame mjd visit orient east north sigma peak_snr',table)
def write(name,header,rows):
    with open(name,'w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split())
        for row in rows:w.writerow([f'{v:.12g}' if isinstance(v,(float,np.floating)) else v for v in row])
if __name__=='__main__':
    if sys.argv[1] not in ['controls','target']:raise ValueError('select controls or target')
    target=sys.argv[1]=='target'
    if len(sys.argv)>2:cut(Path(sys.argv[2]),target)
    reduce(target)
