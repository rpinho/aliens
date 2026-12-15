from gaps import *
from epoch import *
def run():
 out=[];every=np.isfinite(t)
 for i,(l,r)in enumerate(intervals(physical),start=1):
  p=(l+r)/2
  nominal=(l+r)/2
  for n in range(-4,3):
   if n==0:continue
   center=n*p
   if center<t.min()-50 or center>t.max()+50:continue
   if not (center<max(t[k])+.5 or center>min(t[~k])-.5):continue
   if n<0 and center>max(t[k])+.5:continue
   def adjacent(m):
    left=np.flatnonzero(m&(t<center));right=np.flatnonzero(m&(t>center))
    return [left[-1]if len(left)else None,right[0]if len(right)else None]
   start,end=adjacent(physical)
   delta=abs(t-center);radius=.4375+width/2
   q=dict(label=f'G{i:02d}',cycle=n,P=p,bjd=T0+center,midUTC=iso(T0+center),timepoints=np.sum(delta<radius),finiteSAP=np.sum(physical&(delta<radius)),PDC=np.sum(pdc&(delta<radius)),strict=np.sum(strict&(delta<radius)))
   for a,j in zip(('left','right'),[start,end]):
    q[a+'Part']=part[j] if j is not None else None
    q[a+'BJD']=T0+t[j] if j is not None else None
    q[a+'hours']=(delta[j]-width[j]/2)*24 if j is not None else None
   out.append(q)
   assert q['finiteSAP']==0
 write('aliases.csv',out)
def dense():
 # Sensitivity of the fraction of each published interval with complete losses under each rule.
 rows=[]
 for i,(l,r) in enumerate(P,1):
  g=np.linspace(l,r,4001)
  n=3 if l<1152 else 2
  centers=-n*g
  for h in (18,21,24):
   for label,mask in np.load('masks.npz').items():
    y=t[mask&k]
    x=h/48+width[k][0]/2
    count=np.searchsorted(y,centers+x)-np.searchsorted(y,centers-x)
    rows.append(dict(window=i,duration=h,filter=label,zero=np.mean(count==0),min=int(count.min()),median=np.median(count),max=int(count.max()),atleast14=np.mean(count>=14)))
 write('fraction.csv',rows)
if __name__=='__main__':run();dense()
