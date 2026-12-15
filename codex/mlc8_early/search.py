from controls import *
import json,hashlib
def read():
 Y=np.load('early.npz',allow_pickle=False)['y']
 assert Y.shape==(6,16,16384)
 rows=json.load(open('headers.json'))
 T=[];names=[]
 for k,(r,y)in enumerate(zip(rows,Y)):
  assert r['id']==72331+k*2 and r['sha']==hashlib.sha256(y.tobytes()).hexdigest()
  h=r['header'];names.append(h['source_name']);assert h['source_name']!='HIP62207'
  assert h['foff']==-2.835503418452676e-6 and h['fch1']==1926.26953125
  T.extend((h['tstart']-57543)*86400+h['tsamp']*(np.arange(16)+.5))
 return Y.reshape(-1,16384).astype('float64'),np.array(T),names
F=1724970630.;df=-2.835503418452676;f0=1926.26953125e6+70992297*df
V=np.arange(70,191)*.001
B=np.arange(-6144,6145)
shifts=np.arange(-5760,5761,96)
def run(y,t,names,width,method):
 z=normalize(y,width);t0=t.mean();freq=(f0-F)/df
 loc=V[:,None]*(8647-t0)/df+B+freq
 bank=np.empty((len(V),len(B),6))
 for i,v in enumerate(V):
  j=np.rint((t-t0)*v/df).astype(int)+8192+B[0]
  bank[i]=np.stack([q[k:k+len(B)] for q,k in zip(z,j)]).reshape(6,16,-1).sum(1).T/4
 def pool(mask):
  sub=bank[:,:,mask]
  return (np.median(sub,axis=-1)if method=='median'else sub.mean(-1))*np.sqrt(len(mask))
 def rank(s,gate=False,base=0):
  idx=np.argmax(np.where(abs(loc-base)<=32,s,-np.inf))if gate else np.argmax(s)
  return tuple(int(k)for k in np.unravel_index(idx,s.shape))
 def detail(key,s):
  i,j=key
  ix=np.rint((t-t0)*V[i]/df).astype(int)+B[j]+8192
  assert np.max(abs(z[np.arange(96),ix].reshape(6,-1).sum(1)/4-bank[key]))<1e-10
  return dict(v=float(V[i]),b=int(B[j]),delta_hz=float(loc[key]*df),score=float(s[key]),scans=bank[key].tolist())
 s=pool(list(range(6)));top=[];tmp=s.copy()
 for i in range(5):
  k=rank(tmp);top.append(detail(k,s));tmp[:,abs(B-B[k[1]])<12]=-np.inf
 best=rank(s,True)
 x=np.array([s[rank(s,True,b)] for b in shifts])
 places=int(1+np.sum((x>=s[best])&(shifts!=0)))
 validation=[]
 for test in [[0,2,4],[1,3,5],*[ [i]for i in range(6)]]:
  train=pool([i for i in range(6)if i not in test])
  held=pool(test)
  for gate in [False,True]:
   k=rank(train,gate)
   validation.append(dict(test=test,restricted=gate,held=float(held[k]),**detail(k,train)))
 rng=np.random.default_rng(8092)
 blank=np.array([z[j,rng.integers(64,16320,4096)] for j in range(96)]).sum(0)/np.sqrt(96)
 print(width,method,'winner',top[0],'restricted',detail(best,s),'place',places,'held',[round(d['held'],2)for d in validation[:4]],flush=True)
 return dict(width=width,method=method,top=top,restricted=detail(best,s),place=places,shift_scores=x.tolist(),holdout=validation,random_point_ties=int((blank>=s[best]).sum()))
if __name__=='__main__':
 y,t,names=read();print(t.mean(),names,f0)
 scores=[run(y,t,names,w,m)for w,m in [(3,'mean'),(1,'mean'),(5,'mean'),(3,'median')]]
 json.dump(dict(t0=float(t.mean()),names=names,results=scores),open('results.json','w'),indent=1)
