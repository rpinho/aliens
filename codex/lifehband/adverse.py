from prep import *
def run():
 w,l,h,x,r,o=obs()
 i=np.array([23,12,154,14,88,54,60])
 j=np.array([0,1,7,15,15,15,51])
 m=np.array([23,23,58,58,44,52,58])
 keep=np.unique(np.r_[i,j,m])
 idx=np.full(len(w),-1,int);idx[keep]=np.arange(len(keep))
 assert np.all(x[j].max(1)<x[m].min(1))
 samples=[]
 for z in ['m10','p00','p05']:
  for temp in range(4000,5001,250):
   v=fits.getdata(f'inputs/ck{z}_{temp}.fits')
   u=v['WAVELENGTH'].astype(float)*1.e-4;S=v['g45'].astype(float)*u*u
   model=np.interp(x[keep],u,S)/np.interp(5000/temp,u,S)
   samples.append((z,temp,model))
 grid=[483.34,581.,610.,627.,684.,822.]
 wlaw,*laws=np.loadtxt('inputs/g23.csv',delimiter=',').T
 outputs=[]
 for R,law in zip([2.3,3.1,4,5,5.6],laws):
  k=R*.4*np.log(10)*np.interp(x[keep],wlaw,law)
  assert k.min()>=0
  e=np.linspace(0,.35,3501)
  stack=np.stack([a for z,t,a in samples]+[bb(x[keep],T)/bb(5000/T,T)for T in grid])
  mat=np.zeros((len(stack),len(w),len(e)))
  for u,n in enumerate(keep):
   sel=r[n]>0
   attenuation=np.exp(-e[None,:]*k[u,sel,None])
   mat[:,n,:]=(stack[:,u,sel]*r[n,sel])@attenuation
  def test(S,D,omit=None):
   aa=i if omit is None else i[i!=omit]
   z=(h[aa,None]/S[aa,1:]).min(0)
   ratio=D[j,:-1]/D[m,1:]
   v=(ratio*h[m,None]+z*np.maximum(0,S[j,:-1]-ratio*S[m,1:]))/l[j,None]
   if omit is not None:v=v[(j!=omit)&(m!=omit)]
   return float(v.min(0).max())
  for u,(z,temp,S)in enumerate(samples):
   for d,cap in enumerate(grid):
    a=mat[u];b=mat[len(samples)+d]
    outputs.append(dict(metal=z,T=temp,R=R,cap=cap,bound=test(a,b),omit23=test(a,b,23),omit58=test(a,b,58)))
 save('adverse.csv',outputs)
 for cap in grid:
  rows=[q for q in outputs if q['cap']==cap]
  print(cap,[(k,sum(q[k]<1 for q in rows),max(q[k]for q in rows))for k in ['bound','omit23','omit58']])
if __name__=='__main__':run()
