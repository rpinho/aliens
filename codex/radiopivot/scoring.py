from model import *
from pathlib import Path
from itertools import permutations
import json,re,hashlib
D=np.r_[0,-np.arange(32,6049,4),np.arange(32,6049,4)]
def load():
 h=json.loads(Path('headers.json').read_text());a=np.load('window.npz')['y']
 assert a.shape==(12,16,32768)
 c={r['id']:r for r in json.loads(Path('catalog.json').read_text())['data']}
 assert [r['id'] for r in h]==list(range(70363,70379,3))+list(range(70399,70415,3))
 for m,z in zip(h,a):
  assert hashlib.sha256(z.tobytes()).hexdigest()==m['sha']
  d=m['header'];assert d['foff']*1e6==df and d['tsamp']==dt
  assert abs((d['tstart']-57514)*86400-int(re.search('guppi_57514_([0-9]+)',c[m['id']]['url'])[1]))<.001
 t=np.rint([(m['header']['tstart']-57514)*86400-40640 for m in h])
 z=a.astype(float);z-=np.median(z,axis=2,keepdims=True);z/=1.4826022185*np.median(abs(z),axis=2,keepdims=True)
 return t,z,h
def cells(z,k,w=3,d=D):
 ix=k[:,:,None]+d
 assert ix.min()>=w//2 and ix.max()<32768-w//2
 return sum(z[np.arange(len(z))[:,None,None],np.arange(16)[None,:,None],ix+j]for j in range(-(w//2),w//2+1))
def scaled(a):
 med=np.median(a[...,1:],axis=-1)
 return (a[...,0]-med)/(1.4826022185*np.median(abs(a[...,1:]-med[...,None]),axis=-1))
def summary(a):
 b=a.sum(-2);s=scaled(b);votes=(scaled(a)>0).sum(-1);count=(b[...,1:]>=b[...,0,None]).sum(-1)
 return s,votes,count,(s>4)&(count<=.005*(a.shape[-1]-1))&(votes>=4)
def controls():
 rng=np.random.default_rng(96);c=np.zeros(3,int)
 for _ in range(64):
  p=rng.normal(size=(64,6,16,128))*np.sqrt(3)
  c[0]+=summary(p.sum(2))[-1].sum()
  p[:,:,:,0]+=2
  c[1]+=summary(p.sum(2))[-1].sum()
  scrambled=np.take_along_axis(p,(np.arange(128)+rng.integers(0,128,(64,6,1,1)))%128,3)
  c[2]+=summary(scrambled.sum(2))[-1].sum()
 print('4096 noise, planted, scrambled',c);assert c[0]<12 and c[1]>4000 and c[2]<40
def examine(z,k,name,w=3):
 rows=cells(z,k,w)
 scores=rows.sum(1)
 s,v,n,p=summary(scores)
 x=np.stack([cells(z,np.tile(r,(6,1)),w,np.array([0])).sum((1,2))for r in k])
 ar=np.array([x[list(order),np.arange(6)].sum()for order in permutations(range(6))])
 rank=(ar>=ar[0]).sum()
 print(name,w,'score, votes, shifts, clock rank, pass',round(float(s),4),v,n,rank,bool(p and rank<=3))
 if name=='local_circle'and w==3:
  print('scan scores',scaled(scores).round(4),'row wins',round(float(np.mean(rows[:,:,0,None]>rows[:,:,1:])),4))
def alternative(z,t,h):
 center=16384+round(hs[0]/df)
 block=center+np.arange(-10,11)[:,None]*1280+np.arange(-512,513)
 best=np.full((12,21),-np.inf);pos=best.copy();rate=best.copy()
 for r in np.arange(-30,31)/100:
  ix=block[None,:,:]+np.zeros((12,1,1),int)
  a=sum(z[np.arange(12)[:,None,None],j,ix+off]for j,off in enumerate(np.rint(x*r/df).astype(int)))/4
  up=a.max(2)>best
  pos[up]=((a.argmax(2)-512+center-16384)*df)[up];rate[up]=r;best[up]=a.max(2)[up]
 wins=best==best.max(1)[:,None]
 print('wins, any winning 4 each half',wins[:6,10].sum(),wins[6:,10].sum(),np.flatnonzero((wins[:6].sum(0)>=4)&(wins[6:].sum(0)>=4))-10)
 for i in range(12):
  print(h[i]['header']['source_name'],int(t[i]),'Hz, drift, strength, rank',pos[i,10].round(4),rate[i,10],best[i,10].round(4),(best[i]>=best[i,10]).sum())
 def errs(tt,f,r):
  gap=tt[2:]-tt[:-2];u=(tt[1:-1]-tt[:-2])/gap
  return f[1:-1]-((1+2*u)*(1-u)**2*f[:-2]+u*(1-u)**2*gap*r[:-2]+u**2*(3-2*u)*f[2:]+u**2*(u-1)*gap*r[2:])
 f=np.r_[pos[:6,10],hs,pos[6:,10]];r=np.r_[rate[:6,10],dr,rate[6:,10]];tt=np.r_[t[:6],tr,t[6:]]
 e=errs(tt,f,r);print('Hermite errors Hz',e.round(3),'within 2 bins',sum(abs(e)<=2*abs(df)))
 rng=np.random.default_rng(15)
 mixed=np.array([sum(abs(errs(tt,f[o],r[o]))<=2*abs(df))for o in rng.permuted(np.broadcast_to(np.arange(15),(4096,15)),axis=1)])
 print('4096 randomized peaks at least as good',sum(mixed>=sum(abs(e)<=2*abs(df))))
 # Identify a stationary candidate by strongest total within first six
 ref=z[:6].sum((0,1)).argmax()
 print('static control offset, top channel count, row >7 at reference',ref-16384,(z.sum(1).argmax(1)==ref).sum(),(z[:,:,ref]>7).sum())
 j=16384+np.rint((pos[:,10,None]+rate[:,10,None]*x)/df).astype(int)
 signal=z[np.arange(12)[:,None],np.arange(16)[None,:],j]>7
 print('signal rows >7 and simultaneous with static reference',signal.sum(),sum((signal&(z[:,:,ref]>7)).ravel()))
 zero=round((1725585937.5-1926269531.25)/df)
 d0=zero+round((150881280-zero)/1033216)*1033216
 print('nearest digital center offset, mirror offset, in extract',d0-150881280,2*(d0-150881280)-(center-16384),abs(2*(d0-150881280)-(center-16384))<16384)
if __name__=='__main__':
 controls();t,z,h=load();out=predict(train(),t[:,None]+x)
 for i in [slice(0,6),slice(6,12)]:
  print('MJD sec from first observation',t[i])
  for label,f in out.items():
   k=16384+np.rint(f[i]/df).astype(int)
   examine(z[i],k,label)
   if label=='local_circle':
    for w in [1,5]:examine(z[i],k,label,w)
    for j in [-1,1]:examine(z[i],k+j,'shift'+str(j))
    examine(z[i],np.rint((2*hs[0]-f[i])/df).astype(int)+16384,'reverse')
 alternative(z,t,h)
