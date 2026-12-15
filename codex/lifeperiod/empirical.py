from gaps import *
def shape(dx,exposure,dur=.875):
 # Integrate linear ramp edges analytically using a difference of positive-part quadratics.
 def integrated(x):
  d=dur/2;h=.18
  plus=lambda a:np.maximum(a,0)**2/(2*h)
  z=np.clip(x,-d,d)
  return plus(z+d)-plus(z+d-h)-plus(z-d+h)+plus(z-d)
 return (integrated(dx+exposure/2)-integrated(dx-exposure/2))/exposure
def fit(center,y,clean=False,wing=(.6,1.6),q=0):
 # Find quarter with nearest measurement. No stitching across quarter jumps.
 j=np.searchsorted(t,center)
 if not 0<j<len(t):return
 p=part[min((j,j-1),key=lambda j:abs(t[j]-center))]
 sl=slice(*np.searchsorted(t,[center-wing[1],center+wing[1]]))
 ok=(part[sl]==p)&(y[sl]>0)
 if clean:ok&=strict[sl]
 x=t[sl][ok]-center;flux=y[sl][ok];span=width[sl][ok]
 m=abs(x)<.4375+span/2
 if min(np.sum(m&(x<0)),np.sum(m&(x>0)))<7:return
 off=abs(x)>.0+wing[0]
 if min(np.sum(off&(x<0)),np.sum(off&(x>0)))<10:return
 v=x[off];u=flux[off]
 slope=((v-v.mean())@u)/np.sum((v-v.mean())**2)
 y0=u.mean()+slope*(x[m]-v.mean())
 if np.any(y0<=0):return
 s=shape(x[m],span[m])
 baseline=np.median(u)
 return int(p),x[m],flux[m]/y0,s,flux[m]/baseline
def depth(r):
 _,x,rel,h,norm=r
 def k(a,j):return np.dot(a[j],h[j])/np.dot(h[j],h[j])
 return np.array([k(1-rel,j)for j in [x==x,x<0,x>0]])
def model(r):
 p,x,rel,h,norm=r
 sel=np.stack([x==x,x<0,x>0])
 # Conditional on frozen flanking baseline, the finite series is multiplied by each injection.
 profiles=np.stack([np.zeros_like(h),h*.011,h*.004,h*.002,h*-.011,h*(x<0)*.011])
 injected=rel*(1-profiles)
 D=(1-injected)@(sel*h).T/np.sum(sel*h**2,axis=1)
 # Percent of core cadence points retained by fixed-mask rule using flanking linear baseline before/after injection.
 keep=(injected[:,h>.5]>=.999).mean(axis=1)
 return p,D,keep
def run():
 rows=[];ctrl=[];timing=[]
 rng=np.random.default_rng(193384)
 centers=rng.uniform(min(t[k]),max(t[k]),16384)
 for name,y,clean in [('pdc',a,False),('sap',s,False),('strict',a,True)]:
  for i,(l,r)in enumerate(P,start=1):
   n=3 if l<1152 else 2
   for edge,p in enumerate([l,(l+r)/2,r]):
    for wing in [(.6,1.6),(.8,2.5)]:
     z=fit(-n*p,y,clean,wing)
     line=dict(mode=name,window=i,edge=edge,P=p,wing=wing[1],N=0,depth=None,before=None,after=None,rms=None,center_depth=None)
     if z:
      d=depth(z);rel=z[2];h=z[3]
      assert np.allclose(model(z)[1][0],d)
      line.update(N=len(h),depth=d[0],before=d[1],after=d[2],rms=np.sqrt(np.mean((1-rel-h*d[0])**2)),center_depth=1-np.median(rel[h>.9]))
     rows.append(line)
  sim=[model(q) for center in centers if (q:=fit(center,y,clean))]
  parts,d,keep=map(np.asarray,zip(*sim))
  train=(parts%2)==0
  th=max(.005,np.quantile(d[train,0,0],.995,method='higher'))
  lo=d[:,:,1:].min(2);hi=d[:,:,1:].max(2)
  hits=(d[:,:,0]>=th)&(lo>=.5*hi)&(lo>0)
  for i,label in enumerate(['null','depth011','depth004','depth002','bright','half']):
   ctrl.append(dict(mode=name,kind=label,draws=len(centers),covered=len(parts),train=train.sum(),test=sum(~train),threshold=th,fraction_hit=hits[~train,i].mean(),median_depth=np.median(d[~train,i,0]),keep_core=keep[~train,i].mean(),wholly_masked=np.mean(keep[~train,i]==0)))
  obs=next(x['depth']for x in rows if x['mode']==name and x['window']==4 and x['edge']==1 and x['wing']==1.6)
  print(name,'tests',sum(~train),'threshold',th,'Q13 depth',obs,'as deep null',sum(d[~train,0,0]>=obs),'full recover',hits[~train,1].mean(),'false',hits[~train,0].mean())
  for wing in [(.6,1.6),(.8,2.5)]:
   cx=-2*1345.648;q=fit(cx,y,clean,wing)
   # Fixed sample for offset sensitivity, extending to cover all candidate contacts.
   use=(abs(t-cx)<.7)&(y>0)
   ref=(abs(t-cx)>wing[0])&(abs(t-cx)<wing[1])&(y>0)
   if clean:use&=strict;ref&=strict
   x=t[use]-cx;v=t[ref]-cx
   residual=1-y[use]/np.polyval(np.polyfit(v,y[ref],1),x)
   for dt in np.arange(-200,201)*.001:
    h=shape(x-dt,width[use]);amp=(h@residual)/(h@h)
    timing.append(dict(mode=name,wing=wing[1],offset=dt,period=1345.648-dt/2,forecast=T0+2*1345.648-dt,depth=amp,rms=np.sqrt(np.mean((residual-h*amp)**2))))
 write('matched.csv',rows);write('injection.csv',ctrl);write('timing.csv',timing)
if __name__=='__main__':run()
