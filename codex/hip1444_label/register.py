from pathlib import Path
import sys,numpy as np,json
def average(y,origin,mode):
 width=1524;dim=465
 edges=origin+np.arange(dim+1)*width/dim-width/2
 if mode=='mean':
  cs=np.concatenate([np.zeros_like(y[...,:1]),np.cumsum(y,axis=-1)],axis=-1)
  j=np.floor(edges).astype(int)
  cal=cs[...,j]+y[...,j]*(edges-j)
  ans=np.diff(cal,axis=-1)*dim/width
 else:
  x=.5*(edges[1:]+edges[:-1])-0.5;j=np.floor(x).astype(int)
  ans=y[...,j]+(x-j)*(y[...,j+1]-y[...,j])
 return ans[...,::-1]
def trim(y):
 m=np.median(y,axis=-1,keepdims=True);d=y-m
 return np.clip(d/np.median(abs(d),axis=-1,keepdims=True)/1.4826,-4,4)
def norm(y):
 p=y-y.mean(-2,keepdims=True);p-=p.mean(-1,keepdims=True)
 return p/np.maximum(np.sqrt((p*p).sum(-1,keepdims=True)),1.e-12)
def score(g,d):
 return (norm(g)*norm(d)).sum(-1).mean(-1)
def checks():
 rng=np.random.default_rng(5513)
 for mode in ['mean','linear']:
  counts=np.zeros(4,dtype=int)
  for _ in range(128):
   x=rng.standard_normal((16,16,2050))
   # Integrate independent source-space fractions for one uniformly selected pixel
   y=average(x,1025,mode)
   i=rng.integers(0,465)
   if mode=='mean':
    left=1025-762+(464-i)*1524/465;right=left+1524/465
    j=np.arange(2050)
    f=np.clip(np.minimum(right,j+1)-np.maximum(left,j),0,1)/(right-left)
    assert abs(y[:,:,i]-x@f).max()<1.e-8
   noisy=y+rng.normal(size=y.shape)*.45
   for k,r in enumerate((y,y[:,rng.permutation(16)],y[...,rng.permutation(465)],np.roll(y,2,axis=0))):
    counts[k]+=sum(score(noisy,r)>.4)
  print(mode,counts);assert counts[0]>=2040 and max(counts[1:])<=5
def run(src):
 y=np.load(src/'window.npz')['y'];z=trim(np.load(src/'panels.npz')['samples'].astype(float))
 h=json.loads((src/'headers.json').read_text())[0]['header']
 ix=(1412485550-h['fch1']*1e6)/(h['foff']*1e6)
 grid=round(ix/512)*512;delta=round(ix)-grid
 assert grid==181196800 and delta==-58
 scores={}
 for off in [0,delta,-512,512]:
  for mode in ['linear','mean']:
   raw=trim(y[:,:,24576-2048+off:24576+2048+off].astype(float))
   vals=score(z[:,None],average(raw,2048,mode)[None])
   if off==0 and mode=='linear':assert abs(vals-np.array(json.loads((src/'match.json').read_text())['matrix'])).max()<1e-6
   passed=bool((np.diag(vals)>.4).all()and (vals.argmax(1)==np.arange(6)).all())
   print(off,mode,passed,np.diag(vals).round(3))
   scores[f'{off}_{mode}']=dict(passed=passed,values=vals.round(6).tolist())
 Path('registration.json').write_text(json.dumps(scores,indent=2)+'\n')
if __name__=='__main__':checks();run(Path(sys.argv[1] if len(sys.argv)>1 else '../hip1444'))
