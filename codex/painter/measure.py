import json,numpy as np,csv
from pathlib import Path
F0=1814546010.
def dump(f,rows):
 with open(f+'.csv','w') as g:
  w=csv.DictWriter(g,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def load(name):return json.loads(Path(name+'.json').read_text())
arc={**load('archive'),**load('other')}
h={int(k):v for k,v in load('headers').items()}
raw=np.load('spectra.npz')
def normalize(y):
 x=y.astype(float)
 x-=np.median(x,axis=1)[:,None]
 return x/(1.4826*np.median(abs(x),axis=1)[:,None])
z={i:normalize(raw[str(i)]) for i in h}
df=h[38]['step']
mid={i:a['first']+a['step']*a['ch']-F0 for i,a in h.items()}
ts={i:(a['ts']-h[38]['ts'])*86400 for i,a in h.items()}
t={i:(np.array(a['rows'])-7.5)*a['dt'] for i,a in h.items()}
def center(i,f):return np.rint((f-mid[i])/df).astype(int)+3500
def power(i,width=3):
 n=width//2
 return sum(np.roll(z[i],j,axis=1) for j in range(-n,n+1))/np.sqrt(width*len(t[i]))
def search(i):
 eq=power(i)
 ids=np.arange(3500-580,3500+581);ids=ids[abs(mid[i]+df*(ids-3500))<=1600]
 vals=[]
 for r in np.arange(-100,101)*.004:
  indices=ids[:,None]+np.rint(t[i]*r/df).astype(int)
  sc=eq[np.arange(len(t[i])),indices].sum(axis=1)
  j=sc.argmax()
  vals.append((float(sc[j]),float(mid[i]+df*(ids[j]-3500)),float(r)))
 return max(vals,key=lambda a:a[0])
offsets=np.r_[0,np.arange(-3000,-49,5),np.arange(50,3001,5)]
def scores(i,f,width=3,local=0):
 ix=center(i,f)
 indices=ix[None,None,:]+offsets[:,None,None]+np.arange(-local,local+1)[None,:,None]
 assert indices.min()>=width//2 and indices.max()<(7000-width//2)
 return power(i,width)[np.arange(len(t[i])),indices].sum(axis=2)
def predicted(i,found,degree=1):
 jj=[38,40,42] if degree==2 else ([38,40] if i<40 else [40,42])
 p=np.polyfit([ts[j] for j in jj],[found[j][1] for j in jj],degree)
 return np.polyval(p,ts[i]+t[i])
def row(i,model,local,width,x):
 n=len(x)-1;ge=(x[1:]>=x[0]).sum()
 return dict(scan=i,model=model,margin=local,bins=width,score=x[0],n_ge=ge,n=n,rank=(1+ge)/(1+n),max_shifted=x[1:].max())
def run():
 found={i:search(i) for i in [38,40,42,*range(100,107)] if i in h}
 dump('fits',[dict(scan=i,source=h[i]['src'],MJD=h[i]['ts'],offset_Hz=f,drift_Hz_s=r,score=v) for i,(v,f,r) in found.items()])
 rows=[]
 for name,ids in [('interleaved',[39,41,43]),('adjacent',[36,37,44,45])]:
  for degree in [1,2]:
   for width in [3,1,5,9]:
    for local in [0,12]:
     pred={i:predicted(i,found,degree) for i in ids}
     mat=[scores(i,pred[i],width,local) for i in ids]
     for i,m in zip(ids,mat):rows.append(row(i,degree,local,width,m.max(axis=1)))
     rows.append(row(name,degree,local,width,(sum(mat)/np.sqrt(len(mat))).max(axis=1)))
 dump('alternates',rows)
 extra=[]
 for i in h:
  if i>=200:
   _,f,r=found[i-100]
   extra.append(row(i,1,0,3,scores(i,f+r*t[i])[:,0]))
 if extra:dump('holdout',extra)
 return found,rows
if __name__=='__main__':run()
