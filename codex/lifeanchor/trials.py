from readring import *
from pre import tess
ps=np.linspace(-.024,.024,49)
modes=['21','PDC','SAP','18','24']
filters=['gp','rp','ip']
def template(x,name):
 if name in ['PDC','SAP']:return tess(x,'PDCSAP_FLUX'if name=='PDC'else'SAP_FLUX')
 return -np.log1p(-.011*model(x,float(name)))
def center_predict(k,name,duration=1):
 if old[k].all():
  x=mid[k,None]-t0+1035.11+ps[None,:]*(.014/.024)
  return template(x,name)
 x=mid[k,None]-T-ps[None,:]
 return template(x,name)
def baseblocks():
 for ap,m in product(apps,methods):
  y=np.load(ap+'_'+m+'.npz')['val']
  yield ap,m,y,True
 X=rawring()
 for i,ap in enumerate(['ring','correlation','disk']):
  for m in methods:
   y=np.full((len(mid),len(sid)),np.nan)
   rates=X[:,:,i]
   raw=np.where(rates>0,-np.log(rates),np.nan)
   for v in np.unique(visit[~old]):
    k=visit[~old]==v;u=raw[k].copy()
    valid=np.isfinite(u).any(axis=1)
    if valid.sum()<1:continue
    u[valid]=correct(u[valid],m)
    y[visit==v]=u
   yield ap,m,y,False
def partial(k,z,y,nuis='none'):
 # OLS after removing each visit's constant (and alternate covariate) on common target/control cadences.
 v=y[k];t=mid[k]
 q=np.isfinite(v)
 if nuis=='none':
  res=np.where(q,v-np.nanmean(v,axis=0),0.)
  n=q.sum(axis=0)[:,None]
  num=res.T@z
  den=q.T@(z**2)-(q.T@z)**2/np.maximum(n,1)
 else:
  x={'time':t,'air':air[k],'seeing':seeing[k]}[nuis]
  x=(x-np.mean(x))/np.std(x)
  X=np.stack([np.ones(len(t)),x],1)
  G=(X.T[None,:,:]*q.T[:,None,:])@X
  inv=np.linalg.pinv(G)
  proj=(X.T[None,:,:]*q.T[:,None,:])@z
  d=inv@proj
  num=np.nan_to_num(v).T@z-np.einsum('ij,ijk->ik',np.nan_to_num(v).T@X,d)
  den=q.T@(z**2)-np.sum(proj*d,axis=1)
 return num,den
def score(y,keys,predict,nuis='none',par=-1):
 n=np.zeros((len(sid),len(ps)));d=np.zeros_like(n)
 valid=np.ones(len(sid),bool)
 for k,z in zip(keys,predict):
  if par!=-1:
   p=np.zeros_like(k);p[np.where(k)[0][par::2]]=True;k=p;z=z[par::2]
  valid&=np.isfinite(y[k]).mean(axis=0)>=.75
  a,b=partial(k,z,y,nuis)
  n+=a;d+=b
 n[~valid]=np.nan
 return np.where(d>1.e-12,n/d,np.nan),np.sqrt(np.maximum(d[0],0))
def evaluate(rng,lab,a,m,keys,y,name,nuis):
 z=[center_predict(k,name)for k in keys]
 s,amp=score(y,keys,z,nuis)
 use=np.isfinite(s).all(axis=1);use[0]=False
 if not np.isfinite(s[0,24]):return [],[]
 even,odd=[score(y,keys,z,nuis,p)[0][0,24]for p in (0,1)]
 test=dict(label=lab,ap=a,method=m,model=name,detrend=nuis,n=int(sum(k.sum()for k in keys)),stars=sum(use),matched=sum(use&matched),scale=s[0,24],even=even,odd=odd,lo=np.nanmin(s[0]),hi=np.nanmax(s[0]),norm=amp[24],tail=np.sum(s[use&matched,24]>=s[0,24]),mad=mad(s[use&matched,24]))
 rows=[]
 for group in ['matched','all']:
  sel=use&matched if group=='matched'else use
  q0=np.flatnonzero(sel&(parity==0));q1=np.flatnonzero(sel&(parity==1))
  if min(len(q0),len(q1))<6:continue
  cut=max(.5,np.quantile(np.nanmax(s[q0],axis=1),.99,method='higher'))
  # Complete controls across the time series, reused intact for all centers.
  weight=np.bincount(rng.integers(0,len(q1),size=8192),minlength=len(q1))/8192
  FP=np.nanmax(s[q1],axis=1)>cut
  # Each injected signal is projected at its own center. Validity tested by raw reruns.
  testsc=s[q1]
  for i in [0,24,48]:
   if not np.isfinite(s[0,i]):continue
   h=dict(**test,group=group,ntrain=len(q0),ntest=len(q1),offset=ps[i]*(.014/.024 if old[keys[0]].all()else 1),threshold=cut,actual=s[0,i])
   for title,mask in [('false',FP),('signal',testsc[:,i]+1>cut),('half',testsc[:,i]+.5>cut),('reversed',testsc[:,i]-1>cut),('shallow',testsc[:,i]+1<=s[0,i])]:
    h[title]=mask.mean();h[title+'_boot']=weight@mask
   rows.append(h)
 return [test],rows
def groups(y,isold):
 out={}
 if isold:
  for b in filters:
   k=event&old&(band==b)&np.isfinite(y[:,0])
   if k.sum()>=3:out[b]=[k]
 else:
  for v in [13,14,15,16]:
   k=(visit==v)&np.isfinite(y[:,0])
   if k.sum()>=12 and np.ptp(mid[k])>=30/1440:out[str(v)]=[k]
 if len(out)>1:out['2016'if isold else '2025']=sum(out.values(),[])
 return out
def main():
 rng=np.random.default_rng(43098)
 scores=[];stats=[];changes=[];allY={}
 for a,m,y,isold in baseblocks():
  allY[a+'_'+m]=y
  for label,keys in groups(y,isold).items():
   if len(keys)==1:
    k=keys[0];t=mid[k];n=len(t)//3;x=y[k]
    diff=np.nanmedian(x[-n:],axis=0)-np.nanmedian(x[:n],axis=0)
    z=center_predict(k,'21')
    changes.append(dict(label=label,ap=a,method=m,start=t.min(),end=t.max(),n=len(t),delta=diff[0],expected=np.median(z[-n:,24])-np.median(z[:n,24]),mad=mad(diff[matched]),median=np.nanmedian(diff[matched])))
   for name in modes:
    for nuis in ['none','time','air','seeing']if name in ['21','PDC']else ['none']:
     x,v=evaluate(rng,label,a,m,keys,y,name,nuis)
     scores+=x;stats+=v
 write('scale.csv',scores);write('tests.csv',stats);write('delta.csv',changes)
 np.savez_compressed('corrected.npz',**allY)
if __name__=='__main__':main()
