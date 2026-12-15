import numpy as np, json
from pathlib import Path
root=Path('../mlc8')
if not root.exists():root=Path('../../../outputs/alien-life/mlc8')
a=np.load('band.npz')['y']
b=np.load(root/'window.npz')['y']
hd=json.loads((root/'headers.json').read_bytes())
t=np.array([h['header']['tstart'] for h in hd])
t=(t-t[6])*86400
df=2.835503418452676;dt=(np.arange(16)-7.5)*17.986224128
r=np.arange(-30,31)*.01
d=-np.rint(r[:,None]*dt/df).astype(int)
def norm(x):
 y=x-np.median(x,axis=-1,keepdims=True)
 return y/(1.4826*np.median(abs(y),axis=-1,keepdims=True))
def search(x,pos):
 best=np.full(18,-np.inf);k=np.zeros(18,int);rate=np.zeros(18)
 for rr,j in zip(r,d):
    y=sum(x[:,l,x.shape[-1]//2-2000+i:x.shape[-1]//2+2000+i] for l,i in enumerate(j))/4
    h=y.max(-1);sel=h>best
    best[sel]=h[sel];rate[sel]=rr;k[sel]=y.argmax(-1)[sel]-2000+pos
 return k,rate,best
A=norm(a);B=norm(b)
p,u,m=search(A,650000)
q,v,n=search(B,737705)
for i in range(18):
 print(i+27,p[i],round(u[i],2),round(m[i],2),q[i],round(v[i],2),round(n[i],2),q[i]-p[i],round((q[i]-p[i])*df,2))
def report(z,k0):
 rows=np.arange(16)[None,:]
 at=k0[:,None]-np.rint(dt*u[:,None]/df).astype(int)
 shifts=np.r_[0,-np.arange(32,5049,4),np.arange(32,5049,4)]
 powers=sum(z[np.arange(18)[:,None,None],rows[:,:,None],at[:,:,None]+shifts+i] for i in [-1,0,1])
 s=powers.sum(1)
 for i in [[0,1,2,3,4,5],[6,8,10],[7,9,11],[12,13,14,15,16,17]]:
    vals=s[i].sum(0)
    print(i[0]+27,round(norm(vals)[0],2),sum(vals[1:]>=vals[0]),norm(s[i])[:,0].round(1))
for size in [round(248000/df),int(np.rint(np.median((q-p)[:6])))]:
 print('spacing',size,size*df)
 report(B,p+size-737705+8192)
mm=np.load("mirror.npz")["y"]
assert search(norm(mm),0)[-1].max()<6
assert np.array_equal((q-p)[[6,8,10]],[87547,87548,87546])
if Path('local/extra27.npy').exists():
 assert np.array_equal(a,np.stack([np.load(f'local/band{i}.npy')for i in range(27,45)]))
 for j in range(11):
    t=np.stack([np.load(f'local/extra{i}.npy',mmap_mode='r')[j] for i in range(27,45)])
    k,rates,strength=search(norm(t),0)
    print('controls',j,'max',round(strength.max(),2),'count >8',int((strength>8).sum()),'target',strength[[6,8,10]].round(2))
    if j==0:assert np.array_equal(t,mm)
