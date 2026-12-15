from geometry import *
from forecast import directions,projected,m
def assess(y,k):
 # compress repeated row schedules within each scan by exact equality
 tables=[]
 for i in range(len(y)):
  rows,inv=np.unique(k[:,i],axis=0,return_inverse=True)
  power=[]
  for j in range(0,len(rows),64):
   ix=rows[j:j+64,:,None]+8192+m.shifts
   assert ix.min()>0 and ix.max()<16383
   power.append(sum(y[i,np.arange(16)[None,:,None],ix+f] for f in [-1,0,1]).sum(1))
  tables.append((np.vstack(power),inv))
 print('distinct scan schedules',[len(a)for a,_ in tables])
 scores=[];hits=[]
 for j in range(0,len(k),64):
  a=np.array([v[u[j:j+64]]for v,u in tables])
  b=a.sum(0);s=m.scale(b)
  rank=(b[:,1:]>=b[:,:1]).sum(1)
  h=(s>4)&(rank<=15)&(3*(m.scale(a)>0).sum(0)>=2*len(a))
  scores.extend(s);hits.extend(h)
 sc=np.array(scores);hi=np.array(hits)
 for j in [0,1,97,445,3041,len(k)-1]:
  s,c,n,g,sub=m.stats(m.ap(y,k[j]*DF))
  assert abs(s-sc[j])<1e-7 and g==hi[j]
  if not j:print('minimax power',round(s,4),c,n,g,sub.round(3))
 return sc,hi
def main():
 n,d=directions()
 assert len(d)==11452
 all_d=np.vstack([n,d])
 t,k,y,time,v,z=data()
 L=np.arange(19,32)
 center=(k[L]-8192+ridge(cuts(y,k,L,np.zeros(13,int)),1.)[:,0])*DF
 projected_mids=projected(v[L],all_d).T
 residual=projected_mids-center
 active=(z[L]@all_d.T).min(0)>=0
 ok=abs(residual)<=2*abs(DF)
 print('minimax errors',residual[0].round(3),'visible',active[0])
 print('grid visible',sum(active[1:]),'per scan 2-bin agreement',ok[1:].sum(0))
 print('grid jointly within two bins',ok[1:].all(1).sum())
 print('grid absolute maximum errors, Hz 0/50/100',np.percentile(abs(residual[1:]).max(1),[0,50,100]).round(3))
 print('grid signed residual minimum',residual[1:].min(0).round(2))
 print('grid signed residual maximum',residual[1:].max(0).round(2))
 vr=velocity((time[L,None]+x[None,:]*u.s).reshape(-1))
 bins=np.rint(projected(vr,all_d).T.reshape(len(all_d),len(L),16)/DF).astype(int)
 s,h=assess(y[L],bins)
 print('power passes grid, visible',sum(h[1:]),sum(h[1:]&active[1:]))
 print('grid score 0/10/50/90/100',np.percentile(s[1:],[0,10,50,90,100]).round(4))
if __name__=='__main__':main()
