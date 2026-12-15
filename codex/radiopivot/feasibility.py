from model import *
from itertools import combinations,product
from scipy.optimize import linprog
def main():
 a=design()/sc[None,:,None]
 y=np.r_[hs,dr]/sc
 off=np.r_[bary(tr),(bary(tr+1)-bary(tr-1))/2]/sc
 # There are 3 linear coefficients + 1 radius. Enumerate possible sets
 # of four active residuals with their signs, fixing one sign by symmetry.
 best=np.full((len(a),2),np.inf)
 rhs=np.c_[y,y-off]
 for sel in combinations(range(6),4):
  idx=np.array(sel)
  for signs in product([-1.,1.],repeat=3):
   q=np.tile([1,*signs],(len(a),1))
   mat=np.concatenate([a[:,idx],q[:,:,None]],axis=2)
   ok=abs(np.linalg.det(mat))>1e-14
   v=np.linalg.solve(mat[ok],np.broadcast_to(rhs[idx],(ok.sum(),4,2)))
   val=abs(a[ok]@v[:,:3]-rhs).max(1)
   best[ok]=np.minimum(best[ok],val)
 for j,name in enumerate(['local','stellar']):
  ok=best[:,j]<=2
  q=best[:,j].argmin()
  print(name,'grid best max residual',round(best[q,j],6),'period',round(period[q],4),'passing',sum(ok),'period range',period[ok][[0,-1]].round(3)if ok.any()else [])
  for i in [0,321,1432,q,4095]:
   b=linprog([0,0,0,1],A_ub=np.c_[np.r_[a[i],-a[i]],-np.ones(12)],b_ub=np.r_[rhs[:,j],-rhs[:,j]],bounds=(None,None))
   assert b.success and abs(b.fun-best[i,j])<1e-5
if __name__=='__main__':main()
