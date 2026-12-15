"""After inspection, empirical robustness checks on a fixed six-line score."""
from companion import *
groups={'O3':['o3','O2a','O2b','Hb','Hg','Ne3'],'Ha':['o3','O2a','O2b','Hb','Hg','O3']}
def measure(xs,m,p,span=20.01,sub=True,pair=False):
 out={}
 for k in groups[m]:
  c=p*REST[k]/REST[m]
  cand=[b for b in 'BRZ' if b in xs and xs[b].w[0]+span<c<xs[b].w[-1]-span]
  if not cand:return {}
  if len(cand)==2:
   cand.sort(key=lambda b:abs(c-np.mean(xs[b].w)))
  s=xs[cand[0]]
  extra=p*REST['O2b' if k=='O2a' else 'O2a']/REST[m] if pair and k in ('O2a','O2b') else None
  out[k]=s.line(c,subtract=sub,span=span,extra=extra)[2]
 return out
def score(o):
 if len(o)!=6:return np.nan
 return float(np.sum(list(o.values()))/np.sqrt(6))
def run():
 res=[];vals=[];sweep=[]
 for r in {r['hp']:r for r in rows if r['cam']=='z'}.values():
  hp=r['hp'];l=float(r['line']);xs={b:coadd(hp,b) for b in 'BRZ'}
  peak=stats(xs['Z'],l)['best']
  for m in groups:
   def evalat(p,**kw):
    return score(measure(xs,m,p,**kw))
   for tag,k in [('raw',{}),('narrow',{'span':12.01}),('wide',{'span':32.01}),('linear',{'sub':False}),('simultaneous_O2',{'pair':True}),('grid',{})]:
    p=l if tag=='grid' else peak
    v=measure(xs,m,p,**k)
    vals.append(dict(line=l,peak=p,model=m,version=tag,stack=score(v),**dict(zip(['o3','O2a','O2b','Hb','Hg','Ne3_or_O3'],v.values()))))
  ctrl=[]
  for n in range(-625,626):
   if abs(n)<=25:continue
   d=n*.8
   z=[score(measure(xs,m,peak+d)) for m in groups]
   sweep.append(dict(line=l,offset=d,oxygen=z[0],alpha=z[1]))
   if np.isfinite(z).all():ctrl.append((d,*z))
  ctrl=np.array(ctrl)
  mx=np.max(ctrl[:,1:],axis=1)
  for i,m in enumerate(groups):
   v=score(measure(xs,m,peak))
   for rmax in (100,500):
    ok=abs(ctrl[:,0])<=rmax
    a=ctrl[ok,i+1];b=mx[ok]
    res.append(dict(line=l,peak=peak,model=m,range_A=rmax,stack=v,N=len(a),mean=a.mean(),sd=a.std(),n_ge=int(np.sum(a>=v)),n_max2_ge=int(np.sum(b>=v)),max2=b.max(),n_max2_gt3=int(np.sum(b>=3))))
 writer('stacks.csv',vals);writer('shifts.csv',sweep);writer('shift_stats.csv',res)
if __name__=='__main__':run()
