from calibrate import *
rows=read('merged')
I=np.array([r['id']for r in rows]);group=np.array([r['group']for r in rows])
G,A,C,P,J,H,K,W1,W2=[col(rows,k)for k in 'G A C plx J H K W1 W2'.split()]
T=int(np.where(I==STAR)[0][0])
F=np.stack([C,A,G,J-K,G-K],axis=1)
assert np.isfinite(F).all()
def numbers(b):
 obs=W2 if b==2 else W1
 catalog=next(r for r in read('calibration')if int(r['b'])==b and int(r['j'])==2)
 assert catalog['use']=='1'
 elevated=float(catalog['ratio']);colors=[]
 for mode in ('main','Kmatch','small','large','strict','disjoint'):
  count=15 if mode=='small'else 61 if mode=='large'else 31
  use=(P>1.5)
  if mode=='disjoint':use&=~np.isin(I,source(b)[0])
  train=np.where(use&(group=='train'))[0]
  scale=np.array([.1,.75,1.25,.08,.12]);threshold=np.array([.4,2.,2.])
  cand=np.where(use&(group=='test')&np.all(abs(F[:,:3]-F[T,:3])<=threshold/(2 if mode=='strict'else 1),axis=1))[0]
  def neighbors(i):
   a=F[train]-F[i]
   limit=np.all(abs(a[:,:3])<=threshold,axis=1)
   d=np.sum(((a/scale)[:,:5 if mode=='Kmatch'else 3])**2,axis=1)
   ix=np.flatnonzero(limit)
   return train[ix[np.argsort(d[ix],kind='stable')[:count]]]
  idx=[neighbors(i)for i in cand]
  valid=np.array([len(r)>=15 for r in idx]);cand=cand[valid];idx=[r for r in idx if len(r)>=15]
  assert len(cand)>30 and len(neighbors(T))>=15 and all(not np.isin(k,np.r_[cand,T]).any() for k in idx)
  for label,U in [('optical',G),('K',K),('H',H)]:
   approx=np.array([U[i]-np.median(U[n]-obs[n])for i,n in zip(cand,idx)])
   errors=(approx-obs[cand])*conv
   colors.extend(dict(b=b,mode=mode,anchor=label,id=I[i],prediction=p,err=e)for i,p,e in zip(cand,approx,errors))
   fp=(errors>-np.log(.85)).mean()
   hit=[(errors-np.log(1-z/100)>-np.log(.85)).mean()for z in [20,25,30,35,40,50]]
   ok=fp<=.05 and hit[3]>=.85
   data=dict(b=b,mode=mode,anchor=label,n=len(cand),fp=fp,**{'tp'+str(z):h for z,h in zip([20,25,30,35,40,50],hit)},use=int(ok))
   for k in (95,97.5,99):data['q'+str(k)]=np.exp(np.percentile(errors,k))
   data['abs975']=np.exp(np.percentile(abs(errors),97.5))
   keys=['targetmag','target_fraction','floor95','floor975','floor99','absfloor','selection']
   if ok:
    y=U[T]-np.median(U[neighbors(T)]-obs[neighbors(T)])
    z=np.exp(-(y-obs[T])*conv)/elevated
    vals=[y,1-z]
    for k in (95,97.5,99):vals.append(1-z*data['q'+str(k)]*float(catalog['upper'+str(k)]))
    vals.extend([1-z*data['abs975']*float(catalog[n])for n in ('abs975','worst')])
    data.update(dict(zip(keys,vals)))
   else:data.update(dict.fromkeys(keys,''))
   yield data
 dump('held'+str(b),colors)
if __name__=='__main__':dump('performance',list(numbers(2))+list(numbers(1)))
