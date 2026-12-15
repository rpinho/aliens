from common import *
import concurrent.futures
def measure(r):
 i=r['id'];p=base/f'{i}.fits.fz'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
 with fits.open(p)as f:
  h=f['SCI'].header
  assert h['INSTRUME']==r['INSTRUME']and h['FILTER']==r['FILTER']and h['DATE-OBS'][:19]==r['DATE_OBS'][:19]
  fields='EXPTIME AIRMASS L1FWHM WCSERR SATURATE LONGITUD LATITUDE HEIGHT PIXSCALE RDNOISE MOONFRAC MOONALT MOONDIST GAIN'.split()
  keys='exposure air seeing wcs saturation lon lat height pixelscale readnoise moonfrac moonalt moondist gain'.split()
  row=dict(id=i,camera=h['INSTRUME'],band=h['FILTER'],date=h['DATE-OBS'],**{k:h.get(hk,np.nan)for k,hk in zip(keys,fields)})
  Y=np.full((len(mag),10),np.nan)
  if h['WCSERR']!=0:return row,Y
  a=f['CAT'].data
  xy=np.stack([a['ra'],a['dec']],axis=1)
  d,j=cKDTree(xy*scale).query(pos*scale)
  use=d<=1.5
  for k,key in enumerate(['fluxaper6','flux','peak','flag','fluxerr6','fluxerr','background']):
   Y[use,k]=a[key][j[use]]
  Y[:,7]=d
  img=f['SCI'].data;bad=(f['BPM'].data!=0)|~np.isfinite(img)
  x0=np.rint(a['x'][j]-1).astype(int);y0=np.rint(a['y'][j]-1).astype(int)
  w=int(np.ceil(13/h['PIXSCALE']))+3
  use&=(x0>w)&(y0>w)&(x0<img.shape[1]-w)&(y0<img.shape[0]-w)
  idx=np.where(use)[0]
  y,x=np.mgrid[-w:w+1,-w:w+1]
  pix=(y+y0[idx,None,None],x+x0[idx,None,None])
  frame=img[pix].astype(float);m=bad[pix]
  rad=np.hypot(x,y)*h['PIXSCALE']
  sky=np.nanmedian(np.where((rad>9)&(rad<13)&~m,frame,np.nan),axis=(1,2))
  signal=np.where(m,0.,frame-sky[:,None,None])
  core=np.where(rad<3.5,signal,0)
  def centroid(x):return np.sum(core*x,axis=(1,2))/np.sum(core,axis=(1,2))
  dx=centroid(x);dy=centroid(y)
  dist=np.hypot(x-dx[:,None,None],y-dy[:,None,None])
  wt=np.clip(6/h['PIXSCALE']+.5-dist,0,1)
  flux=(signal*wt).sum(axis=(1,2))
  ok=(np.hypot(dx,dy)<2)&(flux>0)&(~np.any(m&(wt>0),axis=(1,2)))
  Y[idx[ok],8]=flux[ok]
  Y[idx,9]=sky
  return row,Y
if __name__=='__main__':
 base=Path(sys.argv[1])
 sel=json.load(open('selected.json'))
 files={q['id']:q for q in json.load(open('files.json'))}
 rows=[{**r,**files[r['id']]}for r in sel if 'sha'in files[r['id']]]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:vals=list(pool.map(measure,rows))
 meta=[z[0]for z in vals]
 astro(meta);write('meta.csv',meta)
 np.savez_compressed('phot.npz',value=np.stack([z[1]for z in vals]),sid=sid)
