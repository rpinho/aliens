from pathlib import Path
import numpy as np,json
def std(a):
 p=a-a.mean(-1,keepdims=True)
 return p/(np.linalg.norm(p,axis=-1,keepdims=True)+1e-12)
def rc(a,b):
 a=a-a.mean(-2,keepdims=True);b=b-b.mean(-2,keepdims=True)
 return (std(a)*std(b)).sum((-1,-2))/a.shape[-2]
def indices(width,order):
 # Linear interpolation with 0.5 pixel centers at both resolutions
 x=(np.arange(465)+.5)*width/465-width/2-.5
 k=x[::order].copy();i=np.floor(k).astype(int)
 return i,k-i
def render(a,w,v,u,s):
 i,f=indices(w,u);i+=a.shape[-1]//2+s
 b=a[...,::v,:]
 return b[...,i]*(1-f)+b[...,i+1]*f
def clean(a):
 md=np.median(a,axis=-1,keepdims=True)
 sd=1.4826*np.median(abs(a-md),axis=-1,keepdims=True)
 return np.clip((a-md)/sd,-4.,4.)
def control():
 rng=np.random.default_rng(2898)
 counts=np.zeros(4,dtype=int)
 for _ in range(64):
  t=rng.standard_normal((32,16,4096),dtype=np.float32)
  w,u,v,s=1524,-1,1,0
  p=render(t,w,v,u,s);im=p+rng.standard_normal(p.shape)*.45
  for j,y in enumerate([p,np.roll(p,1,0),np.roll(p,1,1),np.roll(p,13,2)]):
   counts[j]+=(rc(y,im)>.4).sum()
 print('held-out pixels, planted, unrelated, wrong clock, wrong channel',counts)
 assert counts.tolist()==[2048,0,0,0]
def assess():
 y=clean(np.load('window.npz')['y'][:,:,22528:26624].astype(float))
 z=clean(np.load('panels.npz')['samples'].astype(float))
 geometry=[1524,1,-1,0]
 mat=rc(z[:,None],render(y,*geometry)[None])
 print(mat.round(3))
 passed=bool(np.all(np.diag(mat)>.4)and np.all(mat.argmax(1)==np.arange(6)))
 Path('match.json').write_text(json.dumps(dict(geometry=geometry,matrix=mat.round(6).tolist(),passed=passed),indent=2)+'\n')
if __name__=='__main__':control();assess()
