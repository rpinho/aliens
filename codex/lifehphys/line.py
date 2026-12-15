from kernel import *
from itertools import product
def solve_case(mode,method,base,corr,factor,raw,core=False):
 table=read('inputs/contrast.csv')
 y=np.array([float(row['local'])for row in table if row['method']==method])
 yl=(y/(factor*corr)-base)
 yu=(y*factor/corr-base)
 curves=raw
 if core=='cap':
  cap=.50*bb(min(w.min()for w,r in curves),4500)
  return float(piecewise(curves,yl,yu,cap=cap) is not None),cap
 if core=='range':
  curves=[(w[(w>=4.71)&(w<=4.96)],r[(w>=4.71)&(w<=4.96)]) for w,r in raw]
 elif core:
  c=np.array([float(row['um'])for row in read('inputs/bw.csv') if row['d']=='6'])
  curves=[(w,np.where(r>r.max()*.03,r,0)) for w,r in raw]
 q=piecewise(curves,yl,yu)
 if q:
  peak,amp,k=q
  assert np.all(k>0)
  lim=np.max(abs(np.log((base+amp*k)*corr/y)))
  assert lim<=np.log(factor)+1e-8
  EW=amp/bb(peak,4500)
  return peak,EW
 return 0.,0.
def run():
 out=[]
 for mode in ['Cent','Allpix','gauss','broad','lorentz']:
  curves=d6(mode)
  for method in ['aperture','epsf']:
   for base,corr in [(1,1),(1.25,1),(1.5,1),(1,1.2)]:
    for factor in [1.25,1.30,1.25**2]:
     z=[]
     for core in [True,False,'range','cap']:
      z.extend(solve_case(mode,method,base,corr,factor,curves,core))
     out.append(dict(mode=mode,method=method,base=base,gain=corr,tol=factor,core_um=z[0],core_ew=z[1],any_um=z[2],any_ew=z[3],region_um=z[4],region_ew=z[5],accepted_below_cap=z[6]))
 save('line.csv',out)
 rows=[]
 for mode in ['Cent','Allpix']:
  for shifts in product([-.125,0,.125],repeat=3):
   curves=d6(mode,shifts)
   for method in ['aperture','epsf']:
    for factor in [1.25,1.30,1.25**2]:
     z=[]
     for core in [True,False,'range','cap']:
      z.extend(solve_case(mode,method,1,1,factor,curves,core))
     rows.append(dict(mode=mode,method=method,shift1=shifts[0],shift2=shifts[1],shift3=shifts[2],tol=factor,core_um=z[0],core_ew=z[1],any_um=z[2],any_ew=z[3],region_um=z[4],region_ew=z[5],accepted_below_cap=z[6]))
 save('offset.csv',rows)
 for factor in [1.25,1.30,1.25**2]:
  z=[r for r in rows if r['tol']==factor]
  print('in shifted',len(z),factor,'core',sum(r['core_um']>0 for r in z),'any',sum(r['any_um']>0 for r in z))
if __name__=='__main__':run()
