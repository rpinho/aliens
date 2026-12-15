from centers import *
import refined
import concurrent.futures,io
def analyze(pair):
 i,p=pair
 b=p.read_bytes()
 q=fits.getdata(io.BytesIO(b),ext=1)
 k=profile(q);a=conv(q,k)
 trials=[fit(a,j)for j in [0,1]]+[refined.fit(a,j)for j in range(4)]
 stats=[];sol=[]
 for f,(z,g,d,j)in enumerate(trials):
  stats.append(dict(id=i,fold=f,**z,x=g[0,0],y=g[0,1]))
  if f>=2 and z["accepted"]:sol.append(g)
 X=np.full((len(sid),5),np.nan)
 if sol:
  g=np.mean(sol,axis=0)
  d,j=cKDTree(a[:360,:2]).query(g)
  ok=(d*.74<1.5)&(g.min(axis=1)>119)&(g.max(axis=1)<2279)
  selected=np.flatnonzero(ok)
  X[:,3]=d*.74
  # Native pixels for photometry. Robust upper limit on isolated outliers.
  for group in np.array_split(selected,4):
   if not len(group):continue
   c=np.rint(g[group]).astype(int);dx,dy=(g[group]-c).T
   y,x=np.mgrid[-117:118,-117:118]
   img=np.clip(q[c[:,1,None,None]+y,c[:,0,None,None]+x],-100,700).astype(float)
   rad=np.hypot(x-dx[:,None,None],y-dy[:,None,None])
   sky=np.nanmedian(np.where((rad<33)|((rad>102)&(rad<116)),img,np.nan),axis=(1,2))
   sig=img-sky[:,None,None]
   wt=lambda r:np.clip(.5+r-rad,0,1)
   X[group,0]=(sig*(wt(92)-wt(43))).sum(axis=(1,2))
   X[group,1]=a[j[group],2]
   X[group,2]=(sig*wt(100)).sum(axis=(1,2))
   X[group,4]=sky
 return stats,X,hashlib.sha256(b).hexdigest()
def main():
 items=json.load(open('sci.json'))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  out=list(pool.map(analyze,[(r['id'],Path(sys.argv[1])/f"{r['id']}.sci")for r in items]))
 assert all(v[2]==r['sha']for r,v in zip(items,out))
 write('astrometry.csv',sum((z[0]for z in out),[]))
 np.savez_compressed('measure.npz',val=np.stack([z[1]for z in out]),id=np.array([r['id']for r in items]),sid=sid)
if __name__=='__main__':main()
