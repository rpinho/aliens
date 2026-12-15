import numpy as np, itertools,hashlib,json,sys
from pathlib import Path
rng=np.random.default_rng(156840)
t=np.array([0,750,1518])/1000
x=(np.array([2251,2617,2982,3363,3742,4118])[:,None]+(np.arange(16)-7.5)*17.986224128)/1000
W=np.stack([(x-b)*(x-c)/((a-b)*(a-c)) for a,b,c in (np.roll(t,j) for j in (0,-1,-2))])
def predict(y):return np.tensordot(y,W,axes=([-1],[0]))
def controls():
 n=2048;co=rng.uniform([-1,-58,-25],[1,-40,25],(n,3));y=co@np.vander(t).T
 basis=np.vander(x.ravel(),3);assert basis.shape==(96,3)
 true=(co@basis.T).reshape(n,6,16)
 assert abs(predict(y)-true).max()<1e-9
 k=np.rint(true);rd=np.rint(predict(np.rint(y)))
 noise=rng.normal(size=true.shape)
 def fits(p):return np.count_nonzero((noise+2*(abs(k-p)<=1)).sum((1,2))/np.sqrt(96)>4)
 z=y.copy();z[:,1]=rng.permutation(y[:,1])
 vals=[fits(u)for u in [k,rd,np.rint(predict(z)),k[:,::-1],k+50]]
 print('2048 synthetic exact, rounded, mismatched, reversed, noise',vals)
 assert vals[0]==n and max(vals[3:])<20
def score(m):
 v=m.sum(-2);q=v[...,1:];med=np.median(q,-1)
 s=(v[...,0]-med)/(1.4826022185*np.median(abs(q-med[...,None]),-1))
 ge=np.sum(q>=v[...,0,None],-1);votes=np.sum(m[...,0]>np.median(m[...,1:],-1),-1)
 return s,ge,votes,(s>4)&(ge<=15)&(votes*3>=2*m.shape[-2])
def run():
 controls()
 root=Path(sys.argv[1] if len(sys.argv)>1 else '../mlc8')
 data=np.load(root/'window.npz',allow_pickle=False)['y'];h=json.load(open(root/'headers.json'))
 assert data.shape==(18,16,16384) and all(hashlib.sha256(z.tobytes()).hexdigest()==v['sha'] for z,v in zip(data,h))
 assert np.allclose([(h[j]['header']['tstart']-57543)*86400-8647 for j in [6,8,10,12,13,14,15,16,17]],np.r_[t,x.mean(1)]*1000,atol=.001,rtol=0)
 z=data.astype(float);z-=np.median(z,-1,keepdims=True);z/=1.4826022185*np.median(abs(z),-1,keepdims=True)
 dt=(np.arange(16)-7.5)*17.986224128;D=np.rint(np.arange(-30,31)[:,None]*.01*dt/-2.835503418452676).astype(int)
 m=sum(z[:,j,8192+np.arange(-512,512)+D[:,j,None]] for j in range(16))
 peaks=m.max(1).argmax(1)-512
 y=peaks[[6,8,10]];assert list(y)==[-7,-46,-84]
 print('midpoint channel error',np.round(np.polyval(np.polyfit(t,y,2),x.mean(1))-peaks[12:],3))
 z=z[12:];z=z+np.roll(z,1,-1)+np.roll(z,-1,-1)
 shifts=np.r_[0,np.arange(-6048,-31,4),np.arange(32,6049,4)]
 def values(ks):
  assert abs(ks).max()<2100
  return sum(z[np.arange(6)[:,None],j,8192+ks[:,:,j,None]+shifts]for j in range(16))
 k=np.rint(predict(y)).astype(int);v=values(k[None])[0]
 assert abs(score(v)[0]-7.4503)<1e-5
 for tag,u in [('all',v),('first',v[:3]),('last',v[3:])]:print(tag,*score(u))
 print('drop scores',np.round([score(np.delete(v,i,0))[0]for i in range(6)],4))
 p=np.array(list(itertools.permutations(range(6))))
 a=np.arange(6)[:,None];b=np.arange(16)[None,:];obs=v[:,0].sum()
 def ge(c):return np.sum(z[a,b,8192+c].sum((1,2))>=obs-1e-8)
 print('scan and row shuffle ties or exceedances',ge(k[p]),ge(k[a,rng.random((4096,6,16)).argsort(-1)]))
 for label,add in [('integer',np.array(list(itertools.product([-1,0,1],repeat=3)))),('fractional',rng.uniform(-.5,.5,(4096,3)))]:
  bins=np.rint(predict(y+add)).astype(int)
  scores=np.concatenate([np.array(score(values(bins[i:i+32]))).T for i in range(0,len(bins),32)])
  print(label,len(scores),'passed',int(scores[:,-1].sum()),'at least nominal',int((scores[:,0]>=score(v)[0]-1e-8).sum()),'score percentiles',np.round(np.percentile(scores[:,0],[5,50,95]),3))
if __name__=='__main__':run()
