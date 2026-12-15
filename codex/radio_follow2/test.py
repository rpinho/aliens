import numpy as np,json
from pathlib import Path
def panel(a,w):
 y=(np.arange(16)+0.5)*a.shape[0]/16
 x=(np.arange(w)+0.5)*a.shape[1]/w
 return (255-a[np.ix_(y.astype(int),x.astype(int))]).astype(float)/255.
def norm(a):
 a=a-a.mean(axis=(-2,-1),keepdims=True)
 return a/np.maximum(np.sqrt(np.sum(a*a,axis=(-1,-2),keepdims=True)),1e-30)
def score(power,image,w):
 # power shape n,4,129 centered at 64, image shape n,4,w
 k=64-w//2-8
 patch=np.lib.stride_tricks.sliding_window_view(power[:,:,k:k+w+16],w,axis=-1).swapaxes(1,2)
 p=norm(patch)
 t=norm(image)
 return np.stack([np.einsum('njab,nab->nj',p,t[:,:,::o])for o in (1,-1)],axis=1)
def trials(seed):
 rng=np.random.default_rng(seed)
 wt=(108,105,106,107,109,110)
 passes=np.zeros(4,int)
 for _ in range(32):
  n=32
  f=lambda:rng.normal(-.06,.16,(n,4,129)).clip(0,1)
  x=f();noise=f()
  side=rng.integers(0,2,n)
  off=rng.integers(0,17,n)
  ref=np.stack([row[:,2+j:110+j][:,::(-1)**i]for i,j,row in zip(side,off,x)])
  amp=rng.uniform(.5,1,(n,4,1))
  ref=(ref+rng.normal(0,.02,ref.shape)).clip(0,1)
  shuffled=np.stack([rng.permutation(r.ravel()).reshape(4,108)for r in ref])
  best=np.full((3,n),-1.)
  for w in wt:
   cols=np.floor((np.arange(w)+.5)*108/w).astype(int)
   for j,(a,b) in enumerate(((x,ref),(noise,ref),(x,shuffled))):
    m=score(a,b[:,:,cols],w)
    best[j]=np.maximum(best[j],m.max(axis=(1,2)))
    if j==0 and w==108:
     passes[3]+=np.sum((m.reshape(n,-1).argmax(1)==side*17+off)&(m.max((1,2))>=.85))
  passes[:3]+=(best>=.85).sum(1)
 return passes
def run():
 assert norm(np.ones((4,108))).max()==0
 assert score(np.ones((1,4,129)),np.ones((1,4,108)),108).max()==0
 data=json.loads(Path('headers.json').read_text())
 assert all(len(r['header']['DIMENSION_LABELS'])==3 for r in data)
 results=[trials(seed)for seed in (14,617)]
 a,b,c,d=np.sum(results,axis=0)
 assert a>=1946 and d>=1946 and b<20 and c<20,(a,b,c,d)
 print('injected, independent null, scrambled null, exact registration per 1024',results)
 return [r.tolist()for r in results]
def clip(x):
 return ((10*np.log10(x.astype(float))-92.5)/2.5).clip(0,1)
def register(candidates):
 panels=np.load('panels.npz')
 estimates=[]
 for i,x in candidates.items():
  for w in range(105,111):
   score0=score(clip(x[:,4032:4161])[None],panel(panels['0'],w)[[0,5,10,15]][None],w)[0]
   for o in range(2):
    estimates.append((float(score0[o].max()),i,w,1-2*o,int(score0[o].argmax()-8)))
 return sorted(estimates,reverse=True)
if __name__=='__main__':run()
