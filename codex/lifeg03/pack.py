from common import *
from concurrent.futures import ThreadPoolExecutor
root=Path(sys.argv[1])if len(sys.argv)>1 else Path('../data')
def run(row):
 q=str(row['id']);path=root/(q+'.fits.fz')
 if 'sha' in row:assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha']
 with fits.open(path)as f:
  h=f['SCI'].header
  assert h['INSTRUME']==row['cam'] and h['DATE-OBS'][:19]==row['date'][:19]and h['FILTER']==row['band']
  z=dict(id=q,camera=h['INSTRUME'],band=h['FILTER'],exposure=h['EXPTIME'],date=h['DATE-OBS'],day=row['day'],event=row['event'],air=h.get('AIRMASS',np.nan),sat=h['SATURATE'],wcs=h.get('WCSERR',1),seeing=h.get('L1FWHM',np.nan),lon=h['LONGITUD'],lat=h['LATITUDE'],height=h['HEIGHT'])
  A=np.full((len(mag),11),np.nan)
  if z['wcs']!=0:return z,A
  a=f['CAT'].data
  xy=np.column_stack([a['ra'],a['dec']])
  d,j=cKDTree(xy*scale).query(pos*scale)
  A[:,0]=d
  img=f['SCI'].data
  x0=np.column_stack([a['x'],a['y']])[j]-1
  x,y=np.round(x0).astype(int).T
  valid=(d<=1.5)&(x>=17)&(y>=17)&(x<img.shape[1]-17)&(y<img.shape[0]-17)
  k=np.flatnonzero(valid)
  if not len(k):return z,A
  dx,dy=x0[k].T-np.array([x[k],y[k]])
  Y,X=np.mgrid[-17:18,-17:18]
  pix=(y[k,None,None]+Y,x[k,None,None]+X)
  r=np.hypot(X-dx[:,None,None],Y-dy[:,None,None])
  raw=img[pix].astype(float);b=f['BPM'].data[pix]
  sky=np.nanmedian(np.where((r>=12)&(r<16),raw,np.nan),axis=(1,2))
  flux=raw-sky[:,None,None]
  A[k,1]=a['flag'][j[k]]
  A[k,2]=np.max(np.where(r<=5,raw,-np.inf),axis=(1,2))/h['SATURATE']
  A[k,3]=np.sum((b!=0)&(r<5),axis=(1,2))
  A[k,4]=a['flux'][j[k]]
  for i,ap in enumerate([5,7,9]):
   w=np.clip(ap+.5-r,0,1)
   A[k,5+i]=np.sum(w*flux,axis=(1,2))
   if 0 in k and int(row['event']):
    injected=np.where(r[0]<10,flux[0]*.989,flux[0])
    assert np.isclose(np.sum(w[0]*injected),A[0,5+i]*.989)
  A[k,8:10]=x0[k]
  A[k,10]=sky
  return z,A
def assemble():
 records=list(csv.DictReader(open('selected.csv')))
 if Path('files.json').exists():
  q={str(r['id']):r for r in json.load(open('files.json'))}
  records=[{**row,**q[row['id']]}for row in records if 'sha'in q[row['id']]]
 else:records=records[:12]
 with ThreadPoolExecutor(4)as pool:data=list(pool.map(run,records))
 meta=[q[0]for q in data];A=np.stack([r[1]for r in data])
 astro(meta)
 for r,a in zip(meta,A):
  r['target_dist']=a[0,0];r['flag']=a[0,1];r['peak']=a[0,2];r['bad']=a[0,3]
  if int(r['event']):print(r['camera'],r['band'],r['wcs'],a[0,:4])
 write('meta.csv',meta)
 np.savez_compressed('ap.npz',A=A,sid=sid,id=np.array([r['id']for r in meta]))
if __name__=='__main__':assemble()
