from pathlib import Path
import csv, json, hashlib, xml.etree.ElementTree as ET
from functools import lru_cache
import numpy as np
from scipy.special import ndtr
from scipy.sparse import dia_matrix

root=Path('..') if Path('../desi/epochs.npz').exists() else Path('../../../outputs/alien-life')
D=dict(np.load(root/'desi/epochs.npz'))
C=dict(np.load(root/'desi/coadds.npz'))
H=json.loads(Path('headers.json').read_text())
visits=list(H)
main=8378.04
old=[[main],[8297.84],[6234.87,6239.54],[6473.70],[7262.98],[8134.54]]
def fresh(error=0):
 return [[c*main/5008.239 for c in g] for g in [[4102.89],[3968.593+error,3971.20],[3890.16]]]
def write(path,data):
 with open(path,'w') as f:
  w=csv.DictWriter(f,data[0].keys(),lineterminator='\n')
  w.writeheader()
  for row in data:w.writerow({k:(f'{v:.8g}' if isinstance(v,(float,np.floating)) else v)for k,v in row.items()})

@lru_cache(None)
def read(e,b):
 w=C['31402'+b+'_WAVELENGTH']
 f,v,m,R=(D[e+b+k].astype(float)for k in ['FLUX','IVAR','MASK','R'])
 n=R.shape[0]//2
 A=dia_matrix((R,np.arange(n,-n-1,-1)),shape=(len(w),len(w))).tocsr()
 return w,f,v,(m==0)&(v>0)&np.isfinite(f),A,A@C['31402'+b+'_TEMPLATE']

def fit(e,g,j=0,side=False):
 b='Z' if g[0]>8000 else 'R'
 w,f,v,ok,A,t=read(e,b)
 centers=np.array(g)*(1+j/main)
 y=w-centers.mean()
 m=(abs(y)<18)&ok
 if m.sum()<12 or max(centers)>w[-1]-10 or min(centers)<w[0]+10:return
 ix=abs(y)<17
 a=w[ix,None]-centers
 s=centers*30.43/299792.458
 def ramp(x):return x*ndtr(x/s)+s*np.exp(-.5*(x/s)**2)/np.sqrt(2*np.pi)
 line=np.zeros((len(w),len(centers)))
 line[ix]=(ramp(a+.8)-2*ramp(a)+ramp(a-.8))/.64
 p=A@line
 coverage=(p[m]**2).sum(0)/(p**2).sum(0)
 if np.min(coverage)<.90:return
 X=np.column_stack([np.ones(m.sum()),y[m],p[m]])
 q,r=np.linalg.qr(np.sqrt(v[m,None])*X)
 if np.linalg.cond(r)>1e6:return
 inv=np.linalg.inv(r)
 slope=inv@q.T*np.sqrt(v[m])
 vals=slope[2:]@np.column_stack((f[m],f[m]-t[m]))
 cov=(inv@inv.T)[2:,2:]
 if not side:return vals/np.sqrt(np.diag(cov))[:,None]
 band=(abs(y)>25)&(abs(y)<120)&ok
 keep=band.copy()
 for _ in range(3):
  keep=band&(abs(f-np.median(f[keep]))*np.sqrt(v.clip(0))<3)
 cont=np.average(f[keep],weights=v[keep])
 return vals,cov,cont,coverage

def verify():
 qs=json.loads(Path('queries.json').read_text())
 assert len(qs)==3
 for nm,info in zip(('foot','box','wide'),qs):
  d=Path(nm+'.xml').read_bytes()
  assert hashlib.sha256(d).hexdigest()==info['sha']
  a=ET.fromstring(d)
  fields={t.get('name'):t.get('value')for t in a.findall('.//{*}INFO')}
  assert fields['QUERY_STATUS']=='OK' and fields['QUERY']==info['query']
  assert len(a.findall('.//{*}TABLEDATA'))==1 and not a.findall('.//{*}TR')
 assert fit(visits[0],old[1]) is None and fit(visits[1],old[1]) is not None
 assert np.isclose(fresh()[1][0],3968.593*main/5008.239,atol=1e-8)
 assert np.isclose(fit(visits[1],old[0],side=True)[0][0,0],4.8860958)
 assert all(H[e]['ADCCORR'] for e in visits)

def lines():
 rows=[]
 for kind,groups in [('old',old),('fresh',fresh()),('air_error',fresh(1.12)[1:2])]:
  for g in groups:
   for e in visits:
    x=fit(e,g,side=True)
    if x is None:continue
    vals,cov,cont,cvr=x
    for c,(raw,tmp),se,frac in zip(g,vals,np.sqrt(np.diag(cov)),cvr):
     rows.append(dict(group=kind,e=e,c=c,raw=raw,template=tmp,se=se,raw_z=raw/se,template_z=tmp/se,side=cont,covered=frac))
 write('measure.csv',rows)
def decoys():
 rows=[]
 shifts=[0]+[j for j in range(-300,301)if abs(j)>10]
 for kind,groups in [('fresh',fresh()),('air_error',fresh(1.12)),('old',old[1:])]:
  def z(e,g,j):
   a=fit(e,g,j)
   return a if a is not None else np.zeros((len(g),2))
  allz=np.array([[np.vstack([z(e,g,j)for g in groups])for e in visits]for j in shifts])
  for f in (0,1):
   z=allz[:,:,:,f]
   mask=(z!=0).sum((1,2))
   for mode in ('sum','trim','drop_pair'):
    w=z.copy()
    if mode=='trim':
     # Remove largest across-visit contribution separately at every redshift.
     w[np.arange(len(w)),:,w.sum(1).argmax(1)]=0
    if mode=='drop_pair':w[:,:,1:3]=0
    for n in [0,1,2]:
     a=w[:,n] if n<2 else w
     v=a.reshape((len(w),-1)).sum(1)/np.sqrt(a[0].size)
     near=mask[1:]>=mask[0]
     rows.append(dict(group=kind,template=f,variant=mode,visit=visits[n] if n<2 else 'all',score=v[0],coverage=mask[0],ge=int(sum(v[1:]>=v[0])),n=len(shifts)-1,ge_covered=int(sum((v[1:]>=v[0])&near)),n_covered=int(sum(near))))
 write('decoys.csv',rows)
if __name__=='__main__':
 verify();lines();decoys()
