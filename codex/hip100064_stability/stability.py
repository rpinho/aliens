from pathlib import Path
import sys,numpy as np,json,csv
from scipy.ndimage import median_filter
src=Path(sys.argv[1] if len(sys.argv)>1 else '../hip100064')
freq=np.r_[0,np.arange(-6300,-700,10),np.arange(710,6301,10)]
def lines(x,y,t):
 xx=x-x.mean();m=(y*xx).sum(-1)/(xx@xx)
 linear=y.mean(-1)[...,None]+m[...,None]*(t-x.mean())
 sec=np.diff(y)/np.diff(x)
 quadratic=y[...,0,None]+(t-x[0])*(sec[...,0,None]+(t-x[1])*(sec[...,1,None]-sec[...,0,None])/(x[2]-x[0]))
 bilinear=np.where(t<x[1],y[...,0,None]+(t-x[0])*sec[...,0,None],y[...,1,None]+(t-x[1])*sec[...,1,None])
 return linear,quadratic,bilinear
def evaluate(z,k):
 index=k[:,:,None]+freq[None,None,:]
 assert index.max()<16000 and index.min()>0
 val=sum(z[np.arange(3)[:,None,None],np.arange(10)[None,:,None],index+b] for b in (-1,0,1))
 s=val.sum(1)/np.sqrt(30);a=s.sum(0)/np.sqrt(3)
 ge=int((a[1:]>=a[0]).sum())
 return [*s[:,0],a[0],ge,int(a[0]>3 and ge<=11 and (s[:,0]>0).sum()>=2)]
def check():
 rng=np.random.default_rng(9131)
 x=np.array([0.,836.,1639.]);u=np.linspace(270,2190,30)
 b=rng.uniform(-80,80,(2048,3))
 for i,model in enumerate(lines(x,b,u)):
  if i==2:v=np.minimum(np.searchsorted(x,u)-1,1);q=b[:,v]+(b[:,v+1]-b[:,v])*(u-x[v])/(x[v+1]-x[v])
  else:q=(np.vander(u/900.,i+2)@np.linalg.lstsq(np.vander(x/900.,i+2),b.T,rcond=None)[0]).T
  assert abs(q-model).max()<1.e-8
  assert sum(np.max(abs(q-model[rng.permutation(len(q))]),axis=1)<1.e-6)<10
 z=np.zeros((3,10,16001),np.float32)
 for i in range(2048):
  k=rng.integers(7750,8250,(3,10))
  z[np.arange(3)[:,None],np.arange(10)[None,:],k]=2
  assert evaluate(z,k)[-1] and not evaluate(z,k+8)[-1]
  z.fill(0)
 print('2048 synthetic tracks and displaced controls recovered')
def run():
 load=lambda s:json.loads((src/(s+'.json')).read_text())
 h=load('headers');a=h[0];t=np.array([round((r['mjd']-a['mjd'])*86400,3) for r in h[:6]])
 mask=np.arange(16)%3!=0
 tt=(t[1::2,None]+(np.arange(16)[mask]-7.5)*a['dt']).ravel()
 y=np.array([load('reference')[i][0]-a['mid']for i in ('0','2','4')])
 d=np.load(src/'all.npz')['data'][1::2,mask].astype(float)
 d-=median_filter(d,size=(1,1,301),mode='nearest')
 z=d/(np.median(abs(d),axis=2,keepdims=True)*1.4826)
 bins=[8000+np.rint(p.reshape(3,10)/a['df']).astype(int) for p in lines(t[::2],y,tt)]
 out=[]
 for name,k in zip(['line','quadratic','original'],bins):
  out.append([name,*evaluate(z,k),*abs(k-bins[2]).max(1)])
 print(out);assert abs(out[-1][4]-3.457711)<1.e-6 and out[-1][5:7]==[1,1]
 with open('scores.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('model first second last score higher passes change_first change_second change_last'.split());w.writerows(out)
check();run()
