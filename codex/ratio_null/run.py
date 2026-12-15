from test import *
import csv,json
def read():
 a=json.load(open('input.json'))
 assert [r['scan']for r in a]==[*range(27,33),33,35,37]
 t,x,y=[np.array([r[k]for r in a])for k in ['time_s','f3_mhz','neg8']]
 x=(x-x[0])*1e6/2.835503418452676
 assert np.max(abs(x-np.rint(x)))<1e-6
 return t-t[0],np.rint(x).astype(int),y[0]-y
def sample(t,x,y,mode,seed,n):
 r=np.random.default_rng(seed)
 f=t/t[-1];g=4*f*(1-f)
 if mode.startswith('fixed'):
  start=r.uniform(-.5,.5,(2,n,1));end=r.uniform(-.5,.5,(2,n,1))+np.array([x[-1],y[-1]])[:,None,None]
 else:
  a=np.sort(np.exp(r.uniform(np.log(.025),np.log(.2),(n*2,2))),axis=1)
  dx=a[a[:,1]<=a[:,0]*4][:n].T[:,:,None]*t[-1]/2.835503418452676
  start=r.uniform(-.5,.5,(2,n,1));end=start+dx
 m=r.standard_normal((2,n,1));err=0.
 if mode=='linear':m*=0
 if mode=='double':m*=2
 if mode=='jitter':err=r.normal(0,.4,(2,n,9))
 if mode.endswith('common'):m=.25*m+r.standard_normal((1,n,1))
 if mode.endswith('fractional'):
  d=end-start;m[1]=m[0]*d[1]/d[0]
 a=np.rint(start*(1-f)+end*f+m*g+err).astype(int)
 if mode.startswith('fixed'):assert np.all(a[:,:,-1]==np.array([x[-1],y[-1]])[:,None])
 return a[0],a[1]
def calc(x,y):
 large=np.full((len(x),2),np.inf)
 out={}
 for k in [5,10,20]:
  for a,b in ratios(k):
   if (k==10 and a<=5)or(k==20 and a<=10):continue
   for j,stop in enumerate((9,6)):
    # Endpoint lower bound cannot exceed true minimum. Strict improvement only.
    ok=np.flatnonzero(abs((y[:,stop-1]-y[:,0])*b-(x[:,stop-1]-x[:,0])*a)<large[:,j]*(2*(a+b)))
    if len(ok):large[ok,j]=np.minimum(large[ok,j],need(x[ok,:stop],y[ok,:stop],a,b))
  out[k]=large.copy()
 out[0]=np.stack([need(x[:,:p],y[:,:p],5,2)for p in (9,6)],axis=1)
 return out
def run():
 controls()
 t,x,y=read()
 print('data',x,y)
 obs=calc(x[None,:],y[None,:]);print('observed',obs)
 n=32768;out=[]
 for m,mode in enumerate(['independent','linear','double','jitter','fractional','common','fixed_independent','fixed_fractional','fixed_common']):
  X,Y=sample(t,x,y,mode,134762+m,n)
  result=calc(X,Y)
  for k in [0,5,10,20]:
   if k:
    for j,stop in enumerate((9,6)):
     test=np.min([need(X[:64,:stop],Y[:64,:stop],a,b)for a,b in ratios(k)],axis=0)
     assert np.array_equal(test,result[k][:64,j])
   for choice in ['all','either']:
    def choose(d):return d[:,0]if choice=='all'else d.min(axis=1)
    score=choose(result[k])
    for typ,ref in [('5:2',0),('best',k)]:
     limit=choose(obs[ref])[0];hits=int(sum(score<=limit));p=hits/n
     out.append(dict(model=mode,max_numerator=k,window=choice,target=typ,tol=limit,hits=hits,n=n,frac=p,mcse=np.sqrt(p*(1-p)/n)))
     if choice=='all' and typ=='5:2':print(mode,k,hits,round(p,5),flush=True)
 with open('sensitivity.csv','w')as h:
  w=csv.DictWriter(h,fieldnames=list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
if __name__=='__main__':run()
