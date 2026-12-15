from flank import *
def run():
 rows=[];details=[];bins=[]
 for key in ['pdc','sap']:
  f=K[key].astype(float);good=(Q<100)&(f>0)&(K['quality']==0)
  candidate=-3*1035.11
  info=np.where((abs(T-candidate)<.75)&good)[0]
  for i in info:details.append(dict(series=key,delta=T[i]-candidate,bjd=T[i]+t0,flux=f[i]))
  for h in [18,21,24]:
   s=candidate+shifts;out=[]
   for offset in [-h/48,-h/48+.18]:
    m=abs(T[info]-s[:,None]-offset)
    j=info[np.argsort(m,axis=1)[:,:3]]
    assert np.max(abs(T[j]-s[:,None]-offset))<.065
    out.append(j)
   a,b=out;obs=np.log(np.mean(f[a],1)/np.mean(f[b],1))
   for name in ([str(h)]if h!=21 else ['21','PDC','SAP']):
    y0=response(a,s,name);y1=response(b,s,name)
    r=np.log(np.mean(f[b]*np.exp(y1),1)/np.mean(f[a]*np.exp(y0),1))
    predicted=y1.mean(1)-y0.mean(1)
    rows.append(dict(series=key,shape=name,max_drop=max(obs),min_pred=min(predicted),minrise=min(r),maxrise=max(r),max_scale=max(obs/predicted),max_minutes=max(abs(T[a]-s[:,None]+h/48).ravel())*1440))
    if name=='21':
     bins.append(dict(series=key,start=T[a[34]].mean()+t0,end=T[b[34]].mean()+t0,measured=obs[34],expected=predicted[34],rise=r[34]))
  for p in [1,2]:
   # Inspection of the motion on other parts of the same declining light curve.
   ix=info[(T[info]-candidate>=-.6)&(T[info]-candidate<.45)]
   print(key,len(ix),'declining pairs',sum(np.diff(f[ix])<0),'largest positive adjacent fractional change',np.max(f[ix[1:]]/f[ix[:-1]]-1))
   break
 write('strict.csv',rows);write('strict_event.csv',details);write('strict_bins.csv',bins)
if __name__=='__main__':run()
