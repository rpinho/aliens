from input import *
from gather import P,dp
from itertools import product
from scipy.stats import median_abs_deviation
from functools import lru_cache
@lru_cache
def rows(n):
 table=read(folder/f'cycle{n}.csv')+read(folder/f'base{n}.csv')
 if n==2:table+=read(folder/'tail.csv')
 jd=np.array([float(r['jd'])for r in table]);x=bjd(jd)-T-n*P
 return [(q['observer'],q['band'],int(j),z,float(q['mag']),max(.003,float(q['err'])))for q,j,z in zip(table,jd,x) if q['type'] in ['CCD','DSLR']and q['err']and float(q['err'])>0 and q['mag'][0].isdigit() and abs(z)<=20]
def model(n,limit,omit):
 out=[];dates={};scatter={}
 a=[q for q in rows(n) if abs(q[3])<=limit and q[0]!=omit]
 for w,b in sorted(set(q[:2]for q in a)):
  group=[r for r in a if r[:2]==(w,b)]
  test=[r for r in group if abs(r[3])<.4415+abs(n)*dp]
  if not test:continue
  bl=[r for r in group if abs(r[3])>1.7]
  ref={d:np.median([r[4]for r in bl if r[2]==d])for d in sorted(set(r[2]for r in bl))}
  if len(ref)<3:continue
  med=np.median(list(ref.values()))
  s=median_abs_deviation(list(ref.values()))*1.4826
  dates[(n,w,b)]=ref;scatter[(w,b)]=s
  err=1.2533*max(s,np.median([q[5]for q in bl]))/np.sqrt(len(ref))
  for who,band,day,x,m,e in test:
   out.append(dict(group=(n,w,b),date=(n,w,day),n=n,who=w,band=b,x=x,y=m-med,err=e,base=err,nd=len(ref)))
 for q in out:q['sys']=max(.004,np.median([s for (w,b),s in scatter.items()if w==q['who']]))
 return out,dates
def score(cases,name,seed,mult=1):
 r=sum(cases,[])
 if not r:return dict(name=name,n=0)
 cov=np.diag([q['err']**2 for q in r])
 groups=sorted(set(q['date']for q in r))
 for k,key,m in [('base','group',1),('sys','date',mult)]:
  for z in sorted(set(q[key]for q in r)):
   x=np.array([m*q[k]if q[key]==z else 0 for q in r]);cov+=np.outer(x,x)
 phase=np.linspace(-dp,dp,81)
 delta=np.stack([q['x']-q['n']*np.repeat(phase,3)-np.tile([-.004,0,.004],len(phase))for q in r])
 tpl=-2.5*np.log10(1-.011*np.clip((.4375-abs(delta))/.18,0,1))
 covered=tpl.max(0)>0
 if not covered.any():return dict(name=name,n=len(r),coverage=0)
 tpl=tpl[:,covered]
 w=np.linalg.solve(cov,tpl);size=np.sqrt((w*tpl).sum(0));w/=size
 L=np.linalg.cholesky(cov)
 assert np.allclose(np.linalg.norm(np.linalg.solve(L,tpl),axis=0),size)
 n=8192;u=np.random.default_rng(9847+seed);v=np.random.default_rng(51754+seed)
 cut=np.quantile(np.max(u.normal(size=(n,len(r)))@L.T@w,1),.99)
 z=v.normal(size=(n,len(r)))@L.T@w
 effect=tpl[:,v.integers(0,len(size),n)].T@w
 actual=np.array([q['y']for q in r]);score=(actual@w).max()
 signs=np.array([[p[groups.index(q['date'])]for q in r]for p in product([-1,1],repeat=len(groups))])
 return dict(name=name,n=len(r),dates=len(groups),minbase=min(q['nd']for q in r),coverage=covered.mean(),expected=size.max(),score=score,cut=cut,alarm=np.mean(z.max(1)>=cut),power=np.mean((z+effect).max(1)>=cut),reversed=np.mean((z-effect).max(1)>=cut),strong=np.mean((z+5*effect).max(1)>=cut),injected_lower=np.mean((z+effect).max(1)<=score),signs=len(signs),sign_tail=np.mean(((signs*actual)@w).max(1)>=score-1e-10))
def datescore(r,d):
 ds=sorted(set.intersection(*(set(d[q['group']])for q in r)))
 vals=np.array([[d[q['group']][z]for q in r]for z in ds])
 off=np.array([np.median(q-np.median(np.delete(vals,j,axis=0),axis=0))for j,q in enumerate(vals)])
 actual=np.median([q['y']for q in r])
 y=np.random.default_rng(1783).choice(off,8192)
 effect=-2.5*np.log10(.989)
 return dict(cycle=r[0]['n'],site=r[0]['who'],n=len(r),dates=len(ds),rank=1+sum(off>=actual),as_shallow=sum(off+effect<=actual),positive_bands=sum(v>0 for v in [np.median([q['y']for q in r if q['band']==b])for b in sorted(set(q['band']for q in r))]),bands=len(set(q['band']for q in r)),false_half=np.mean(y>effect/2),power_half=np.mean(y+effect>effect/2))
def main():
 out=[];control=[]
 for label,limit,m,omit in [('main',20,1,''),('double',20,2,''),('short',10,1,''),('noDFS',20,1,'DFS'),('noUJHA',20,1,'UJHA')]:
  tests=[]
  for n in [-1,1,2]:
   if n==2 and label!='main':continue
   r,d=model(n,limit,omit)
   out.append(score([r],label+str(n),len(out),m))
   if n!=2:
    tests.append(r)
    if label=='main':
     for w in sorted(set(q['who']for q in r)):
      control.append(datescore([q for q in r if q['who']==w],d))
  out.append(score(tests,label+'joint',len(out),m))
 write('avscore.csv',out);write('avdates.csv',control)
if __name__=='__main__':main()
