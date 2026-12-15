from core import *
def summary():
 rng=np.random.default_rng(406900)
 errors=[];details=[];shuffled=[]
 A=match();V=bundle(A)
 groups=collections.defaultdict(list)
 for q in V:groups[q['b'],q['mode'],q['method'],q['slope']].append(q)
 for (b,m,t,v),R in sorted(groups.items()):
  x=np.array([r['ratio']for r in R]);n=len(x)
  z=x/np.array([np.median(np.delete(x,j))for j in range(n)])
  # Draw one star's empirical calibration error with replacement. Preserve self-holdout.
  count=65536
  q=z[rng.integers(n,size=count)]
  z0=(q>1.15).mean();z1=(q*1.25>1.15).mean();z2=(q*1.10>1.15).mean()
  good=bool(n>=30 and z0<.05 and z1>=.85)
  lo,hi=np.quantile(np.median(x[rng.integers(n,size=(8192,n))],axis=1),[.005,.995])
  errors.append(dict(b=b,mode=m,method=t,slope=v,n=n,median=np.median(x),lo=lo,hi=hi,q05=np.quantile(z,.05),q95=np.quantile(z,.95),fp=int(np.sum(z>1.15)),fn=int(np.sum(z*1.25<=1.15)),null=z0,inj10=z2,inj25=z1,passed=int(good)))
  for r,w in zip(R,z):details.append(dict(source=r['source'],b=b,mode=m,method=t,slope=v,ratio=w))
  pred=np.array([r['pred']for r in R]);old=np.array([r['old']for r in R])
  i=rng.integers(n,size=count);j=(i+rng.integers(1,n,size=count))%n
  alt=pred[i]/old[j]/np.median(x)
  shuffled.append(dict(b=b,mode=m,method=t,slope=v,n=count,true10=np.mean(abs(z-1)<=.10),shuf10=np.mean(abs(alt-1)<=.10),falsebright=np.mean(alt>1.15)))
 write('gate',errors);write('loo',details);write('mismatch',shuffled)
 # Insist both bands and modes have at least one passing path.
 for b in [1,2]:
  for m in modes: assert any(r['passed'] and r['b']==b and r['mode']==m and r['slope']==0 for r in errors)
 return errors
def tests():
 # Exact power-law passbands, response sign, slope controls, and empirical transfer tests.
 rng=np.random.default_rng(57910);examples=[]
 for b in [1,2]:
  w,z=W[b-1];zz=np.loadtxt('W%d.txt'%b)[:,1]/w
  slopes=rng.uniform(-3,3,8192);amps=rng.uniform(1,80,8192)
  a=np.array([2.45,2.85,2.94,3.12,3.24,3.4,3.53,3.68,3.85,4.03,4.21,4.36,4.43,4.51,4.65,4.74,4.84,4.94,5.0])
  rel=[];alternate=[]
  for amp,s in zip(amps,slopes):
   y=amp*(a/4)**s
   data=np.column_stack([a,y/Q,y/Q*1.25,np.ones(len(a))]);assert supports(data,b)
   u,h=synth(data,b,s);assert abs(h/u-1.25)<1e-10
   exact=np.trapezoid(amp*(np.maximum(w,a.min())/4)**s*zz,w)/np.trapezoid(zz,w)
   rel.append(abs(u/exact-1))
   if len(alternate)<256:alternate.append(abs(synth(data,b,s,'poly')[0]/exact-1))
  assert max(rel)<1e-10
  examples.append(dict(b=b,cases=len(rel),max_relative=max(rel),poly_n=len(alternate),polymax=max(alternate)))
 write('tests',examples)
if __name__=='__main__':tests();summary()
