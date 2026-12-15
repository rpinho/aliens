"""End-to-end synthetic replay at actual dimensions and archive offsets."""
from robustness import *
def run():
 rng=np.random.default_rng(7333)
 t=np.array([0,376,750,1135,1518,1880])
 z=rng.normal(size=(6,16,16384))
 k=np.rint(.14*(t[:,None]+x)/df).astype(int)+8192
 for j in range(6):
  z[j,np.arange(16),k[j]]+=12 if j%2==0 else 2
 out,allap,off,picks=compare(z,t,shifts)
 m=inject(allap,off,picks)
 print(out['primary'],m)
 assert m['pass_gate'] and out['primary']['gate']
 # Match the control-window power change to direct insertion across the original y cube.
 for b in (-5500,-5499,-65,64,65,5500):
  v=z[1::2].copy()
  pred,_=separate(z,t,70992297-8192,shifts)
  v[np.arange(3)[:,None],np.arange(16),pred+b]+=2
  measured=ap(v,(pred-8192)*df,d=np.r_[b,shifts[1:]])
  target=picks.sum(1).copy()
  target[:,0]=allap[:,:,np.flatnonzero(off==b)[0]].sum(1)+32
  target[:,abs(shifts-b)<=1]+=32
  assert np.allclose(measured,target)
 print('Direct injection equivalence passed including control overlaps')
if __name__=='__main__':run()
