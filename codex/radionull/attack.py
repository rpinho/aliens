from test import *
h,y=load();k,u=predict(h);b=cells(y,k,grid)
p=np.indices((25,25)).reshape(2,-1).T*4-48
t=(u-u[0].mean())/(u[-1].mean()-u[0].mean())
paths=np.rint(p[:,0,None,None]+(p[:,1]-p[:,0])[:,None,None]*t).astype(int)
# numpy can differ in rounding relative to original formula, check explicitly
other=np.rint(p[:,0,None,None]*(1-t)+p[:,1,None,None]*t).astype(int)
assert np.array_equal(other,paths)
d=np.arange(-7000,7001)
allpower=cells(y,k,d)
ranks=beat(b,allpower)
def summarize(name,s):
 ix=s.argmax(axis=-1)
 v=np.array([s[1-i,np.arange(len(ix[i])),ix[i]]for i in [0,1]]).mean(0)
 print(name,'N',len(v),'win range',np.percentile(v,[0,50,99,100]).round(6),'as good',sum(v>=baseline-1e-12),'at least 0.57',sum(v>=.57))
 return v
def clock(order):
 accum=np.zeros((2,len(order),625))
 for i in range(12):
  ci=k[:,None,:]-k[i]+paths.transpose(1,0,2)+7000
  table=ranks[i,np.arange(16)[None,None,:],ci].sum(2)/96
  accum[i%2]+=table[order[:,i]]
 return accum
def scalar():
 for pair in [(4,8),(-48,44),(0,0),(20,-16)]:
  j=np.flatnonzero((p==pair).all(1))[0]
  vals=[]
  for i in range(12):
   s=[]
   for n in range(16):
    center=k[i,n]+paths[j,i,n]
    raw=y[i,n,center-1:center+2].sum()
    a=b[i,n]
    s.append(((a<raw).sum()+.5*(a==raw).sum())/len(a))
   vals.append(np.mean(s))
  assert np.allclose(obs[:,0,j],[np.mean(vals[::2]),np.mean(vals[1::2])],rtol=0,atol=1e-12)
  print('scalar',pair,'mean',round(np.mean(vals),6))
def disturbed():
 target=k+paths[(p==[4,8]).all(1)][0]
 for name,rows in [('random',rng.permuted(np.broadcast_to(np.arange(16),(4096,12,16)),axis=2)),('reverse',np.broadcast_to(np.arange(15,-1,-1),(1,12,16)))]:
  ix=target[np.arange(12)[None,:,None],rows]-k+7000
  v=ranks[np.arange(12)[None,:,None],np.arange(16)[None,None,:],ix].mean((1,2))
  print(name,'fixed trend',np.percentile(v,[0,50,99,100]).round(6),'as good',sum(v>=baseline-1e-12))
def shift_judge(shift,inject=False):
 # compress all candidates per scan to unique relative trajectories, without interpolating their phase
 accum=np.zeros((2,len(shift),625))
 prof=np.array([.016433,.008968,.045158,.037299,.066061,.013010,-.004551])
 hit=np.flatnonzero((p==[4,8]).all(1))[0]
 for i in range(12):
  uq,inv=np.unique(paths[:,i],axis=0,return_inverse=True)
  amps=np.zeros_like(uq,float)
  if inject:
   for jj in [-1,0,1]:
    delta=uq-paths[hit,i]+jj
    amps+=np.where(abs(delta)<=3,prof[np.clip(delta+3,0,6)],0)
   amps*=np.median(y[i],axis=1)
  s=np.zeros((len(shift),len(uq)))
  for row in range(16):
   ix=shift[:,i,None]+uq[:,row]+7000
   v=ranks[i,row,ix]
   mask=amps[:,row]!=0
   if inject and mask.any():
    raw=allpower[i,row,ix[:,mask]]+amps[None,mask,row]
    vec=np.sort(b[i,row])
    v[:,mask]=(.5*(np.searchsorted(vec,raw,'left')+np.searchsorted(vec,raw,'right')))/len(vec)
   s+=v
  accum[i%2]+=s[:,inv]/96
 return accum
if __name__=='__main__':
 rng=np.random.default_rng(70413)
 obs=clock(np.arange(12)[None,:])
 assert np.array_equal(p[obs.argmax(axis=2)[:,0]],[[4,8],[4,8]])
 baseline=obs.max(-1).mean()
 assert abs(baseline-.874237)<1e-6
 scalar();disturbed()
 broken=rng.permuted(np.broadcast_to(np.arange(12),(4096,12)),axis=1)
 summarize('broken clock replacement',clock(broken))
 assert np.allclose(shift_judge(np.zeros((1,12),int)),obs)
 for shared in [False,True]:
  shift=rng.integers(200,6900,(4096,1 if shared else 12))*rng.choice([-1,1],(4096,1 if shared else 12))
  shift=np.broadcast_to(shift,(4096,12))
  summarize('shared' if shared else 'independent',shift_judge(shift))
  if shared:
   score=summarize('planted',shift_judge(shift,True))
   assert sum(score>=.57)>=3900
