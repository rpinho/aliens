import numpy as np
from scipy.stats import theilslopes
z=np.load('snippet.npz',allow_pickle=False)
t=(z['t'][:,None]-8647+np.arange(16)*17.986224128)
d=z['y'].astype(float)
assert d.shape==(6,16,4096)
x=t[::2].ravel();y=(2217+d[::2,:,2217:3241].argmax(-1)).ravel();tt=t[1::2].ravel()
a=d[1::2].reshape(48,-1)
off=np.r_[np.arange(-160,0,4),np.arange(4,161,4)]
shift=np.r_[np.arange(-1024,-31),np.arange(32,1025)]
def model(k=3):
 if k==4:return np.polyfit(x,y,1)
 mask=np.arange(48)//16!=k
 return theilslopes(y[mask],x[mask],method='joint')[:2]
def ranks(line,delta,added=0):
 ii=line[None,:]+delta[:,None]
 assert ii.min()>161 and ii.max()<3934
 def val(j):
  return sum(a[np.arange(48),j+o]for o in (-1,0,1))
 c=val(ii)+added
 return sum((val(ii+o)<c).astype(int) for o in off)/80
def detect(r):
 return (r.mean(1)>=.65)&(r.reshape(-1,3,16).mean(2)>.50).all(1)
def pred(k):return np.rint(np.polyval(model(k),tt)).astype(int)
rng=np.random.default_rng(20140604)
i=pred(3)
delta=rng.choice(shift,2048)
sd=a.std(axis=1)
for b in (0,4*sd,4*sd*(abs(rng.integers(-30,31,size=(2048,48)))<=1)):
 print('controls',detect(ranks(i,delta,b)).sum())
for k,extra in [(3,0),(3,-1),(3,1),(4,0),(0,0),(1,0),(2,0)]:
 p=pred(k)+extra
 r=ranks(p,np.r_[0,shift])
 check=np.array([sum(sum(row[j+h-1:j+h+2])<sum(row[j-1:j+2])for h in off)/80 for j,row in zip(p,a)])
 assert np.array_equal(check,r[0])
 v=r.mean(1)
 print(k,extra,round(model(k)[0]*-2.835503418452676,6),round(v[0],5),r[0].reshape(3,-1).mean(1),sum(r[0]>.5),sum(v[1:]>=v[0]),len(shift))
err=abs(y-np.polyval(model(),x))
assert (err>3).sum()==2 and err.max()>496
