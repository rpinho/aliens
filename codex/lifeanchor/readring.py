from phot import *
def rawring():
 a=np.load('measure.npz')
 assert np.array_equal(a['id'],col('id',int)[~old])and np.array_equal(a['sid'],sid)
 X=a['val']
 return X
def diagnostics():
 X=rawring();a=read('astrometry.csv')
 rows=[]
 for v in np.unique(visit[~old]):
  k=(visit==v)[~old]
  ids=set(col('id',int)[visit==v])
  q=[s for s in a if int(s['id'])in ids]
  if not q:continue
  u=X[k];ok=np.isfinite(u[:,:,0])&(u[:,:,0]>0)
  h=np.any(ok,axis=1)
  cov=np.mean(ok[h],axis=0)>=.75
  rows.append(dict(visit=v,n=sum(k),accepted=sum(h),target=sum(ok[:,0]),matched=sum(cov&matched),refs=sum(cov&ref),maxfit=max(int(r['nfit'])for r in q),medfit=np.median([float(r['nfit'])for r in q]),maxctrl=max(int(r['nshift'])for r in q),median_dist=np.nanmedian(u[:,0,3])))
 write('direct.csv',rows)
if __name__=='__main__':diagnostics()
