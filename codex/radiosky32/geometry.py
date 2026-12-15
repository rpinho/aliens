"""Spherical feasibility via an active subset of pairwise rest-frequency inequalities."""
from pathlib import Path
import sys
import numpy as np
def sibling(name):
 p=Path('../'+name)
 if p.is_dir():return p
 p=Path('../../'+name+'/src')
 if p.is_dir():return p
 return Path('../../../outputs/alien-life')/name
sys.path[:0]=[str(sibling(n).resolve())for n in ['radioclock','radiohold','mlc8']]
from ridge import load,DF,DT,x,ridge,cuts
from forecast import site,top,velocity,Time,u,grid,js
from astropy.coordinates import SkyCoord
from scipy.optimize import minimize
from scipy.optimize import linprog
def data():
 t,k,y=load()
 time=Time(57543.10008101852+(t+8*DT)/86400,format='mjd',scale='utc')
 v=velocity(time)
 z=(top.get_gcrs_posvel(time)[0].xyz-site.get_gcrs_posvel(time)[0].xyz).to_value(u.m).T/1000
 return t,k,y,time,v,z
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sphere(A,b):
 # If a spherical cap intersection is nonempty it admits an extreme z attained
 # at a pole, a boundary-circle extremum or a pairwise boundary intersection.
 g=np.array([.201,.373,.083]);g=unit(g)
 w=np.vstack([g,-g])
 if not len(b):return w
 d=np.cross(A,np.cross(A,g))
 valid=np.linalg.norm(d,axis=1)>1e-11
 v=b[valid,None]*A[valid]+np.sqrt(np.maximum(0,1-b[valid,None]**2))*unit(d[valid])
 i,j=np.triu_indices(len(A),1)
 cross=np.cross(A[i],A[j]);mag=np.linalg.norm(cross,axis=1);ok=mag>1e-10
 i=i[ok];j=j[ok];mag=mag[ok]
 p=cross[ok]/mag[:,None]
 base=(b[i,None]*np.cross(A[j],p)+b[j,None]*np.cross(p,A[i]))/mag[:,None]
 h2=1-(base*base).sum(1);keep=h2>=-1e-10
 foot=base[keep]
 plus=p[keep]*np.sqrt(np.maximum(0,h2[keep,None]))
 cand=np.vstack([w,v,foot+plus,foot-plus])
 return cand[(cand@A.T<=b+1e-10).all(1)]
def plane(f,v,z,tol,anchor=None):
 err=np.full(len(f),float(tol))
 if anchor is not None:err[anchor]=0
 i,j=np.where(~np.eye(len(f),dtype=bool))
 a=(f[i]-err[i])[:,None]*v[j]-(f[j]+err[j])[:,None]*v[i]
 rhs=f[j]-f[i]+err[j]+err[i]
 if z is not None:a=np.vstack([a,-z]);rhs=np.r_[rhs,np.zeros(len(z))]
 norms=np.linalg.norm(a,axis=1)
 return a/norms[:,None],rhs/norms
def feasible(a,b):
 if b.min() < -1-1e-10:return None
 keep=b<1
 a=a[keep];b=b[keep]
 active=[]
 for _ in range(len(b)+1):
  cand=sphere(a[active],b[active])
  if not len(cand):return None
  if not len(b):return cand[0]
  slack=cand@a.T-b
  i=np.argmin(slack.max(1));j=np.argmax(slack[i])
  if slack[i,j]<1.1e-10:return cand[i]
  assert j not in active
  active.append(j)
 raise RuntimeError('failed finite constraint loop')
def error(n,f,v,anchor=None):
 scale=1+v@n
 f0=f[0]/scale[0]
 if anchor is not None:f0=f[anchor]/scale[anchor]
 else:
  # largest pair discrepancy after optimizing the one unknown scalar
  e=f-f0*scale
  spread=(e[:,None]*scale[None,:]-e[None,:]*scale[:,None])/(scale[:,None]+scale[None,:])
  f0+=np.max((e-spread.max())/scale)
 return f-f0*scale
def solve(f,v,z,anchor=None,R=np.eye(3)):
 lo,hi=0,5000
 def tryit(tol):
  a,b=plane(f,v,z,tol,anchor)
  n=feasible(a@R,b)
  if n is not None:return R@n
 for _ in range(34):
  mid=(lo+hi)/2
  if tryit(mid) is None:lo=mid
  else:hi=mid
 n=tryit(hi+1e-5)
 assert n is not None and abs(n@n-1)<1e-7
 if z is not None:assert min(z@n)>-1e-7
 e=error(n,f,v,anchor)
 assert abs(max(abs(e))-hi)<1e-4
 return hi,n,e
def independent(n,f,v,z):
 # Solve using a local unit-vector fit in frequency space, with frequencies
 # relative to the first observed point. No pairwise constraints.
 def fun(q):
  x=q[:3]
  e=(f-f[0])-q[3]-(f[0]+q[3])*(v-v[0])@x/(1+v[0]@x)
  return np.r_[q[4]-abs(e),z@x if z is not None else []]
 e=error(n,f,v)
 sol=minimize(lambda q:q[4],np.r_[n,-e[0],abs(e).max()+.01],method='SLSQP',
  constraints=[{'type':'ineq','fun':fun},{'type':'eq','fun':lambda q:q[:3]@q[:3]-1}],
  options={'ftol':1e-9,'maxiter':500})
 assert abs(sol.x[:3]@sol.x[:3]-1)<1e-6 and min(fun(sol.x))>=-1e-5
 return sol.x[4]
def validate():
 t,k,y,time,v,z=data()
 rng=np.random.default_rng(3643);r=unit(rng.normal(size=(4096,3)))
 sim=grid*(1+v@r.T)
 observed=sim+rng.uniform(-.5,.5,sim.shape)*abs(DF)
 perm=rng.permuted(observed,axis=0)
 chirp=observed+t[:,None]*rng.uniform(.10,.30,(1,len(r)))
 def project(a):
  mat=np.c_[np.ones(len(v)),v]
  # Fit unconstrained affine functions of observer velocity, a relaxation of
  # physical Doppler. Any RMS > 2 channels implies no feasible actual fit.
  coeff=np.linalg.lstsq(mat,a,rcond=None)[0]
  rms=np.sqrt(np.mean((a-mat@coeff)**2,axis=0))
  return sum(rms<=2*abs(DF))
 def physical(a):
  return sum(abs(a-sim).max(0)<=2*abs(DF))
 print('4096 known-ray tests',physical(observed),physical(perm),physical(chirp))
 print('relaxed projection passes',project(observed),project(perm),project(chirp))
 assert physical(observed)==4096 and physical(perm)==physical(chirp)==0
 for j in range(64):
  assert feasible(*plane(observed[:,j],v,None,2*abs(DF)))is not None
  assert feasible(*plane(perm[:,j],v,None,2*abs(DF)))is None
 print('direct spherical checks 64 injected and 64 scrambled')
if __name__=='__main__':validate()
