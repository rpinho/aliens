from core import *
from bridge import *
def run():
 A=match();F=samples();O=samples(True)[ID]
 rng=np.random.default_rng(65748)
 out=[];leak=[]
 for season,(l,h) in enumerate([(60700,60950),(60950,61150),(61150,61300),(60700,61300)],1):
  cut=lambda a:a[(a[:,3]>l)&(a[:,3]<h)]
  for b in [1,2]:
   if not supports(cut(O),b):continue
   H=historical(A,b)
   f2024=next(r['flux']for r in H if r['survey']=='neo'and 60318<r['mjd']<60325)
   fpeak=max(r['flux']for r in H)
   for method in ['interp','poly']:
    field=[synth(cut(a),b,0,method)/(Z[b-1]*10**(-.4*A[s][f'w{b}'])) for s,a in F.items()if s in A and supports(cut(a),b)]
    if len(field)<3:continue
    fx=synth(cut(O),b,0,method)
    w,z=W[b-1];last=cut(O)[-1,0]
    for k,r in enumerate(np.array(field).T):
     check=r/np.array([np.median(np.delete(r,i))for i in range(len(r))]);q=check[rng.integers(len(r),size=65536)]
     fp=(q>1.15).mean();inj=(q*1.25>1.15).mean()
     ok=int(len(r)>=30 and fp<.05 and inj>=.85 and (check>1.15).mean()<.05)
     meta=dict(season=season,b=b,mode=modes[k],method=method,n=len(r),median=np.median(r),fp=fp,inj=inj,real_fp=int((check>1.15).sum()),passed=ok)
     if not ok:out.append(dict(**meta,flux='',j2024='',j2019='',stress=''));continue
     f=fx[k]/np.median(r)
     out.append(dict(**meta,flux=f,j2024=f/f2024,j2019=f/fpeak,stress=f*.95/f2024))
     if method=='interp'and b==2:
      missing=z[w>last].sum()*cut(O)[-1,k+1]*Q/np.median(r)
      limit=f-missing
      leak.append(dict(season=season,b=b,mode=modes[k],last=last,tail=z[w>last].sum(),total=f,zero=limit,ratio=limit/f2024,ratio95=.95*limit/f2024,retain=(f2024*1.15/.95-limit)/missing))
 write('seasons',out);write('tails',leak)
if __name__=='__main__':run()
