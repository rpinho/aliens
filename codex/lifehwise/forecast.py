from tied import *
def run():
 out=[];grid=[]
 for tol in [.05,.1]:
  joined,dates=grouped('both',1.,tol,0.)
  assert dates[-1]<55000 and dates[:-1].min()>55000
  lo,hi=addmod(*combine(joined),1.,1.25)
  for i in matched(lo,hi):
   def limits(A,x,y):
    return np.maximum(0,((x-A[:,ic[i]]*hi[i])/A[:,iw[i]]).max(1)),((y-A[:,ic[i]]*lo[i])/A[:,iw[i]]).min(1)
   ranges=[limits(A,x,y)for k,A,x,y in joined+[modern(1.,1.25)]]
   l,h=np.array([np.concatenate(g)for g in zip(*ranges)])
   assert len(l)==len(dates)+1 and np.all(l<h+1.e-7)
   q=next(r for r in read('limits.csv')if float(r['tol'])==tol and int(r['T'])==warm[i]and int(r['C'])==cool[i])
   assert np.isclose(l[-1]/h[np.where(dates>55000)[0]].max(),float(q['overpeak']))
   for k in [1.,6.,10.,15.,22.]:
    B=curves(np.array([k]))[:,0]
    out.append(dict(tol=tol,T=warm[i],C=cool[i],micron=k,lo=B[0]+B[iw[i]]*l[-1]+B[ic[i]]*lo[i],hi=B[0]+B[iw[i]]*h[-1]+B[ic[i]]*hi[i]))
 write('envelope.csv',out)
 for t in [.05,.10]:
  for k in [1.,6.,10.,15.,22.]:
   group=[q for q in out if q['tol']==t and q['micron']==k]
   grid.append(dict(tol=t,micron=k,n=len(group),lo=min(q['lo']for q in group),hi=max(q['hi']for q in group)))
 write('ranges.csv',grid)
if __name__=='__main__':run()
