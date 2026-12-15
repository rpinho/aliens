from base import *
import json,sys
def fit(t,q):
 on=t[1::2].ravel()
 x=q[:,1::2].reshape(len(q),-1)
 m=((on-on.mean())*x).sum(1)/((on-on.mean())**2).sum()
 b=x.mean(1)-m*on.mean()
 e=q-(b[:,None,None]+m[:,None,None]*t)
 passes=(np.mean(abs(e[:,::2])<=3*2.7939677238464355,axis=(1,2))>=.8)&(m<0)&(abs(m+.01)<=.02)
 return passes,m,b,e
rng=np.random.default_rng(3101)
t=309*np.arange(6)[:,None]+18.253611008*(np.arange(16)+.5)
a=rng.uniform(-.016,-.007,(4096,1,1))*t+rng.uniform(-120,120,(4096,1,1))+rng.uniform(-1.4,1.4,(4096,6,16))
b=a.copy();b[:,::2]=b[rng.permutation(len(b)),::2]
z=rng.uniform(-250,250,a.shape)
p=[int(fit(t,v)[0].sum())for v in [a,b,z]]
print('Track controls',p)
assert p[0]>3891 and p[1]<410 and p[2]==0
control()
root=Path(sys.argv[1] if len(sys.argv)>1 else '../radio_recovery')
sys.path.insert(0,str(root.resolve()))
from sig import read
spans=[read(root/'records'/f'{j}.json')for j in range(537569,537585,3)]
assert [r['target'][-3:] for r in spans]==['C03','C05']*3
assert not any(abs(float(r['f_pub_mhz'])-4199.501373)<.002 for r in csv.DictReader(open(root/'score.csv')))
x=np.load('window.npz');logs=json.load(open('reads.json'));obs=[];times=[]
for r in spans:
 k='G21a_'+str(r['id']);h=r['header'];y=x[k];assert y.shape==(16,4097)
 delta=h['foff']*1e6;assert delta==-2.7939677238464355
 j=round((4199.501373-h['fch1'])/h['foff'])
 offset=h['fch1']*1e6+j*delta-4199501373
 assert abs(offset)<1.4 and len(logs[k])==16
 for i,(pos,n,digest)in enumerate(logs[k]):
  assert pos==h['offset']+4*(i*h['nchans']+j-2048) and n==4097*4 and hashlib.sha256(y[i].tobytes()).hexdigest()==digest
 obs.append(y);times.append(h['tstart'])
raw=np.stack(obs)
best,c,r=register(np.load('panels.npz')['1'],raw,250)
print(best,c.round(4),r.round(4))
tt=(np.array(times)-times[0])[:,None]*86400+18.253611008*(np.arange(16)+.5)
ids=np.where(abs(np.arange(-2048,2049)*delta+offset)<=250)[0]
freq=(ids[raw[:,:,ids].argmax(2)]-2048)*delta+offset
ok,m,b,e=fit(tt,freq[None])
assert np.allclose(np.polyfit(tt[1::2].ravel(),freq[1::2].ravel(),1),[m[0],b[0]])
d={'image':list(best),'scan_order':c.argmax(1).tolist(),'min_held':round(float(np.diag(c)[1:].min()),6),'min_diff':round(float(np.diag(r)[1:].min()),6),'controls':p,'slope':round(float(m[0]),6),'intercept':round(float(b[0]),3),'within':[int(np.sum(abs(v)<3*abs(delta)))for v in e[0]],'passed':bool(ok[0])}
print(d)
Path('results.json').write_text(json.dumps(d,indent=2))
np.savetxt('residuals.csv',e[0],delimiter=',',fmt='%.4f')
