"""Offline checks. Run from here with Python and NumPy."""
from measure import *
from independent import alternate
from physical import physical,separation
from broad import run_broad
def main():
 assert len(h)==len(arc)==17
 for i,a in h.items():
  info=arc[str(i)]
  assert info['target'].upper()==a['src'].upper()
  assert abs(a['ra']*15-info['ra'])<1e-5 and abs(a['decl']-info['decl'])<1e-5
  assert a['step']==df and abs(a['dt']-18.253611008)<1e-7
  assert abs(mid[i])<=abs(df)/2
  assert abs(a['ts']-info['mjd'])*86400<1.1
  assert z[i].shape==(len(a['rows']),7000) and np.isfinite(z[i]).all()
 fo,rr=run();fits,off=alternate();phys=physical();wide=run_broad()
 def counts(model,width):
  return [r['n_ge'] for r in rr if r['model']==model and r['bins']==width and r['margin']==0]
 assert counts(1,3)==[0,2,302,0,646,457,1155,682,1007]
 assert counts(2,3)[:4]==[16,6,13,0]
 assert [r['at_least'] for r in off]==[0,0,77,0]
 assert [r['n_consistent'] for r in fits]==[16,16,12]
 assert all(abs(q['offset']-fo[q['scan']][1])<3.1 for q in fits)
 assert all(fo[i][0]<8 for i in range(100,107))
 assert [r['n_ge'] for r in wide if r['phase']=='all']==[0,5,1330,0,25,0,0,0,5,1361,0,21,0,0]
 assert abs(phys[0]['delta_hz'])-phys[0]['max_hz']>28
 assert abs(fits[1]['offset']-fits[0]['offset'])-phys[0]['max_hz']>28
 assert np.allclose([separation(38,i) for i in (39,41,43)],[4.22516,3.92070,2.45451],atol=1e-5)
 print('OFF ranks reproduced. At least as high among 4096 shifts: 0, 5, 1330. Pooled without first: 25.')
 print('No adjacent extension. No sparse HIP 22044 score exceeded 8. Stationary-source discrepancy reproduced.')
if __name__=='__main__':main()
