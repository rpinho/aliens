from zimages import *
from scipy.spatial import cKDTree
from astropy.io import fits
from astropy.wcs import WCS
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
def controls():
 v=read('validation_gaia.csv')
 v=[r for r in v if r['pmra']and r['pmdec']and r['bp_rp']]
 return [r for r in v if abs(float(r['phot_g_mean_mag'])-13.429815)<2 and abs(float(r['bp_rp'])-1.3538151)<.75]
def measure(c,rows,images):
 t=c['t']+15/86400
 path=folder/'opt'/c['name']
 assert hashlib.sha256(path.read_bytes()).hexdigest()==c['sha256']
 pos=np.array([[float(r['ra']),float(r['dec'])]for r in rows])
 scale=np.array([np.cos(np.deg2rad(5.88244)),1])*3600
 vel=np.array([[float(r['pmra']),float(r['pmdec'])]for r in rows])*.001
 xy=pos+vel*((t-57388.5)/365.25)/scale
 with fits.open(path)as f:
  h=f[0].header
  assert h['PCOLOR'].lower()=='r-i'
  a=f[1].data
  tree=cKDTree(np.stack([a['ra'],a['dec']],axis=1)*scale)
  sep,j=tree.query(xy*scale,k=2);q=a[j[:,0]]
  valid=(sep[:,0]<=1.5)&(sep[:,1]>1.5)&(q['flags']==0)&(q['flux']>0)&(q['snr']>=20)&(q['sigmag']<=.08)&(q['sigmag']>0)&(h['MAGZPRMS']<.10)
  mag=np.where(valid,q['mag'].astype(float)+h['MAGZP'],np.nan)
  aperture=np.full_like(mag,np.nan);peak=aperture.copy()
  if images:
   p=folder/c['name'].replace('psfcat','sciimg')
   assert hashlib.sha256(p.read_bytes()).hexdigest()==c['imsha']
   hi=fits.getheader(p);im=fits.getdata(p)
   assert abs(float(hi['OBSJD'])-2400000.5-c['t'])<1e-6
   cx,cy=WCS(hi).world_to_pixel_values(*xy.T)
   X,Y=np.rint(cx).astype(int),np.rint(cy).astype(int)
   idx=np.where(valid&(X>=14)&(X<im.shape[1]-14)&(Y>=14)&(Y<im.shape[0]-14))[0]
   y,x=np.mgrid[-14:15,-14:15]
   v=im[Y[idx,None,None]+y,X[idx,None,None]+x].astype(float)
   radius=np.hypot(X[idx,None,None]+x-cx[idx,None,None],Y[idx,None,None]+y-cy[idx,None,None])
   bg=np.nanmedian(np.where((radius>=9)&(radius<13),v,np.nan),axis=(1,2))
   flux=((v-bg[:,None,None])*np.clip(5.5-radius,0,1)).sum(axis=(1,2))
   peak[idx]=np.nanmax(np.where(radius<5,v,np.nan),axis=(1,2))/hi['SATURATE']
   aperture[idx]=np.where((peak[idx]<.9)&(flux>0),-2.5*np.log10(flux)+h['MAGZP'],np.nan)
  return mag,aperture,sep[:,0],q['sigmag'].copy(),peak,float(h['CLRCOEFF']),float(h['MAGZPRMS'])
def process(pts,images=False):
 a=[measure(c,pts,images)for c in catalogs]
 m,z,d,e,p,k,r=map(np.array,zip(*a))
 t=np.array([c['t']+15./86400 for c in catalogs]);band=np.array([c['band']for c in catalogs])
 output={}
 for b in ['zi']:
  j=np.where((band==b)&(np.floor(t)==61260))[0]
  assert len(j)==1
  j=j[0];bl=(band==b)&(np.floor(t)!=61260)
  for name,y in [('psf',m),('ap',z)]:
   if name=='ap'and not images:continue
   corrected=y[j]-np.nanmedian(y[bl],axis=0)
   corrected[np.isfinite(y[bl]).sum(0)<4]=np.nan
   output[name,b]=dict(value=corrected,mag=y[j],t=t[j],coeff=k[j],magzp_rms=r[j],err=e[j],sep=d[j],peak=p[j])
 return output
def gate(images):
 refs=controls();z=process(refs,images)
 valid=np.stack([np.isfinite(x['value'])for x in z.values()]).all(0)
 pts=np.where(valid)[0]
 u=np.random.default_rng(7519)
 rows=[]
 for key,rec in z.items():
  value=rec['value'][pts]
  train=value[::2];test=value[1::2]
  if len(train)<5 or len(test)<5:
   print(key,len(value),'insufficient')
   return False
  v=test-np.median(train)
  n=8192
  draw=u.choice(v,n);perm=u.choice(v,n)-u.choice(v,n)
  out=dict(method=key[0],band=key[1],controls=len(value),test=len(v),maxabs=np.max(abs(v)),threshold=.4,false=np.mean(abs(draw)>.4),fade=np.mean(draw+.8>.4),bright=np.mean(draw-.8<-.4),scramble=np.mean(abs(perm)>.4),center=np.median(train))
  rows.append(out)
 write('gates_'+str(int(images))+'.csv',rows)
 print(rows)
 return all(r['false']<.01 and min(r['fade'],r['bright'])>.9 and r['scramble']<.01 for r in rows)
if __name__=='__main__':
 print(gate(False))
 if len(list(folder.glob('*sciimg.fits')))==5:print(gate(True))
