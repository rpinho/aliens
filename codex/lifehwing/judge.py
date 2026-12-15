from field import *
from collections import defaultdict
def collect(target=False):
 sources=defaultdict(list)
 for r in read('object'if target else'field'):
  assert (r['source']==ID)==target
  if float(r['peak_snr'])<15:continue
  sources[r['source']].append([int(r['frame']),float(r['wavelength']),float(r['mjd'])<61000,float(r['epsf']),float(r['aperture'])])
 return {k:np.array(sorted(v)) for k,v in sources.items()}
def adequate(a):
 for j in [0,1]:
  r=a[a[:,2]==j,1]
  if len(r)<4 or r.min()>4.05 or r.max()<4.18:return False
 return True
def fit(a,deg,season=True):
 x=np.log(a[:,1]/4.1);p=[x**i for i in range(deg+1)]
 if season:p.append(a[:,2])
 M=np.stack(p,axis=1);Y=np.log(a[:,3:5]);weight=np.ones_like(Y)
 answer=[]
 for j in range(2):
  w=weight[:,j]
  for _ in range(6):
   D=np.sqrt(w);coef=np.linalg.lstsq(M*D[:,None],Y[:,j]*D,rcond=None)[0]
   residual=Y[:,j]-M@coef
   q=max(.01,np.median(abs(residual))*1.4826)
   w=np.minimum(1.,1.5*q/np.maximum(1e-8,abs(residual)))
  if season:
   assert np.linalg.matrix_rank(M)==len(p)
   answer.append(coef[-1])
  else:answer.append(residual)
 return np.stack(answer,axis=-1)
def gain(F):
 off=defaultdict(list)
 for k,a in F.items():
  if len(a)<7:continue
  for i,r in zip(a[:,0],fit(a,2,False)):off[int(i)].append(r)
 return {j:np.exp(np.median(r,axis=0))for j,r in off.items()if len(r)>=20}
def transform(a,G,trim):
 v=a.copy()
 if trim:v=v[(v[:,1]>=3.98)&(v[:,1]<=4.25)]
 if G is not None:
  v=v[np.array([i in G for i in v[:,0]],dtype=bool)]
  if len(v):v[:,3:5]/=np.stack([G[i]for i in v[:,0]])
 return v
def gates(A,F):
 rng=np.random.default_rng(3489702)
 G=gain(F);out=[];result={};sizes=[]
 save('offset',[dict(frame=k,ps=v[0],ap=v[1])for k,v in sorted(G.items())])
 for correction in [0,1]:
  for trim in [0,1]:
   rows={k:V for k,a in F.items()if adequate(V:=transform(a,G if correction else None,trim))}
   use={k:abs(A[k]['w2']-10.276)<1.5 for k in rows}
   groups={'main':sorted(k for k in rows if use[k]),'wide':sorted(rows),'east':sorted(k for k in rows if use[k]and float(A[k]['ra'])>43.54827),'west':sorted(k for k in rows if use[k]and float(A[k]['ra'])<=43.54827)}
   for z,ss in groups.items():sizes.append(dict(correction=correction,trim=trim,group=z,n=len(ss)))
   for deg in [1,2]:
    table={k:fit(a,deg)for k,a in rows.items()}
    for z,keys in groups.items():
     if len(keys)<3:continue
     X=np.array([table[k]for k in keys]);n=len(X)
     median=np.median(X,axis=0)
     q=X-np.array([np.median(np.delete(X,i,axis=0),axis=0)for i in range(n)])
     for limit,inject in [(.98,.96),(.97,.94)]:
      bright=np.exp(q).max(1)
      V=bright[rng.integers(n,size=16384)]
      null=(V<limit).mean();recovery=(V*inject<limit).mean()
      gate=int(n>=30 and null<.05 and recovery>=.80 and (bright<limit).mean()<.05 and (bright*inject<limit).mean()>=.8)
      out.append(dict(correction=correction,trim=trim,deg=deg,group=z,n=n,limit=limit,inject=inject,null=null,recovery=recovery,nfp=int(np.sum(bright<limit)),ninj=int(np.sum(bright*inject<limit)),p0=np.exp(median[0]),a0=np.exp(median[1]),gate=gate))
     result[correction,trim,deg,z]=q
 save('gates',out);save('coverage',sizes)
 return out,result,G
if __name__=='__main__':
 A=candidates()
 if '--extract'in sys.argv:cut(Path('../raw'),False,False,[5])
 measure(False,False)
 rows=collect();gate,result,G=gates(A,rows)
 print([r for r in gate if r['group']=='main'and r['gate']],flush=True)
