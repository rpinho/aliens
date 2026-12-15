from score import *
from offset import openpaths
def joint():
 r=[];rng=np.random.default_rng(446581)
 for method in methods:
  if any(method not in openpaths(b)for b in [1,2]):continue
  field=[{s:(e,y[:,methods.index(method)]) for s,e,y,snr in srcmonths(b)} for b in [1,2]]
  objectdata=[srcmonths(b,True)[0]for b in [1,2]]
  for i,b in enumerate([1,2]):
   s,e,y,snr=objectdata[i];field[i][s]=e,y[:,methods.index(method)]
  for shared in [True,False]:
   out={}
   for k in sorted(set(field[0])&set(field[1])):
    E=[q[k][0]for q in field];Y=[q[k][1]for q in field]
    if shared:
     common=np.intersect1d(*E)
     if len(common)<12:continue
     Y=[z[np.searchsorted(e,common)]for z,e in zip(Y,E)]
     E=[common,common]
    mu=[]
    for b,e,z in zip([1,2],E,Y):
     d=design(fractional(b),e)
     mu.append(d['simple']@z)
    out[k]=np.array(mu)
   target=out.pop(ID)
   difference=target[0]-target[1]
   expected=target[:,0].copy()
   expected+=np.array([design(fractional(b),objectdata[b-1][1])['R'] for b in [1,2]])
   disagreement=np.hypot(expected[1]-expected[0],difference[1])
   A=np.stack(list(out.values()))
   D=A[:,0]-A[:,1];radii=np.linalg.norm(D,axis=1)
   n=len(A);shuf=rng.integers(n,size=32768);other=(shuf+rng.integers(1,n,size=len(shuf)))%n
   scrambled=np.linalg.norm(A[shuf,0]-A[other,1],axis=1)
   r.append(dict(m=method,shared=int(shared),n=n,u1=expected[0],u2=expected[1],v1=target[0,1],v2=target[1,1],difference=disagreement,larger=(radii>=disagreement).sum(),median=np.median(radii),q95=np.quantile(radii,.95),shufflemed=np.median(scrambled)))
 save('pair',r)
if __name__=='__main__':joint()
