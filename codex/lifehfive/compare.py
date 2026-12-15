from rates import *
from scipy.sparse import csr_matrix
def profile(d):
 raw=[r for name in ['object.csv','long_object.csv']for r in read(name)]
 a=[]
 for v in d:
  z=v.copy()
  for row in z:
   for j in [0,1]:
    good=[r for r in raw if abs(float(r['mjd'])-row[7])<1e-5 and abs(float(r['wavelength'])-row[j])<1e-5]
    assert len(good)==1
    row[9+j]=float(good[0]['epsf'])
  a.append(z)
 return a
