from score import *
def split(b):
 # Reproduce first method, main bank split in score.py.
 D=srcmonths(b)
 rng=np.random.default_rng(4578+b);n=len(D);N=32768
 _=rng.integers(n,size=N)
 for s,e,y,snr in D:
  for h in [0,1]:_=rng.random((1+N//n,int(np.sum(sense[e]==h))))
 idx=rng.permutation(n)
 ids=np.array([q[0]for q in D])
 return list(ids[idx[:n//2]]),list(ids[idx[n//2:]])
def gate(b):
 tr,te=split(b)
 def getset(m,ids):
  return np.array([[float(q[k])for k in ['eta','disp_u','disp_v']]for q in read(f'field_stats{b}')if q['m']==m and q['source']in ids])
 def score(x):return np.linalg.norm(x[:,1:],axis=1)
 rows=[];summary=[]
 for m in methods:
  a=getset(m,tr);z=getset(m,te)
  lim,rad=np.quantile(a[:,0],.975),np.quantile(score(a),.975)
  if m=='gauss':
   q=next(float(r['threshold'])for r in read(f'floor{b}') if r['m']==m and r['group']=='main')
   assert abs(q-rad)<1.e-5
  N=len(te);f1=(z[:,0]>lim).sum();f2=(score(z)>rad).sum()
  summary.append(dict(b=b,m=m,n=N,eta_cut=lim,rad_cut=rad,fp_eta=f1,fp_rad=f2))
  R=read(f'trialindiv{b}')
  for k in sorted(set(r['test']for r in R)):
   H=[q for q in R if q['m']==m and q['test']==k]
   assert set(q['source']for q in H)<=set(te)
   h=np.array([[float(q[j])for j in ['actual','disp_u','disp_v']]for q in H])
   issep=k.startswith('sep');n=len(h)
   trigger=np.sum(score(h)>rad) if issep else np.sum(h[:,0]>lim)
   fp=f2 if issep else f1
   rows.append(dict(b=b,m=m,test=k,threshold=rad if issep else lim,null_fp=fp,requested=N,n=n,hits=trigger,rate=trigger/N,usable=int(N>=30 and fp/N<.05 and trigger/N>=.85),rejectable=int(N>=30 and fp/N<.05 and trigger/N>.95)))
 save(f'validation{b}',rows);save(f'thresholds{b}',summary)
if __name__=='__main__':
 import injection
 b=int(sys.argv[1]);injection.project(b,True);gate(b)
