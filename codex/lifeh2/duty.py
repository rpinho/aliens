from times import *
from collections import defaultdict
def main():
 a,t,ok,m,b=data()
 out=[]
 for mode in ['good','detected']:
  groups=defaultdict(list)
  for j,r in enumerate(a):
   if mode=='good'and not ok[j]:continue
   if r['band']!='g'or r['detected']!='1'or float(r['mag_err'])<=0:continue
   if mode!='good' and int(r['quality'])&0x617:continue
   groups[r['camera'],r['field']].append((t[j],float(r['mag']),float(r['mag_err'])))
  pairs=[];ns=0
  for key,g in sorted(groups.items()):
   z=np.array(sorted(g))
   visits=[]
   for v in np.split(z,np.flatnonzero(np.diff(z[:,0])>1/48)+1):
    if len(v)<2 or np.ptp(v[:,0])>1/48:continue
    visits.append(np.median(v,axis=0))
   ns+=len(visits)
   if len(visits)<2:continue
   c,y,err=np.array(visits).T
   for i,d in enumerate(c):
    x=(c-d)*24
    w=np.where((x>=18)&(x<=34))[0]
    if not len(w):continue
    j=w[np.argmin(abs(x[w]-26.09352))]
    pairs.append((d,c[j],y[i]-y[j]))
  for delta in [9.,2.,.5]:
   q=[r for r in pairs if abs((r[1]-r[0])*24-26.09352)<=delta]
   keep=[];used=set()
   for x,z,v in sorted(q,key=lambda r:r[1]):
    if int(x)in used or int(z)in used:continue
    used|={int(x),int(z)};keep.append(v)
   if not q:continue
   y=np.array([r[2]for r in q]);u=np.random.default_rng(888);n=8192
   noise=u.choice(y,n);signal=.8090189643
   out.append(dict(mode=mode,hours=delta,visits=ns,pairs=len(q),distinct_dates=len(keep),bright_max=max(y),fade_max=-min(y),above=sum(y>=signal),above_abs=sum(abs(y)>=signal),abs99=np.quantile(abs(y),.99),half_false=np.mean(noise>signal/2),half_recovery=np.mean(noise+signal>signal/2),reverse=np.mean(noise-signal>signal/2)))
 write('duty.csv',out)
if __name__=='__main__':main()
