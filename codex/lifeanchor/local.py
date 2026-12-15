from flank import *
def control():
 rows=[];pairs=[];rise=.00489
 for name in ['pdc','sap']:
  f=K[name].astype(float)
  good=(Q<100)&(f>0)&(K['quality']==0)
  normalized=np.zeros(len(T))
  for part in np.unique(Q[good]):
   q=(Q==part)&good
   normalized[q]=f[q]/np.nanmedian(f[q])
  # ~4.41 h spacing, require a measurement within ±18 min
  j=np.flatnonzero(good&(T<T[good].max()-.5))
  i=np.searchsorted(T,T[j]+.184)
  i-=abs(T[i]-T[j]-.184)>abs(T[i-1]-T[j]-.184)
  ok=(abs(T[i]-T[j]-.184)<.0125)&good[i]&(Q[i]==Q[j])
  i=i[ok];j=j[ok]
  for subset,k in [('all',np.ones(len(i),bool)),('atleast1pct',normalized[j]<.99),('depth1to4',(.96<normalized[j])&(normalized[j]<.99)),('q8',Q[j]==8),('q8atleast1pct',(Q[j]==8)&(normalized[j]<.99)),('q8left',(T[j]+3*1035.11>-.7)&(T[i]+3*1035.11<.45))]:
   z=f[i[k]]/f[j[k]]-1
   # supplementary control with non-overlap, at least a day between selected pairs
   use=[];last=-np.inf
   for n,t in enumerate(T[j[k]]):
    if t>last+1:use.append(n);last=t
   rows.append(dict(data=name,subset=subset,n=len(z),up=sum(z>=rise),down=sum(z<=-rise),maxrise=np.max(z),spaced=len(use),spaced_up=sum(z[use]>=rise)))
   if subset=='q8atleast1pct':
    for l,m in zip(j[k],i[k]):pairs.append(dict(series=name,bjd=T[l]+t0,bjd_end=T[m]+t0,flux=normalized[l],change=f[m]/f[l]-1))
 write('local.csv',rows);write('dips.csv',pairs)
if __name__=='__main__':control()
