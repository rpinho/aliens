from geometry import *
from forecast import directions,projected,f,C,mask
def main():
 x,d=directions()
 t,k,y,time,v,z=data()
 p=mask+1
 assert np.max(abs(projected(v[p],x)-f))<3.14720
 L=np.arange(19,32)
 ctr=(k[L]-8192+ridge(cuts(y,k,L,np.zeros(13,int)),1.)[:,0])*DF
 sample=(projected(v[L],d)-ctr[:,None]).min(1)
 A,b=plane(C+f[6]-f,v[p],z[p],2*abs(DF),anchor=6)
 assert feasible(A,b)is not None
 out=[]
 for j,i in enumerate(L):
  D=f[6]-ctr[j]
  def valid(bound):
   # D-C*(v[i]-v[7]).n/(1+v[7].n) <= bound
   row=(D-bound)*v[7]-C*(v[i]-v[7])
   w=feasible(np.vstack([A,unit(row)]),np.r_[b,(bound-D)/np.linalg.norm(row)])
   if w is not None:
    assert abs(projected(v[p],w)-f).max()<=2*abs(DF)+1e-5
    assert min(z[p]@w)>=-1e-7
    assert projected(v[i],w)-ctr[j]<=bound+1e-5
   return w
  lo=-500;hi=500
  for _ in range(32):
   mid=(lo+hi)/2
   if valid(mid)is None:lo=mid
   else:hi=mid
  assert sample[j]>=hi-1e-4 and valid(hi+1e-5)is not None
  out.append(hi)
 print('continuous minimum signed discrepancy Hz',np.round(out,4))
 print('finite grid minus continuous minimum Hz',np.round(sample-np.array(out),4))
 print('conditional Doppler scale m/s endpoints',np.round(np.array(out)[[0,-1]]*299792458./C,4))
if __name__=='__main__':main()
