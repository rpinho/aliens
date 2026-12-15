"""Companions at fixed redshift. Tests use the same coadd, purely diagnostic."""
from fit import *
REST=dict(O3=5008.24,o3=4960.30,O2a=3727.09,O2b=3729.88,Ha=6564.61,Hb=4862.68,N2=6585.27,n2=6549.86,S2a=6718.29,S2b=6732.67,Ne3=3869.86,Hg=4341.68,Lya=1215.67,CIV=1549.06,HeII=1640.42,CIII=1908.73,MgII=2799.12)
def test():
 out=[]
 for r in {r['hp']:r for r in rows}.values():
  l=float(r['line']);xs=[coadd(r['hp'],b) for b in 'BRZ']
  x=xs['BRZ'.index(r['cam'].upper())]
  for ref in [l,stats(x,l)['best']]:
   a,e,z,_,_=x.line(ref)
   for m in ('O3','o3','O2a','O2b','Ha','Hb','N2','S2a','S2b','Lya','MgII'):
    if REST[m]>l:continue
    factor=ref/REST[m]
    for k,f in REST.items():
     if k==m:continue
     w=f*factor
     for b,y in zip('BRZ',xs):
      if not y.w[0]+20<w<y.w[-1]-20:continue
      amp,err,s,c,d=y.line(w,extra=ref if abs(w-ref)<20 else None)
      rat={'O3o3':1/2.98,'o3O3':2.98}.get(m+k,0)
      out.append(dict(line=l,primary=ref,main=m,redshift=factor-1,secondary=k,w=w,band=b,flux=amp,error=err,snr=s,ratio_sig=(amp-rat*a)/np.hypot(err,rat*e) if rat else ''))
 writer('companions.csv',out)
if __name__=='__main__':test()
