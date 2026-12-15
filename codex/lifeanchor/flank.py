from pre import *
K=np.load('kepler.npz')
T=K['t'];step=.020433598217
Q=K['part'];shifts=np.arange(-34,35)/1000
def response(k,s,name):
 t=T[k]-s[...,None]
 w=step*np.linspace(-.5,.5,21)
 if name in ['PDC','SAP']:
  return tess(t[...,None]+w,'PDCSAP_FLUX'if name=='PDC'else'SAP_FLUX').mean(axis=-1)
 return -np.log1p(-.011*model(t[...,None]+w,float(name)).mean(axis=-1))
def blocks(s,ok,h=21):
 def centered(x):
  i=np.searchsorted(T,x)
  i-=abs(T[i]-x)>abs(T[i-1]-x)
  j=i[:,None]+np.arange(-1,2)
  return j,np.all(ok[j]&(abs(T[j]-x[:,None])<1.55*step),axis=1)
 a,u=centered(s-h/48);b,v=centered(s-h/48+.18)
 return a,b,u&v
def go():
 rng=np.random.default_rng(7026)
 rows=[];report=[]
 for key in ['pdc','sap']:
  f=K[key].astype(float);good=(Q<100)&(f>0)
  t=T[good]
  draws=rng.uniform(t.min()+2,t.max()-2,25000)
  g=good&(K['quality']==0)
  x0=-3*1035.11
  for h in [18,21,24]:
   s=x0+shifts
   a,b,valid=blocks(s,good,h)
   g0,g1,strict=blocks(s,g,h)
   l,r,usable=blocks(draws,g,h)
   l=l[usable];r=r[usable];trials=draws[usable]
   def delta(i,j):return np.log(np.mean(f[i],axis=1)/np.mean(f[j],axis=1))
   null=delta(l,r)
   train=(Q[l[:,0]]%2==0)
   threshold=np.quantile(null[train],.99,method='higher')
   acts=delta(a,b)
   assert np.all(valid)
   for name in ([str(h)]if h!=21 else ['21','SAP','PDC']):
    y0=response(a,s,name);y1=response(b,s,name)
    y=y1.mean(1)-y0.mean(1)
    res=np.log(np.mean(f[b]*np.exp(y1),axis=1)/np.mean(f[a]*np.exp(y0),axis=1))
    additive=(np.mean(f[b],axis=1)-np.mean(f[a],axis=1))/np.median(f[(Q==8)&good])+(np.mean(np.exp(-y0),axis=1)-np.mean(np.exp(-y1),axis=1))
    for i,d in enumerate(shifts):
     rows.append(dict(data=key,shape=name,shift=d,strict=int(strict[i]),measured=acts[i],pred=y[i],required_rise=res[i],additive=additive[i],all_rate=np.mean(-null>=res[i]),threshold=threshold))
    # Independent holdout quarter off-window injection recovery at exact times
    pos=response(l,trials,name);neg=response(r,trials,name)
    def absorb(c):
     return np.log(np.mean(f[l]*np.exp(-c*pos),1)/np.mean(f[r]*np.exp(-c*neg),1))
    base=absorb(0);injected=absorb(1);bad=absorb(-1);weak=absorb(.5)
    assert np.allclose(base,null)
    test=~train
    report.append(dict(data=key,shape=name,n=len(null),strict=int(sum(strict)),ntrain=sum(train),ntest=sum(test),noise=np.mean(base[test]>threshold),power=np.mean(injected[test]>threshold),reverse=np.mean(bad[test]>threshold),half=np.mean(weak[test]>threshold),minrise=min(res),maxrise=max(res),depth_obs_max=acts.max(),pred_min=y.min(),min_add=min(additive),max_null_rise=np.max(-null),control_above=sum(-null>=min(res))))
 write('flank.csv',rows);write('flank_summary.csv',report)
if __name__=='__main__':go()
