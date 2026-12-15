from empirical import *
def validate():
 # Fully independent signed-cycle direct enumeration on random points and near boundaries over the complete prior.
 rng=np.random.default_rng(1306);rows=[]
 for label,mask in [('SAP',physical),('PDC',pdc),('quality',strict),('finiteTime',np.isfinite(t)),('manual',physical&(~k|((quality&256)==0)))]:
  for hours in [18,21,24]:
   ranges=intervals(mask,hours,776,2000)
   x=np.concatenate([rng.uniform(776,2000,8192),ranges.ravel()-1.e-6,ranges.ravel()+1.e-6])
   x=x[(x>776)&(x<2000)]
   u=np.full(len(x),False)
   for l,r in ranges:u|=(x>=l)&(x<=r)
   v=np.zeros(len(x),bool)
   for n in (-5,-4,-3,-2,-1,1,2,3):
    pos=x*n
    z=t[mask]
    j=np.searchsorted(z,pos)
    for q in [np.clip(j,0,len(z)-1),np.clip(j-1,0,len(z)-1)]:
     v|=np.abs(z[q]-pos)<hours/48+width[mask][q]/2
   assert np.array_equal(u,~v)
   sp=intervals(mask,hours)
   rows.append(dict(mode=label,duration=hours,count_776_2000=len(ranges),count_1000_1400=len(sp),tested=len(u),hours_1000_1400=sum((r-l)*24 for l,r in sp)))
 write('independent.csv',rows)
def thresholds():
 masks=np.load('masks.npz')
 rows=[]
 for key in ('q001','h001','m001','strict001','m010','sap','pdc'):
  active=masks[key]
  for i,(l,r)in enumerate(P,start=1):
   n=-3 if l<1152 else -2
   c=n*(l+r)/2
   j=np.flatnonzero(active)
   lo=j[np.flatnonzero(t[j]<c)[-1]]
   hi=j[np.flatnonzero(t[j]>c)[0]]
   maxdur=48*min(c-(t[lo]+width[lo]/2),t[hi]-width[hi]/2-c)
   dur=(t[hi]-t[lo]-width[lo]/2-width[hi]/2)*24
   rows.append(dict(mask=key,window=i,P=(l+r)/2,maxhours=max(0.,maxdur),between_hours=dur,P_gap_center=(t[hi]+t[lo])/2/n,nearest_before=t[lo]+T0,nearest_after=t[hi]+T0))
 write('maskbound.csv',rows)
if __name__=='__main__':validate();thresholds()
