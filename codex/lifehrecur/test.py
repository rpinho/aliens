from assess import *
from stress import stress
def admissible(gates):
 return sorted(set(g['b']for g in gates if g['passed']and g['group']=='bright'))
def prepare(fetch=False):
 if fetch:cut(Path('../raw'),False,False,bands)
 measure(False,False)
 F=source('field');rows=qualify(F);stress(F)
 accepted=admissible(rows)
 print('eligible',accepted,flush=True)
 return accepted,F,rows
def trial(accepted,F,rows,fetch=False):
 if not accepted:return
 if fetch:cut(Path('../raw'),True,True,accepted)
 measure(True,True)
 O=source('object')
 assert set(b for b,s in O)<=set(accepted)
 fields={b:{}for b in accepted};coverage=[];out=[];seasons=[];g=gains(F)
 for b in accepted:
  a=O.get((b,ID),np.empty((0,5)))
  for j in range(3):
   v=a[a[:,3]==j]
   coverage.append(dict(b=b,season=j,n=len(v),lo=v[:,0].min()if len(v)else '',hi=v[:,0].max()if len(v)else '',usable=int(supports(v,b))))
  for correction in [0,1]:
   target=periods(a,b,g if correction else None)
   if not target:continue
   rr=ratios(target,b);T=tables(F,b,correction)
   for r in rows:
    if r['b']!=b or r['correction']!=correction or not r['passed']:continue
    h=r['method'],r['slope'],r['central']
    keys=sorted(k for k in T if r['group']in group(k,b))
    assert len(keys)==r['n']
    M=np.array([T[s][h]for s in keys]);v=rr[h]/np.median(M,axis=0)
    ll=M/np.array([np.median(np.delete(M,i,axis=0),axis=0)for i in range(len(M))])
    positive=int(classify(b,v[None,:])[0])
    cmp=(ll>=v if b==4 else ll<=v if b==5 else abs(ll-1)>=abs(v-1))
    out.append(dict(b=b,correction=correction,group=r['group'],n=len(keys),method=h[0],slope=h[1],central=h[2],raw_ap=rr[h][0],raw_ps=rr[h][1],ap=v[0],ps=v[1],both=positive,other=int(np.sum(cmp.all(1)))))
   if supports(target[2],b):
    for j,z in enumerate(target):
     y=integrate(z,b,'quad',0,1)
     seasons.append(dict(b=b,correction=correction,season=j,ap=y[0],ps=y[1]))
 save('coverage',coverage);save('decisions',out);save('winter',seasons)
 for b in accepted:
  test=[r for r in out if r['b']==b]
  if test:print('band',b,len(test),sum(r['both']for r in test),[(round(min(r[k]for r in test),5),round(max(r[k]for r in test),5))for k in ['ap','ps']])
if __name__=='__main__':
 fetch='--extract'in sys.argv
 yes,F,rows=prepare(fetch)
 if '--controls'not in sys.argv:trial(yes,F,rows,fetch)
