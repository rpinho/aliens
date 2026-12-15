from common import *
from pathlib import Path
def split(index):
 used=np.arange(len(index))
 cal=np.zeros(len(index),bool)
 for h in range(2):
  j=np.flatnonzero((ids[index]%2==h)&(index!=0))
  cal[j[ids[index][j].argsort()][::3]]=True
 train=(ids[index]%2==0)&(index!=0)&~cal
 test=(ids[index]%2==1)&(index!=0)&~cal
 assert not (train&test).any()and not cal[0]and index[0]==0
 return train,test,cal
def fit(arr,x,src,cal):
 k=abs(x)<half;off=(abs(x)>.55)&(abs(x)<1.55)
 u=np.where((arr>0)&np.isfinite(arr),arr,np.nan)
 v=u[:,off];z=x[off];ok=np.isfinite(v);n=ok.sum(1)
 xx=np.sum(ok*z,axis=1);zz=np.sum(ok*z*z,axis=1)
 yy=np.nansum(v,axis=1);xy=np.nansum(v*z,axis=1)
 m=(xy*n-xx*yy)/(n*zz-xx*xx);b=(yy-m*xx)/n
 z=x[k];base=b[:,None]+m[:,None]*z
 # Templates in fractional source units. Raw pedestal and sky are not variable star signal.
 q=u[:,k];factor=src[:,k]/base
 value=1-q/base
 reliable=((ok&(x[off]<0)).sum(1)>=8)&((ok&(x[off]>0)).sum(1)>=8)
 active=np.isfinite(value)&np.isfinite(factor)&(factor>0)
 count=active.sum(1);left=(active&(z<0)).sum(1);right=(active&(z>0)).sum(1)
 reliable&=(count>=16)&(left>=4)&(right>=4)
 corrected=value-np.nanmedian(np.where(reliable[cal,None],value[cal],np.nan),axis=0)
 h=lambda a:np.clip((.4375-abs(a))/.18,0,1)
 w=h(z)
 inject=np.array([w*0,w*.011,w*.0055,-w*.011,w*(z<0)*.011,h(z-.30)*.011])
 parts=np.stack([np.ones_like(z),z<0,z>0])
 model=w[None,None,:]*parts[None,:,:]*factor[:,None,:]
 def solve(v):
  pred=v[:,None,:]+inject[None,:,:]*factor[:,None,:]
  usable=active&np.isfinite(v)
  weights=np.where(usable[:,None,:],model,0.)
  num=np.einsum('ijk,imk->ijm',np.nan_to_num(pred),weights)
  den=np.sum(weights**2,axis=2)
  done=reliable&(usable.sum(1)>=16)&((usable&(z<0)).sum(1)>=4)&((usable&(z>0)).sum(1)>=4)
  return np.where(done[:,None,None],num/den[:,None,:],np.nan)
 return np.stack([solve(value),solve(corrected)]),counts(count,left,right)
def counts(count,left,right):return np.stack([count,left,right],axis=1)
def hit(d,th):
 lo=d[...,1:].min(-1);hi=d[...,1:].max(-1)
 return (d[...,0]>=th)&(lo>=.5*hi)&(lo>0)
def sets():
 j=np.flatnonzero(channels==56)
 yield 'accepted',j,np.where(flag[j],np.nan,sap[j]),sap[j]
 yield 'SAP',j,sap[j],sap[j]
 v=np.load('matched.npz');j=v['i'];data=v['v']
 for n,label in enumerate(['calSAP','rawSAP','pedestalSAP','calCore','rawCore','pedestalCore']):
  yield label,j,data[:,n],data[:,n-1 if n in (2,5)else n]
def run():
 # Longitude grid common to all control stars, based on target's barycentric timestamps.
 Ps=np.linspace(1367.3,1368.3,201)
 centers=2458730.164-2454833-2*Ps
 safe=[]
 for center in np.arange(1092.,1173.,.25):
  if np.min(abs(t[manual]-center))>1.56:safe.append(center)
 rows=[];times=[];central=[]
 for name,j,y,signal in sets():
  train,test,cal=split(j)
  q=[fit(y,t-center,signal,cal)for center in np.r_[centers,safe]]
  v=np.stack([z[0]for z in q]);support=np.stack([z[1]for z in q])
  for i,mode in enumerate(['none','median']):
   event=v[:len(Ps),i]
   away=v[len(Ps):,i]
   for label,d in [('allW5',event),('midW5',event[100:101]),('ordinary',away)]:
    train_null=d[:,train,0,0];eligible=np.isfinite(train_null)
    cutoff=max(.0055,np.nanquantile(train_null,.99,method='higher'))if eligible.sum()else np.nan
    valid=d[:,test];N=np.isfinite(valid[:,:,0,0]).sum()
    rng=np.random.default_rng(14066)
    rdraw=rng.integers(len(valid),size=8192)
    sdraw=rng.integers(sum(test),size=8192)
    draws=valid[rdraw,sdraw]
    ok=np.isfinite(draws[:,0,0])
    hits=hit(draws,cutoff)
    rows.append(dict(series=name,correction=mode,range=label,train=sum(train),test=sum(test),cal=sum(cal),threshold=cutoff,valid=N,possible=valid.shape[0]*valid.shape[1],support=ok.mean(),null=hits[:,0].mean(),power=hits[:,1].mean(),conditional_power=np.mean(hits[ok,1]) if ok.any() else np.nan,powerhalf=hits[:,2].mean(),bright=hits[:,3].mean(),onewing=hits[:,4].mean(),shifted=hits[:,5].mean(),null_med=np.nanmedian(valid[:,:,0,0]),null_mad=mad(valid[:,:,0,0]),target_med=np.nanmedian(d[:,0,0,0])))
    if label=='allW5':
     for z,p in enumerate(Ps):
      target=event[z,0,0];nd=support[z,0]
      times.append(dict(series=name,correction=mode,P=p,N=nd[0],left=nd[1],right=nd[2],depth=target[0],early=target[1],late=target[2],targethit=int(hit(target,cutoff)),validtest=np.isfinite(valid[z,:,0,0]).sum(),null=hit(valid[z,:,0],cutoff).sum(),inj=hit(valid[z,:,1],cutoff).sum()))
    if label=='midW5':
     for k in np.flatnonzero(test|(j==0)):
      d0=d[0,k]
      central.append(dict(series=name,correction=mode,id=ids[j[k]],depth=d0[0,0],early=d0[0,1],late=d0[0,2],injected=d0[1,0],accepted=int(hit(d0[0],cutoff)),recovered=int(hit(d0[1],cutoff))))
  print(name,len(j),'train test cal',sum(train),sum(test),sum(cal),'supported target',np.isfinite(event[:,0,0,0]).sum(),flush=True)
 write('recovery.csv',rows);write('period.csv',times);write('central.csv',central)
if __name__=='__main__':run()
