from prep import *
def envelope(x,wt,cap,delta=.0001):
 S,D,k=terms(x,wt,cap)
 # Only a restricted subset of anchors and comparisons gives a valid outer bound.
 inds=sorted(set([0,1,23,12,154,14,88,54,60,15,7,51,58,44,52]))
 i=np.array([23,12,154,14,88,54,60])
 j=np.array([0,1,7,15,15,15,51])
 m=np.array([23,23,58,58,44,52,58])
 assert np.all(x[j].max(1)<x[m].min(1))
 # Extinction attenuation is positive and nonincreasing in E at these samples.
 assert k.min()>=0
 e=np.linspace(0,.35,round(.35/delta)+1)
 def integrate(W,a):
  q=wt[a]>0
  return np.exp(-e[:,None]*k[a,q])@W[a,q]
 def table(W):
  out=np.zeros((len(e),len(x)))
  for r in inds:out[:,r]=integrate(W,r)
  return out
 star=table(S);dust=table(D)
 def constraints(l,h):
  # On [e0,e1], Q(E)=D_j(E)/D_k(E) ≤ D_j(e0)/D_k(e1).
  Q=dust[:-1,j]/dust[1:,m]
  a=(h[i]/star[1:,i]).min(1)
  # U_j=Q*H_m+a*positive_part(S_j−Q*S_m). Valid for all 0≤a*≤a.
  hi=Q*h[m]+a[:,None]*np.maximum(0,star[:-1,j]-Q*star[1:,m])
  return hi/l[j]
 return e,constraints
def run():
 rows=[]
 for kind in ['Cent','Allpix','mono']:
  w,l,h,x,r,o=obs(kind)
  t,d,p,w0,a,f=spectra()
  z=[q for q in read('inputs/summer.csv')if q['detector']=='3']
  add=lambda key:np.array([float(q[key])for q in z])*1.e9*(6.15/206264.806247)**2
  for T in [483.34,555.,581.,600.,610.,615.,620.,625.,627.,628.,630.,684.,822.,1150.]:
   e,solve=envelope(x,r,T)
   for mode in ['joint','aperture','PSF']:
    for factor in [1.25,1.30]:
     lo=l.copy();hi=h.copy()
     if mode=='joint':
      lo[2:]*=1.25/factor;hi[2:]*=factor/1.25
     else:
      y=np.r_[a,add('aperture')]if mode=='aperture'else np.r_[f,add('epsf')]
      lo[2:]=y/factor;hi[2:]=y*factor
     R=solve(lo,hi)
     for E in [.1,.35]:
      j=R[e[1:]<=E+1.e-12]
      rows.append(dict(kind=kind,T=T,mode=mode,factor=factor,emax=E,joint_bound=j.min(1).max(),ir_bound=j[:,2:].min(1).max(),binding_Emin=e[j.min(1).argmax()]))
 save('bound.csv',rows)
if __name__=='__main__':run()
