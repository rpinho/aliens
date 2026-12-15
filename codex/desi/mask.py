from stack import *
def core(x,c):
 j=np.argmin(abs(x.w-c));a=x.profile(c)
 power=np.sum(a[x.v>0]**2)/np.sum(a**2)
 ok=(x.v[j-1:j+2]>0).all() and power>=.9
 return power,int(ok)
def run():
 E=np.load('epochs.npz');report=[];details=[]
 for r in rows:
  if r['cam']!='z':continue
  e=r['exp'];h=r['hp'];l=float(r['line']);p=stats(coadd(h,'Z'),l)['best'];m='Ha' if h=='9048' else 'O3'
  for typ in ('coadd','visit'):
   if typ=='coadd' and any(d['line']==l and d['sample']=='coadd' for d in report):continue
   keep=[]
   for b in 'BRZ':
    if typ=='visit' and e+b+'FLUX' not in E:continue
    x=coadd(h,b) if typ=='coadd' else Spec(D[h+b+'_WAVELENGTH'],*(E[e+b+k] for k in ('FLUX','IVAR','MASK','R')),D[h+b+'_TEMPLATE'])
    for k in [m]+groups[m]:
     c=p*REST[k]/REST[m]
     if x.w[0]+20<c<x.w[-1]-20:
      power,ok=core(x,c);z=x.line(c)[2]
      sample=e if typ=='visit' else 'coadd'
      details.append(dict(line=l,sample=sample,band=b,key=k,wave=c,power=power,keep=ok,snr=z if ok else ''))
      if k!=m and ok:keep.append(z)
   report.append(dict(line=l,sample=sample,covered=len(keep),positive=sum(v>0 for v in keep),zero_masked=sum(keep)/np.sqrt(6),available=sum(keep)/np.sqrt(len(keep))))
 writer('coverage.csv',details);writer('split_clean.csv',report)
if __name__=='__main__':run()
