from common import *
from concurrent.futures import ThreadPoolExecutor
ix=np.where(mag<16)[0];sg=pos[ix]
def read(row):
 path=(old if row['existing'] else new)/f"{row['id']}.fits.fz"
 assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha']
 with fits.open(path)as f:
  h=f['SCI'].header;a=f['CAT'].data
  out=np.full((len(ix),4),np.nan)
  astro=np.full((len(ix),3,2),np.nan)
  assert h['FILTER']==row['band'] and h['INSTRUME']==row['camera'] and h['DATE-OBS'][:10]==row['date']
  if h['WCSERR']!=0:return out,int(h['WCSERR']),astro
  img=f['SCI'].data.astype(float);bpm=f['BPM'].data!=0
  peaks=np.stack((a['ra'],a['dec']),axis=-1)
  d,j=cKDTree(peaks*scale).query(sg*scale)
  valid=(d<1.5)&(a['flag'][j]==0)&(a['peak'][j]<h['SATURATE']*.90)
  xx=np.rint(a['x'][j]-1).astype(int);yy=np.rint(a['y'][j]-1).astype(int)
  valid&=(xx>22)&(xx<img.shape[1]-23)&(yy>22)&(yy<img.shape[0]-23)
  n=np.where(valid)[0]
  dy,dx=np.mgrid[-21:22,-21:22]
  px=(dy+yy[n,None,None],dx+xx[n,None,None])
  patch=img[px];err=bpm[px]|(~np.isfinite(patch))
  r=np.hypot(dy,dx)
  bg=np.nanmedian(np.where((r>14)&(r<20)&~err,patch,np.nan),axis=(1,2))
  signal=np.where(err,0,patch-bg[:,None,None])
  core=signal*(r<=5)
  def centroid(q):return np.sum(core*q,axis=(1,2))/np.sum(core,axis=(1,2))
  u=centroid(dx);v=centroid(dy)
  rr=np.hypot(dy-v[:,None,None],dx-u[:,None,None])
  astro[n,0,:]=np.stack((a['xwin'][j[n]]-1,a['ywin'][j[n]]-1),axis=1)
  for k,radius in enumerate([7,10]):
   wt=np.clip(radius+.5-rr,0,1)
   flux=(signal*wt).sum((1,2))/h['EXPTIME']
   good=(np.hypot(u,v)<2)&(flux>0)&~np.any((wt>0)&err,axis=(1,2))
   out[n[good],k]=-np.log(flux[good])
   astro[n[good],k+1,0]=xx[n[good]]+((signal*wt*dx).sum((1,2))/h['EXPTIME']/flux)[good]
   astro[n[good],k+1,1]=yy[n[good]]+((signal*wt*dy).sum((1,2))/h['EXPTIME']/flux)[good]
  out[n,2]=(xx[n]+u)/img.shape[1]-.5
  out[n,3]=(yy[n]+v)/img.shape[0]-.5
  return out,0,astro
if __name__=='__main__':
 new,old=Path(sys.argv[1]),Path(sys.argv[2])
 rows=json.load(open('files.json'))
 assert [r['id']for r in rows]==[r['id']for r in seq]
 with ThreadPoolExecutor(3)as pool:out=list(pool.map(read,[dict(r,**{k:v for k,v in w.items()if k!='id'})for r,w in zip(rows,seq)]))
 np.savez_compressed('ground.npz',ix=ix,wcs=np.array([q[1]for q in out]),obs=np.stack([q[0]for q in out]))
 np.savez_compressed('positions.npz',z=np.stack([q[2]for q,row in zip(out,seq)if row['date']==event]))
 print('attempts',len(seq),'WCS failed',sum(q[1]>0 for q in out),'unique',len(set(r['id']for r in seq)))
