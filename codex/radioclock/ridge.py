import numpy as np,hashlib,json
from pathlib import Path
from scipy.ndimage import convolve1d
DF=-2.835503418452676; DT=17.986224128
x=(np.arange(16)-7.5)*DT
rates=np.round(np.arange(-24,25)*.01,2)
step=16
V=np.arange(-105,106)
def load():
 raw=[];hh=[]
 for name in ['radioarc','mlc8','radionext']:
  p=Path('..')/name
  if not (p/'window.npz').exists():p=Path('../../'+name+'/src')
  if not (p/'window.npz').exists():p=Path('../../../outputs/alien-life')/name
  a=np.load(p/'window.npz')['y'];h=json.loads((p/'headers.json').read_text())
  for v,b in zip(a,h):
   assert hashlib.sha256(v.tobytes()).hexdigest()==b['sha']
   assert b['header']['foff']*1e6==DF and b['header']['tsamp']==DT
   raw.append(v);hh.append(b['header'])
 tt=np.array([b['tstart']for b in hh])
 order=np.argsort(tt)
 t=(tt[order]-57543.10008101852)*86400
 assert len(t)==32 and min(np.diff(t))>280
 y=np.array(raw)[order].astype(float)
 y-=np.median(y,2,keepdims=True)
 y/=np.median(abs(y),2,keepdims=True)*1.4826022185
 k=8192+np.rint((24.25629869856174+.13864079263009943*t)/DF).astype(int)
 return t,k,y
def cuts(y,k,ii,offset):
 return y[ii[:,None,None],np.arange(16)[None,:,None],k[ii,None,None]+offset[:,None,None]+V]
def para(a,b,c,valid):
 return np.divide(.5*(a-c),a-2*b+c,out=np.zeros_like(a),where=(a-2*b+c<0)&valid).clip(-.5,.5)
def ridge(window,width):
 # 16 fractional phases per channel with normalization of the matched filter
 out=[]
 d=np.rint(rates[:,None]*x/DF*step).astype(int)
 whole,frac=np.divmod(d,step)
 g=np.arange(-5,6)
 weights=np.exp(-.5*((g[None,:]-np.arange(step)[:,None]/step)/width)**2)
 weights/=np.linalg.norm(weights,axis=1,keepdims=True)
 for block in range(0,len(window),64):
  v=window[block:block+64]
  a=np.zeros((len(v),len(rates),161))
  for j in range(16):
   y=np.stack([convolve1d(v[:,j],w[::-1],axis=1) for w in weights],1)
   a+=y[:,frac[:,j,None],105+whole[:,j,None]+np.arange(-80,81)]
  a/=4
  mx=np.argmax(a.reshape(len(v),-1),1)
  h,r=np.unravel_index(mx,(49,161));i=np.arange(len(v))
  peak=a[i,h,r]
  off=para(a[i,h,r-1],peak,a[i,h,(r+1)%161],(r>0)&(r<160))
  drift=para(a[i,h-1,r],peak,a[i,(h+1)%49,r],(h>0)&(h<48))
  out.append(np.c_[r-80+off,rates[h]+.01*drift,peak,a[:,24].max(1),a[:,:24].max((1,2))])
 return np.vstack(out)
def direct():
 # validate sign and score against explicit Gaussian sums
 rng=np.random.default_rng(43)
 a=rng.normal(size=(13,16,211))
 for w in [1,.65]:
  out=ridge(a,w)
  for v,(r,b,peak,_,_) in zip(a,out):
   bins=105+round(r)+np.rint(round(b,2)*x/DF*step)/step
   ix=np.floor(bins).astype(int)[:,None]+np.arange(-5,6)
   wt=np.exp(-.5*((ix-bins[:,None])/w)**2)
   pred=(v[np.arange(16)[:,None],ix]*wt/np.linalg.norm(wt,axis=1,keepdims=True)).sum()/4
   assert abs(pred-peak)<1e-8
if __name__=='__main__':direct();print('Gaussian checks passed')
