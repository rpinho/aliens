from judge import *
from scipy.optimize import linear_sum_assignment
def cross(a):
 f=a[a[:,2]==1];l=a[a[:,2]==0]
 err=np.abs(f[:,1,None]-l[None,:,1])
 i,j=linear_sum_assignment(np.where(err<=.025,err,1.e3))
 keep=err[i,j]<=.025;i=i[keep];j=j[keep]
 if len(i)<3:return None
 y=np.log(f[i,3:]/l[j,3:]);pos=f[i,1]-l[j,1]
 return y,pos
def verify():
 A=candidates();F=collect();O=collect(True)[ID];out=[];rng=np.random.default_rng(83830)
 old=set(r['source_id']for r in read('validation_gaia'))
 assert not old&set(A)
 assert len(A)==4393 and ID not in A and ID not in F
 assert len(read('field_coverage'))==17 and len(O)==14
 assert len(read('decisions'))>=4 and all(int(q['both'])==0 for q in read('decisions'))
 for c in [0,1]:
  G=gain(F)if c else None
  y,pos=cross(transform(O,G,False))
  control=[]
  for k,a in F.items():
   if abs(A[k]['w2']-10.276)>=1.5:continue
   r=cross(transform(a,G,False))
   if r is None:continue
   control.append(np.median(r[0],axis=0))
  arr=np.array(control)
  v=np.exp(np.median(y,axis=0)-np.median(arr,axis=0))
  for j,label in enumerate(['epsf','aperture']):
   n=len(arr)
   z=np.median(arr[:,j][rng.integers(n,size=(16384,n))],axis=1)
   lo,hi=np.quantile(np.exp(np.median(y[:,j])-z),[.005,.995])
   out.append(dict(method=label,correction=c,pairs=len(y),maxdelta=max(abs(pos)),n=n,ratio=v[j],lo=lo,hi=hi))
 save('cross',out)
if __name__=='__main__':verify()
