"""Offline smoke tests against archived fit summary and regeneration of secondary diagnostics."""
import mask,stack,companion,robustness
from fit import *
def read(name):
 with open(name+'.csv') as f:return list(csv.DictReader(f))
def run():
 E=np.load('epochs.npz')
 saved=read('line_stats');n=0
 for r in rows:
  e=r['exp'];h=r['hp'];b=r['cam'].upper();l=float(r['line'])
  x=Spec(D[h+b+'_WAVELENGTH'],*(E[e+b+k] for k in ('FLUX','IVAR','MASK','R')),D[h+b+'_TEMPLATE'])
  for tag,s in [(e,x),('combined',coadd(h,b))]:
   prev,=[q for q in saved if q['obs']==tag and float(q['line'])==l]
   now=stats(s,l)
   for k,v in now.items():assert np.isclose(v,float(prev[k]),atol=1e-5), (k,v,prev[k])
  n+=1
 print('Verified',n,'individual primary spectra and the corresponding coadds')
 companion.test();stack.run();mask.run();robustness.run()
 out=read('split_clean')
 assert sum(int(q['positive']) for q in out if q['sample']!='coadd' and q['line']!='7847.2')==22
 assert sum(int(q['covered']) for q in out if q['sample']!='coadd' and q['line']!='7847.2')==22
 for q in out:print(q['line'],q['sample'],q['positive']+'/'+q['covered'],round(float(q['zero_masked']),3))
 for q in read('robust'):
  print(q['line'],q['model'],'six-line exceedances',q['n_ge'],'trimmed exceedances',q['n_ge_trim'],'of',q['N'])
  assert int(q['n_ge_trim'])==0 and int(q['n_ge']) in [2,3] and int(q['N'])==1200
if __name__=='__main__':run()
