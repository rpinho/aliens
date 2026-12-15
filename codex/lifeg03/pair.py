from metric import *
def pair(g):
 cam0,b,ap=g
 idx=(cam==cam0)&(band==b)
 y=data_for(idx,ap);d=day[idx];events=event[idx]
 pairs=ref&np.all(np.isfinite(y[events]),axis=0)
 days=np.unique(d[~events])
 s=np.array([np.nanmedian(y[d==q],axis=0)for q in days])
 pairs&=np.isfinite(s).sum(0)>=len(days)*.75
 active=np.where(pairs)[0]
 out=[]
 for i in [0,*active]:
  elig=active[active!=i]
  a=s[:,i,None]-s[:,elig]
  b0=np.nanmedian(a,axis=0)
  ev=y[events,i,None]-y[events][:,elig]
  v=np.median(ev,axis=0)-b0
  cal=np.array([np.nanmedian(row-np.nanmedian(np.delete(a,j,axis=0),axis=0))for j,row in enumerate(a)])
  out.append((int(i),np.nanmedian(v),cal))
 obs=out[0][1]
 rnd=np.random.default_rng(8090);seed=rnd.choice(out[0][2][np.isfinite(out[0][2])],8192)
 m=np.median(template(np.flatnonzero(idx&event)),axis=0)
 res=dict(cam=cam0,band=b,ap=ap,refs=len(active),depth=obs,field_rank=sum(q[1]>=obs for q in out),night_rank=1+sum(out[0][2]>=obs),dates=sum(np.isfinite(out[0][2])),signal=m[75],false_half=np.mean(seed>m[75]/2),power_half=np.mean(seed+rnd.choice(m,len(seed))>m[75]/2))
 return res
if __name__=='__main__':
 cases=list(product(['kb27','kb29'],['B','rp'],[7,'Kron']))
 with ThreadPoolExecutor(2)as pool:r=list(pool.map(pair,cases))
 write('pair.csv',r)
