"""Post-hoc check for excessive reliance on scans 39 and 40, grid only."""
from forecast import *
def score(z,q,a):
 k=np.rint(a[:,q]/m.df).astype(int)+8192
 cells=[]
 for j,i in enumerate(q):
  rows,inv=np.unique(k[:,j],axis=0,return_inverse=True)
  power=np.array([sum(z[i,np.arange(16)[:,None],row[:,None]+m.shifts+offset]for offset in [-1,0,1]).sum(0)for row in rows])
  cells.append((power,inv))
 sc=[];passes=[]
 for start in range(0,len(k),64):
  pan=np.array([power[inv[start:start+64]]for power,inv in cells])
  combined=pan.sum(0);s=m.scale(combined)
  rank=(combined[:,1:]>=combined[:,:1]).sum(1)
  sc.extend(s);passes.extend((s>4)&(rank<=15)&(3*(m.scale(pan)>0).sum(0)>=2*len(q)))
 return np.array(sc),np.array(passes)
if __name__=='__main__':
 a=np.load('tracks.npy')[2:]
 z=m.standard(np.load(p/'window.npz')['y'].astype(float))
 (_,x),(_,y),(s,tail)=[score(z,q,a)for q in [*test,test[1][2:]]]
 assert (x.sum(),y.sum(),(x&y).sum())==(10822,204,31)
 for label,idx in [('grid',np.ones(len(a),bool)),('both',x&y)]:
  print(label,'scans 41-44, hits, total, score min/median/max',tail[idx].sum(),idx.sum(),np.percentile(s[idx],[0,50,100]).round(5))
