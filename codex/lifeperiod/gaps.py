from common import *
from scipy.ndimage import percentile_filter
f=np.load('data.npz');t=f['t'];s=f['sap'].astype(float);a=f['pdc'].astype(float);quality=f['quality'];part=f['part'];width=f['exposure']
k=part<100
physical=(s>0)&np.isfinite(s)
pdc=(a>0)&np.isfinite(a)
strict=physical&pdc&(quality==0)
def local(y,per=50,days=5.):
 # Local 5-day quantile fixed in physical time at each cadence. Restrict to its own quarter.
 r=np.full_like(y,np.nan)
 for q in range(18):
  j=np.flatnonzero((part==q)&(y>0))
  v=t[j];z=y[j]
  lo=np.searchsorted(v,v-days/2);hi=np.searchsorted(v,v+days/2)
  if per==50:u=np.array([np.median(z[l:h])for l,h in zip(lo,hi)])
  else:u=np.array([np.partition(z[l:h],int((h-l)*per/100))[int((h-l)*per/100)] for l,h in zip(lo,hi)])
  r[j]=z/u
 return r
def masks():
 quarter=np.ones(len(a))
 for q in range(18):
  j=(part==q)&pdc
  quarter[j]=a[j]/np.median(a[j])
 med=local(a)
 high=local(a,80)
 return dict(sap=physical,pdc=pdc,strict=strict,q001=pdc&(~k|(quarter>=.999)),m001=pdc&(~k|(med>=.999)),h001=pdc&(~k|(high>=.999)),m010=pdc&(~k|(med>=.99)),strict001=strict&(~k|(med>=.999)))
def intervals(use,hours=21,pmin=1000,pmax=1400,midpoints=False):
 # For cadence t_i=T_i−T0 and order n, intervals of P absolutely precluded under the chosen coverage rule.
 z=np.abs(t[use]);h=hours/48+(0 if midpoints else width[use]/2)
 out=[]
 for n in range(1,int(np.floor((max(z)+1)/pmin))+1):
  q=(z>=pmin*n-1)&(z<=pmax*n+1)
  left=(z-h)[q]/n;right=(z+h)[q]/n
  if not len(left):continue
  i=np.argsort(left)
  left=left[i];end=np.maximum.accumulate(right[i])
  start=np.r_[0,1+np.flatnonzero(left[1:]>end[:-1])]
  last=np.r_[start[1:]-1,len(left)-1]
  out.extend(zip(left[start],end[last]))
 openings=[];edge=pmin
 for l,r in sorted(out):
  if l>edge:openings.append([edge,min(l,pmax)])
  edge=max(edge,r)
  if edge>=pmax:break
 if edge<pmax:openings.append([edge,pmax])
 return np.array(openings).reshape(-1,2)
def gridcheck(use,spans,hours):
 grid=np.arange(1000000,1400001)*.001
 covered=np.zeros(len(grid),bool)
 # Independent direct count by signed orbital phase and closest center, over each cadence family.
 for q in [k,(~k)&(part<175),part>=175]:
  z=t[use&q];h=hours/48+np.median(width[use&q])/2
  for n in ([-2,-3] if q is k else [1]):
   mid=grid*n
   covered|=np.searchsorted(z,mid-h)<np.searchsorted(z,mid+h)
 free=np.zeros(len(grid),bool)
 for l,r in spans:free|=(l<=grid)&(grid<=r)
 assert np.array_equal(free,~covered)
 return sum(free)
def run():
 ms=masks();np.savez_compressed('masks.npz',**ms)
 rows=[];stats=[]
 for name,u in ms.items():
  for lab,scope in [('all',u),('Kepler',u&k),('TESS',u&~k)]:
   for dur in [18,21,24]:
    for midonly in [False,True]:
     sp=intervals(scope,dur,midpoints=midonly)
     if lab=='all'and not midonly: gridcheck(scope,sp,dur)
     ext=intervals(scope,dur,pmin=776,pmax=2000,midpoints=midonly)
     for l,r in ext:
      w=[i+1 for i,(a,b)in enumerate(P)if l<=b and r>=a]
      rows.append(dict(mask=name,dataset=lab,hours=dur,midonly=int(midonly),left=l,right=r,span=r-l,wins='/'.join(map(str,w))))
     stats.append(dict(mask=name,dataset=lab,hours=dur,midonly=int(midonly),n=len(sp),days=np.sum(sp[:,1]-sp[:,0]),full=len(ext),outside=sum(l>1400 or r<1000 for l,r in ext)))
     if lab=='all'and not midonly and dur==21:print(name,'N',len(sp),'days',round(np.sum(sp[:,1]-sp[:,0]),4),'full prior',len(ext),'\n',np.round(sp,6)[:35])
 write('intervals.csv',rows);write('stats.csv',stats)
 report=[]
 for i,(l,r)in enumerate(P,start=1):
  for j,p in enumerate([l,(l+r)/2,r]):
   for n in [-3,-2,1]:
    c=n*p;dx=t-c
    if not t[0]-.4375<c<t[-1]+.4375:continue
    if not (n>0 or c<t[k].max()+.4375):continue
    z=abs(dx)<(.4375+width/2)
    vals=dict(window=i,edge=j,P=p,order=n,center=T0+c,bkjd=T0+c-2454833,closest=min(abs(dx[physical])),cadences=z.sum())
    for name,m in ms.items():vals[name]=(z&m).sum()
    report.append(vals)
 write('windowcheck.csv',report)
if __name__=='__main__':run()
