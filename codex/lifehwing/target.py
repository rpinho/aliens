from judge import *
def go(extract=False):
 A=candidates();F=collect();gate,result,G=gates(A,F)
 eligible={r['limit']for r in gate if r['group']=='main'and r['gate']}
 assert eligible=={.97}
 sims=read('simulations')
 assert len(sims)==2 and all(float(q['false'])<.05 and float(q['detection'])>.8 for q in sims)
 if extract:cut(Path('../raw'),True,True,[5])
 measure(True,True)
 candidate=collect(True)[ID]
 status=[]
 for j in [1,0]:
  z=candidate[candidate[:,2]==j]
  status.append(dict(year=2026-j,n=len(z),lo=z[:,1].min(),hi=z[:,1].max()))
 save('support',status);print(status)
 if not adequate(candidate):return
 out=[];leave=[]
 for r in gate:
  if not (r['gate']and r['limit']in eligible):continue
  c,t,d,k=r['correction'],r['trim'],r['deg'],r['group']
  a=transform(candidate,G if c else None,t)
  if not adequate(a):continue
  f=fit(a,d);den=np.array([r['p0'],r['a0']]);v=np.exp(f)/den
  C=np.exp(result[c,t,d,k]);num=np.sum((C<=v).all(1))
  hit=int(np.max(v)<r['limit'])
  out.append(dict(correction=c,trim=t,deg=d,group=k,n=r['n'],raw_ps=np.exp(f[0]),raw_ap=np.exp(f[1]),ps=v[0],ap=v[1],both=hit,other=num))
  if k!='main':continue
  # Cross-check amplitude translation, time reversal and subsetting leverage.
  b=a.copy();b[:,3:]*=np.exp(.15*b[:,2,None]);assert np.max(abs(fit(b,d)-f-.15))<1.e-9
  b=a.copy();b[:,2]=1-b[:,2];assert np.max(abs(fit(b,d)+f))<1.e-9
  for h in range(len(a)):
   sub=np.delete(a,h,axis=0);q=np.exp(fit(sub,d))/den
   leave.append(dict(correction=c,deg=d,frame=int(a[h,0]),w=a[h,1],ps=q[0],ap=q[1],both=int(q.max()<r['limit']),eligible=int(adequate(sub))))
 save('decisions',out);save('leave',leave)
if __name__=='__main__':go('--extract'in sys.argv)
