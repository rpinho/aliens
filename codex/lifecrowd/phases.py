from common import *
def mediangrid(t,y,x):
 w=[]
 for z in x.flat:
  take=np.abs(t-z)<.012
  u=y[...,take]
  val=np.nanmedian(u,axis=-1)
  w.append(np.where(np.isfinite(u).sum(-1)>=8,val,np.nan))
 return np.stack(w,axis=-1).reshape(y.shape[:-1]+x.shape)
def levels(t,y,origin):
 # Independent fits to both wings from each star and pipeline.
 z=t-origin
 k=(abs(z)>.60)&(abs(z)<1.60)
 if min(np.sum(k&(z<0)),np.sum(k&(z>0)))<190:return
 ku=np.isfinite(y[...,k])
 n=ku.sum(-1)
 Z=z[k]
 Y=np.where(ku,y[...,k],0.).astype(float)
 d=(ku*Z**2).sum(-1)*n-(ku*Z).sum(-1)**2
 a=((Y*Z).sum(-1)*n-Y.sum(-1)*(ku*Z).sum(-1))/d
 b=(Y.sum(-1)-a*(ku*Z).sum(-1))/n
 a[n<380]=np.nan
 return a,b
def test(t,y,origin=0,offset=0):
 par=levels(t,y,origin)
 if par is None:return
 a,b=par
 grid=timegrid()+offset/1440
 k=abs(t-origin)<.60
 depth=1-y[...,k]/(a[...,None]*(t[k]-origin)+b[...,None])
 m=mediangrid(t[k]-origin,depth,grid)
 return np.diff(np.mean(m,axis=-1),axis=-1)[...,0]
def score(z,signal):
 return np.sum(z*signal,axis=-1)/np.sum(signal**2)
def run():
 f=np.load('series.npz');t=f['t'];y=f['y'].astype(float)
 print(len(y),'sources. CROWDSAP, FLFRCSAP',f['crowd'],f['frac'])
 expected=test(t,y)[0,1]
 rows=[]
 for mins in [0,-5,5,-15,15,-30,30]:
  a=test(t,y,offset=mins)
  for j,k in enumerate(('SAP','PDC')):
   r=a[:,j];q=r[0];ctrl=r[1:];m=np.isfinite(ctrl).all(1);c=ctrl[m]
   med=np.median(c,axis=0)
   print('offset',mins,k,'delta',np.round(q*100,3),'common',np.round(med*100,3),'corrected',np.round((q-med)*100,3),'controls',len(c),'signs',np.sum(np.all(c*expected>0,axis=1)),'scale>=',sum(score(c,expected)>=score(q,expected)))
   for i,delta in zip(f['tic'],r):rows.append(dict(shift=mins,source=k,tic=i,d55g=delta[0],d55r=delta[1],d81g=delta[2],d81r=delta[3],aligned=int(np.all(delta*expected>0)),projection=score(delta,expected)))
 write('offsets.csv',rows)
 vals=[]
 for day in np.arange(-14,15,.125):
  if abs(day)<2.20 and day!=0:continue
  a=test(t,y,origin=day)
  if a is None:continue
  for j,k in enumerate(('SAP','PDC')):
   r=a[:,j];q=r[0];ctrl=r[1:];m=np.isfinite(ctrl).all(1)
   if not np.all(np.isfinite(q)) or sum(m)<10:continue
   med=np.nanmedian(ctrl[m],axis=0)
   for name,d in [('raw',q),('corrected',q-med)]:vals.append(dict(day=day,source=k,mode=name,controls=m.sum(),d55g=d[0],d55r=d[1],d81g=d[2],d81r=d[3],aligned=int(np.all(d*expected>0)),projection=score(d,expected)))
 write('phases.csv',vals)
 for k,mode in itertools.product(('SAP','PDC'),('raw','corrected')):
  a=[r for r in vals if r['source']==k and r['mode']==mode]
  actual=next(r['projection']for r in a if not r['day'])
  print(k,mode,'phase controls',len(a)-1,'align',sum(r['aligned']for r in a)-1,'projection',round(actual,5),'at least actual',sum(r['projection']>=actual for r in a)-1,'opposite at least',sum(-r['projection']>=actual for r in a))
if __name__=='__main__':run()
