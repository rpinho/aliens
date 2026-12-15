import csv,math
from pathlib import Path
import numpy as np
from scipy.stats import chi2
def get(t):return {x['source_id']:x for x in csv.DictReader(open(t+'.csv'))}
s=get('quality')
for k,r in s.items():
 p,q=get('gaiadr2')[k],get('gaiadr3')[k]
 dr=3600*math.hypot(float(p['dec'])-float(q['dec']),(float(p['ra'])-float(q['ra']))*math.cos(math.radians(float(p['dec']))))
 print(k,'same-ID displacement arcsec',dr)
 assert dr<.01
 if not r['pmra']:continue
 z=np.array([float(r[name])/float(r[name+'_error']) for name in ['parallax','pmra','pmdec']])
 a,b,c=[float(r[n+'_corr']) for n in ['parallax_pmra','parallax_pmdec','pmra_pmdec']]
 C=np.array([[1,a,b],[a,1,c],[b,c,1]])
 print('component standard units',z)
 for i in [0,1]:
  val=z[i:]@np.linalg.solve(C[i:,i:],z[i:]); print('degrees of freedom',3-i,'quadratic form',val,'nominal tail',chi2.sf(val,3-i))
