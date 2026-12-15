"""After seeing the four late offsets. Descriptive diagnostics only."""
from audit import *
from itertools import permutations
T=np.array([x['header']['tstart'] for x in h]);T=(T-T[14])*86400
U=T[late];tt=U[:,None]+m.x
centers=np.arange(-23,24)*257
wide=np.arange(-7560,7561)
power=np.array([sum(z[i,j,K[0,i,j]+wide+r] for j in range(16)for r in [-1,0,1])for i in late])
def maxima(p,sh):
 d=sh[:,:,None]+np.arange(-128,129)+7560
 local=p[np.arange(4)[None,:,None],d]
 return local.argmax(2)-128,local.max(2)
def fit(x,y,b):
 x=np.array(x);return y.mean(-1)[:,None,None]+(b-x.mean())[None,:,:]*(((x-x.mean())@y.T)/np.sum((x-x.mean())**2))[:,None,None]
def sumrows(schedules,sh,u=late,rows=np.arange(16)):
 ix=np.rint(schedules[:,:,rows]).astype(int)+sh[:,:,None]+K[0,u][None,:,rows].reshape(1,len(u),-1)
 assert ix.min()>1 and ix.max()<16382
 return sum(z[u[None,:,None],rows[None,None,:],ix+j].sum(-1)for j in [-1,0,1])
def compare(label,v):
 print(label, np.round(v[23],3),'sum',round(v[23].sum(),3),'of 46 as strong',(v.sum(1)>=v[23].sum()).sum()-1)
def test():
 sh=np.tile(centers[:,None],(1,4))
 peaks,heights=maxima(power,sh)
 assert np.array_equal(peaks[23],[5,10,14,18])
 print('peaks',peaks[23],heights[23].round(3))
 fit0=fit(U,peaks,tt)
 print('fit',np.round(fit0[23].mean(1),4),'drift Hz/s',round(.13864079+m.df*np.polyfit(U,peaks[23],1)[0],6))
 compare('post fit',sumrows(fit0,sh))
 compare('reverse trend',sumrows(fit0[:,::-1,::-1],sh))
 loo=np.concatenate([fit(np.delete(U,j),np.delete(peaks,j,axis=1),tt[j:j+1])for j in range(4)],axis=1)
 print('loo predictions',loo[23].mean(1).round(4))
 compare('loo',sumrows(loo,sh))
 score=sumrows(fit0,sh)[23].sum()
 perm=[sumrows(fit(U,peaks[:,list(order)],tt),sh)[23].sum()for order in permutations(range(4))]
 print('permutations >=',sum(v>=score for v in perm))
 check=0
 for a in [0,1]:
  rows=np.arange(a,16,2)
  u=np.array([sum(z[i,j,K[0,i,j]+wide+r]for j in rows for r in [-1,0,1])for i in late])
  pks,_=maxima(u,sh)
  print('parity',a,pks[23])
  s=sumrows(fit(U,pks,tt),sh,rows=np.arange(1-a,16,2))
  compare('complementary',s);check+=s
 compare('both',check)
 compare('first pair to final pair',sumrows(fit(U[:2],peaks[:,:2],tt[2:]),sh[:,2:],late[2:]))
 prior=np.r_[12,13];pr=fit(U,peaks,T[prior,None]+m.x)
 print('prior forecast',np.round(pr[23].mean(1),4))
 compare('prior',sumrows(pr,sh[:,:2],prior))
def controls():
 def summary(peaks,height):
  predicted=fit(U,peaks,U[:,None])[:,:,0]
  return np.max(abs(predicted-peaks),1),height.min(1)
 e,power0=summary(*maxima(power,np.zeros((1,4),int)))
 print('observed error and weakest raw',e.round(5),power0.round(5))
 rng=np.random.default_rng(71)
 for shared in [True,False]:
  sh=rng.integers(300,7101,(4096,1 if shared else 4))*rng.choice([-1,1],(4096,1 if shared else 4))
  sh=np.broadcast_to(sh,(4096,4))
  pk,s=maxima(power,sh)
  a,b=summary(pk,s)
  print('shared',shared,'error, height, joint passes',sum(a<=e),sum(b>=power0),sum((a<=e)&(b>=power0)))
  start=rng.integers(-40,41,4096);slope=rng.uniform(-9,9,4096)
  path=np.rint(start[:,None]+slope[:,None]*U/375).astype(int)
  ix=sh[:,:,None]+np.arange(-128,129)+7560
  injected=power[np.arange(4)[None,:,None],ix]+48*(abs(path[:,:,None]-np.arange(-128,129))<=1)
  delta=abs(injected.argmax(2)-128-path)
  n=(delta.max(1)<=1).sum()
  print('known-path recovered within aperture',n)
  assert n>4000
if __name__=='__main__':test();controls()

def verify():
 c=np.array([0.13864079263009943,24.25629869856174])
 d=np.array([0.011356207985845208,5.285478606365896])
 assert np.array_equal(k[0],np.rint(np.polyval(c,(T-T[6])[:,None]+m.x)/m.df))
 assert np.allclose(np.polyfit(U,[5,10,14,18],1),d,rtol=0,atol=1e-13)
 for scans in [late,late[:2],late[2:]]:
  for rows in [np.arange(16),np.arange(0,16,2),np.arange(1,16,2)]:
   sh=np.tile(centers[:,None],(1,len(scans)))
   r=np.tile(np.polyval(d,T[scans,None]+m.x)[None,:,:],(len(centers),1,1))
   a=sumrows(r,sh,scans,rows)
   b=np.array([[sum(z[i,j,K[0,i,j]+int(round(np.polyval(d,T[i]+m.x[j])))+f+s]for j in rows for f in [-1,0,1])for i in scans]for s in centers])
   assert np.allclose(a,b,rtol=0,atol=1e-9)
 print('base and residual checked, 9 direct row comparisons passed')
if __name__=='__main__':verify()
