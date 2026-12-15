from forecast import *
order=np.array(list(itertools.permutations(range(6))))
a=np.arange(6)[:,None];r=np.arange(16)[None,:]
def statistic(z):return np.median(z,axis=(-2,-1))
def evidence(z,c,seed,spread,mc=4096):
 assert z.shape[:2]==c.shape==(6,16)
 assert c.min()>=spread and c.max()+spread<z.shape[-1]
 d=np.r_[np.arange(-spread,0,4),np.arange(4,spread+1,4)]
 m=z[a,r,c];ctrl=z[a[None,:,:],r[None,:,:],c+d[:,None,None]]
 baseline=np.median(ctrl,axis=0);scale=1.4826*np.median(abs(ctrl-baseline),axis=0);assert scale.min()>0
 zn=(z-baseline[...,None])/scale[...,None];m=zn[a,r,c];score=statistic(m)
 ge=(statistic((ctrl-baseline)/scale)>=score).sum()
 pos=(m>0).sum();scans=(np.median(m,axis=1)>0).sum()
 ranked=statistic(zn[a,r,c[order]]);assert ranked[0]==score
 rng=np.random.default_rng(seed);ix=rng.uniform(size=(mc,6,16)).argsort(-1)
 rows=statistic(zn[a,r,c[a,ix]])
 ex=(ranked>=score).sum();er=(rows>=score).sum()
 return [round(float(score),6),int(pos),int(scans),int(ge),int(er),int(ex),int(pos>=64 and scans>=5 and ge==0 and er<=20 and ex<=3)]
def smooth(y,width):
 s=width//2
 return sum(np.roll(y,i,axis=-1)for i in range(-s,s+1))
def test():
 rng=np.random.default_rng(500);k=np.array(json.load(open('forecast.json'))['joint2']['channels'])+320
 hits=np.zeros((4,4),int)
 for i in range(2048):
  b=rng.normal(size=(6,16,512));p=b.copy();p[a,r,k]+=5
  q=b.copy();q[a,r,k[a,rng.random(k.shape).argsort(-1)]]+=5
  for j,z in enumerate([p,q,b,np.roll(p,20,-1)]):
   m=smooth(z,3);c=m[a,r,k];s=statistic(c)
   passed=[(c>0).sum()>=64,(np.median(c,axis=1)>0).sum()>=5,(statistic(m[a,r,k[order]])>=s).sum()<=3]
   hits[j]+=np.array(passed+[all(passed)],int)
 print('reduced controls planted, row scrambled, noise, shifted',hits.tolist(),flush=True)
 assert hits[0,-1]>=1946 and hits[2:,-1].max()<21
 z=rng.normal(size=(6,16,16384));k+=8192-320;z[a,r,k]+=5
 assert evidence(smooth(z,3),k,144,6000)[-1]==1
 assert evidence(smooth(z,3),k[::-1],144,6000)[-1]==0
 print('full controls positive and reversed passed')
if __name__=='__main__':test()
