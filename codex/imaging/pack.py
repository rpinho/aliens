"""Extract 31-pixel square image, inverse variance and all-source model stamps."""
from acquire import *
import fitsio,numpy as np
from scipy.spatial import cKDTree
def writer(fn,rows):
 with open(fn,'w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def run(dr):
 out={};metadata=[];nn=[];freq=[]
 for t in targets:
  b=t['brick'];l=t['line'];p=Path(f'../raw/dr{dr}')
  x=fitsio.read(p/f'tractor-{b}.fits',lower=True);n=len(x)
  j=np.argmin(np.hypot(x['ra']-float(t['ra']),x['dec']-float(t['dec'])))
  xy=np.c_[x['bx'],x['by']].astype(float)
  d=np.linalg.norm(xy-xy[j],axis=1)*.262
  assert np.linalg.norm(xy[j]-xy[j])==0 and d[j]==0
  allradius,ix=cKDTree(xy).query(xy,k=2)
  sep=allradius[:,1]*.262
  ok=(x['type']=='PSF')&(x['maskbits']==0)&(x['flux_r']<=x['flux_r'][j]*4)&(x['flux_r']>=x['flux_r'][j]/4)&(xy.min(axis=1)>=20)&(xy.max(axis=1)<3580)
  if l!='7847.2':ok&=x['ref_id']>0
  ok[j]=False
  for g in 'grz':ok&=(x['nobs_'+g]>0)&(x['flux_'+g]>0)&(x['flux_ivar_'+g]>0)
  freq.append(dict(line=l,dr=dr,n=sum(ok),n_close=sum(ok&(sep<=sep[j])),n_close_extended=sum(ok&(sep<=sep[j])&np.isin(x['type'][ix[:,1]],['REX','EXP','SER','DEV'])),separation=sep[j],n_isolated=sum(ok&(sep>4))))
  rank=np.abs(np.log(np.maximum(1e-6,x['flux_r'])/x['flux_r'][j]))+.7*(d/900)
  keep=np.where(ok&(sep>4))[0]
  keep=keep[np.argsort(rank[keep])[:48]]
  sel=np.r_[j,keep];cent=np.rint(xy[sel]).astype(int)
  for a,i in enumerate(sel):
   metadata.append(dict(line=l,row=a,dr=dr,object=int(x['objid'][i]),x=xy[i,0]-cent[a,0],y=xy[i,1]-cent[a,1],sep=sep[i],distance=d[i],g=x['flux_g'][i],r=x['flux_r'][i],z=x['flux_z'][i],mask=x['maskbits'][i]))
  for i in np.argsort(d)[:4]:
   q=x[i]
   nn.append(dict(line=l,dr=dr,brick=b,obj=q['objid'],kind=q['type'],ra=q['ra'],dec=q['dec'],east=(xy[j,0]-xy[i,0])*.262,north=(xy[i,1]-xy[j,1])*.262,sep=d[i],radius=q['shape_r'],e1=q['shape_e1'],e2=q['shape_e2'],maskbits=q['maskbits'],fitbits=q['fitbits'] if dr==10 else '',delta_chi2=max(q['dchisq'][1:])-q['dchisq'][0],**{k+'_'+a:q[k+'_'+a] if k+'_'+a in x.dtype.names else '' for k in ('flux','flux_ivar','fiberflux','fibertotflux','psfsize') for a in 'griz'}))
  for band in ('griz' if dr==10 and l!='7847.2' else 'grz'):
   for k in ['image','model','invvar']:
    path=p/f'legacysurvey-{b}-{k}-{band}.fits.fz'
    with fitsio.FITS(path) as h:
     hd=h[1].read_header()
     assert abs(hd['CD1_1']*3600+.262)<1e-6 and abs(hd['CD2_2']*3600-.262)<1e-6
     m=h[1].read()
     out[l+band+k]=np.stack([m[cy-15:cy+16,cx-15:cx+16] for cx,cy in cent]).astype('f4')
  print(dr,l,len(sel),flush=True)
 writer(f'sources{dr}.csv',nn);writer(f'sample{dr}.csv',metadata);writer(f'frequency{dr}.csv',freq)
 np.savez_compressed(f'stamps{dr}.npz',**out)
if __name__=='__main__':
 for dr in [10,9]:run(dr)
