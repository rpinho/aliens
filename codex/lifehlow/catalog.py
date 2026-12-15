from motion import get as get_catalog,pm,yes
from base import *
def confidence(margins):
 return {f'q{j}':np.quantile(margins,j/100)for j in (5,50,95)}
def loss(logr):return -np.expm1(logr)
def test(logr,ratio,cut=.05,power=.088):
 e=loss(logr)
 fp=np.mean(e>cut);hit=np.mean(loss(logr+np.log1p(-power))>cut)
 use=len(e)>=30 and fp<=.05 and hit>=.85
 return dict(n=len(logr),fp=fp,recovery=hit,use=int(use),dip=loss(ratio)if use else '',floor=loss(ratio-np.quantile(logr,.05))if use else '',**confidence(e))
def load(b):
 stars,d,ids=get_catalog()
 times=d[ID,b][:,0];assert len(times)==17
 retained=[];obs=[];offset=[]
 for k in sorted(ids):
  a=d[k,b]
  if len(a)!=17 or np.max(abs(times-a[:,0]))>.1 or np.any(a[:,3]!=d[ID,b][:,3]):continue
  obs.append(np.log(a[:,5]))
  offset.append((a[:,1:3]-a[:,0:1]*pm(stars[k]))@rot)
  retained.append(k)
 L=np.array(obs);Q=np.array(offset)
 tg=retained.index(ID);sel=np.arange(len(L))!=tg
 return np.array(retained)[sel],L[sel],L[tg],Q[sel],Q[tg],times,d[ID,b][:,3]
def paired(b):
 keys,n,c,q,q0,T,D=load(b)
 tiles=defaultdict(set)
 for r in read('unwise'):
  if yes(r['primary']):tiles[r['source']].add(r['coadd_id'])
 raw=n-n[:,7,None];rs=c-c[7]
 bank=np.array([r-np.median(np.delete(raw,i,axis=0),axis=0)for i,r in enumerate(raw)])
 d=rs-np.median(raw,axis=0)
 rng=np.random.default_rng(731+b)
 out=[];trials=[]
 for label,mask in [('main',np.ones(len(keys),bool)),('tile',np.array([tiles[k]==tiles[ID]for k in keys])),('matched',abs(np.median(n,axis=1)-np.median(c))<np.log(10)/2.5)]:
  z=raw[mask]
  C=np.array([r-np.median(np.delete(z,i,axis=0),axis=0)for i,r in enumerate(z)])
  Y=rs-np.median(z,axis=0)
  for j in [7,5,13]:
   assert 2011<T[2]+2016<2011.2 and int(T[j]+2016) in [2016,2015,2019]
   peak=j==13;cut=.15 if peak else .05;power=.3 if peak else .088
   a=C[:,2]-C[:,j];r=Y[2]-Y[j]
   score=test(a,r,cut,power)
   out.append(dict(b=b,label=label,j=j,year=2016+T[j],raw=loss(rs[2]-rs[j]),bias=loss(rs[2]-rs[j]-r),**score,worst_fp=np.mean(loss(C.min(1)-C[:,j])>cut),worst_floor=loss(r-np.quantile(C.min(1)-C[:,j],.05))if score['use']else ''))
   if label=='main':
    N=32768
    star=rng.integers(len(C),size=N)
    same=np.where(D==D[j])[0];rpair=rng.random((N,len(same))).argsort(1)[:,:2]
    pairs=same[rpair];values=C[star,pairs[:,0]]-C[star,pairs[:,1]]
    for k,noise in [('pair',a[star]),('same_direction',values),('adverse',C[star].min(1)-C[star,j])]:
     for u in [-.088,0,.05,.088,.10,.15,.30]:
      hit=loss(noise+np.log(1-u))>cut
      trials.append(dict(b=b,j=j,label=k,depth=u,N=N,rate=hit.mean()))
 return out,trials
if __name__=='__main__':
 for b in (2,1):
  o,t=paired(b);save('catalog'+str(b),o);save('scrambles'+str(b),t)
