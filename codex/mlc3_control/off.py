from independent import *
def run():
 a=np.load('cutout.npz')
 b=np.load('companion.npz')
 assert a['t'].tolist()==b['t'].tolist()
 t=a['t'];x,_=load();m=x[6:9]
 xx=t[::2];xj=t[:,None]+(np.arange(16)-7.5)*dt
 p,q=np.polyfit(xx,m,1);u,v=np.polyfit(xx,Y[6:],1)
 f3=xj*p+q;f8=xj*u+v;cross=2.5*f3+2.5
 k=2729
 z3,z8=[standard(y['y'].astype(float))for y in (a,b)]
 for j in [1,3,5]:
  def peak(z,center):
   t=z[j,:,center-1200:center+1200]
   assert t.shape==(16,2400)
   return best(t)
  a3=peak(z3,202660977-first);a8=peak(z8,k)
  print(j+33,a3,a8,'5:2 gap',-a8[2]+2.5*a3[2]-2.5)
 for model in (cross,f8):
  idx=k-np.rint(model).astype(int)
  res=score(z8[1::2],idx[1::2])
  print('OFF scores',res)
 print('shared channels',np.maximum(0,3-abs(np.rint(f8)-np.rint(cross)))[1::2].sum(),'/144')
if __name__=='__main__':run()
