from obs import *
from scipy.signal import fftconvolve
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from itertools import product
import json
x0,x1,y0,y1=280,550,200,380
vx,vy=np.load('separation.npy')
offset=np.rint(np.array([a*vx+b*vy for a,b in product([-.5,.5],repeat=2)])).astype(int)
sign=np.array([-1,1,1,-1])
t=np.load('templates.npy')/1000
def filt(psf):
 y,x=np.mgrid[-20:21,-20:21]
 a=(x*x+y*y)<=20**2;p=psf[20:61,20:61]
 f=(p-p[a].mean())*a
 return f/np.sum(f*p)
g=filt(t.mean(axis=0))
def read(i):
 row=manifest('manifest')[i];d=load(row);h=d[0].header
 assert h['ESO SEQ NODPOS']=='ABBA'[i%4] and h['ESO TEL CHOP THROW']==8
 r=d[3].data.astype(float)
 alt=d[1].data.astype(float)-d[2].data.astype(float)
 assert (r-alt).std()<.0015 and np.isfinite(r).all()
 return r,alt
def block(k):
 p=[read(i)for i in range(4*k,4*k+4)]
 return [(a-b-c+d)/2 for a,b,c,d in zip(*p)]
def frames(i):
 with ThreadPoolExecutor(3)as ex:b=list(ex.map(block,range(i,14,2)))
 return np.array(b)
def maps(frame,filter=g):
 m=fftconvolve(frame,filter[::-1,::-1],mode='same')
 return np.stack([s*m[y0+y:y1+y+1,x0+x:x1+x+1]for (x,y),s in zip(offset,sign)])
def norm(path):
 return json.loads(Path(path).read_text())
def peaks(m):
 m=m.copy();y,x=np.indices(m.shape);out=[]
 for _ in range(4):
  j,i=np.unravel_index(np.argmax(m),m.shape)
  assert m[j,i]>0
  out.append({'x':int(i+x0),'y':int(j+y0),'value':round(float(m[j,i]),6)})
  m[(x-i)**2+(y-j)**2<=20**2]=-np.inf
 return out
def signs(n):
 u=np.arange(1<<n,dtype=np.uint32)[:,None]>>np.arange(n)
 return 2.*(u%2)-1.
def maxima(m):
 n=len(m)
 return np.max(signs(n)@m.reshape(n,-1),axis=1)/n
if __name__=='__main__':
 f=frames(0)
 m=np.array([maps(z).mean(0)for z in f[:,0]])
 r=peaks(m.mean(0))
 q=maxima(m)
 d=dict(offset=offset.tolist(),peaks=r,global5=round(float(np.quantile(q,.95)),6))
 for p in r:p['n_ge']=int(np.sum(q>=p['value']-1e-6))
 Path('frozen.json').write_text(json.dumps(d,indent=2)+'\n')
 print(d)
