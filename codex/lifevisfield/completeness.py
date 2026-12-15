from verify import *
from scipy.ndimage import map_coordinates,spline_filter
from scipy.signal import fftconvolve
def maxmasked(m,mass):
 n=len(m);arr=m[:,mass];out=[]
 for s in np.array_split(signs(n),128):out.append((s@arr).max(axis=1)/n)
 return np.concatenate(out)
def study():
 rng=np.random.default_rng(122001)
 m=np.load('m.cache.npy')
 q=np.load('q.cache.npy')
 y,x=np.indices(m.shape[1:])
 p=norm('frozen.json')['peaks'][0]
 rad=np.hypot(x+x0-p['x'],y+y0-p['y'])
 masked=maxmasked(m,rad>35)
 qs=np.array([np.quantile(v,.95,method='higher')for v in (q,masked)])
 print('full/masked 95%',qs,'secondary max',masked[-1],'count above',np.sum(masked>=masked[-1]-1e-8))
 sg=signs(len(m));bal=sg.sum(1)==0
 for v,th in zip([q,masked],qs):
  print('above threshold sign-null, balanced',np.mean(v>th),np.mean(v[bal]>th),'balanced 95%',np.quantile(v[bal],.95))
 n=2048;coords=np.stack(np.where((rad>60)&(y>=16)&(x>=16)&(y<=y.max()-16)&(x<=x.max()-16)),axis=1)
 py,px=coords[rng.choice(len(coords),n,replace=False)].T
 yg,xg=np.mgrid[-12:13,-12:13];dx,dy=rng.uniform(-.5,.5,size=(2,n,1,1))
 phase=rng.uniform(0,2*np.pi,(n,1,1))
 # Random sign vectors without replacement, harvest noise at random locations.
 s=sg[rng.choice(len(sg),n,replace=False)]
 noise=np.zeros((n,*yg.shape))
 for i in range(14):noise+=s[:,i,None,None]*m[i,py[:,None,None]+yg,px[:,None,None]+xg]/14
 correct=(yg-dy)**2+(xg-dx)**2<=64
 vx=np.array([[285.322,1.356],[286.807,1.728]])*8/13
 vy=np.array([[-.288,289.601],[-.325,289.182]])*8/13
 fields=['standard','drift','input_mjy','n','full','masked','median_peak','median_distance']
 with open('completeness.csv','w')as f:
  w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader()
  for k,template in enumerate(t):
   response=fftconvolve(template,g[::-1,::-1],mode='same')
   true=np.array([a*vx[k]+b*vy[k] for a,b in product([-.5,.5],repeat=2)])
   gridy,gridx=np.indices(response.shape)
   image=sum(map_coordinates(response,[gridy-ey,gridx-ex],order=3)for ex,ey in true-offset)/4
   # Further 3px error is block-varying linear drift, directional phase random by case.
   for drift in [0,3]:
    amp=np.zeros_like(noise)
    for d in ([0]if drift==0 else np.linspace(-3,3,14)):
     amp+=map_coordinates(image,[40+yg-dy-d*np.sin(phase),40+xg-dx-d*np.cos(phase)],order=3)/(1 if drift==0 else 14)
    for flux in [0,1,1.5,2,2.5,3,3.5,4,5,6,7,8,9,10,11,12,15,20]:
     score=noise+flux*amp
     yy,xx=np.unravel_index(score.reshape(n,-1).argmax(1),yg.shape)
     idx=(np.arange(n),yy,xx)
     rr=np.hypot(yg[yy,xx]-dy[:,0,0],xg[yy,xx]-dx[:,0,0])
     hit=score[idx]*correct[idx]
     w.writerow(dict(zip(fields,[k,drift,flux,n,*[f'{v:.6f}'for v in [np.mean(hit>qs[0]),np.mean(hit>qs[1]),np.median(score[idx]),np.median(rr)]]])))
if __name__=='__main__':study()
