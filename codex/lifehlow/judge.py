from baseline import *
def model(v,T,D):
 Z=np.column_stack([np.ones(len(D)),D,v])
 z=-speed*T*v
 r=z-Z@np.linalg.lstsq(Z,z,rcond=None)[0]
 assert abs(r@Z).max()<1.e-8
 return r/(r@r)
def signcheck(f):
 n=16384
 rng=np.random.default_rng(712);a=rng.uniform(-1800,1800,(n,1));tail=rng.uniform(-400,400,(n,1));q=rng.uniform(0,1,(n,1))
 y=q*(a-speed*t)*f+tail*sense+rng.uniform(-50,50,(n,1))
 u=model(f,t,sense);true=y@u
 assert np.max(abs(true-q[:,0]))<1.e-10
 assert np.max(abs(model(f,t,sense)-design(f,np.arange(len(t)))['w']))<1.e-11
 flip=(q*(a+speed*t)*f)@u
 assert np.max(abs(flip+q[:,0]))<1.e-10
 return np.max(abs(true-q[:,0]))
def catalog():
 out=[];rng=np.random.default_rng(9203)
 for b in (1,2):
  full,flux,C,H,T,D=path(b)
  bank=np.array([r-np.median(np.delete(C,i,axis=0),axis=0)for i,r in enumerate(C)])
  for k in (1.,.95,.9,.8,.65,.5):
   f=1-k*flux.min()/flux;u=model(f,T,D)
   ctrl=bank[:,:,0]@u
   tp=(ctrl>-.5).mean();fp=(ctrl>.5).mean()
   ok=fp<=.05 and tp>=.85 and len(ctrl)>=30
   angle=None
   if ok:angle=u@(H-np.median(C,axis=0))
   j=rng.integers(len(ctrl),size=32768)
   data=bank[j,:,0]
   for dr in (0,1):
    sel=D==dr;tmp=data[:,sel]
    data[:,sel]=np.take_along_axis(tmp,np.argsort(rng.random(tmp.shape),axis=1),axis=1)
   null=data@u
   out.append(dict(b=b,S=k,n=len(ctrl),fp=fp,tp=tp,shufflefp=(null>.5).mean(),shuffletp=(null>-.5).mean(),ok=int(ok),eta=angle[0]if ok else '',cross=angle[1]if ok else ''))
 save('clock',out)
def run():
 tests=[read(pre+'indiv2')for pre in ('cubic','fourier')];D=srcmonths(2);rows=[];qualify=set()
 for key,f in paths(2):
  check=signcheck(f)
  modes=sorted(set(r['test'] for r in tests[0]if r['test'].startswith(key)))
  assert modes and len(modes) in (1,6)
  for rate,sel in [('all',D),('paired',[q for q in D if 0 in q[1]and 1 in q[1]]),('bright',[q for q in D if q[-1]>=60])]:
   for i,m in enumerate(methods):
    y={s:model(f[e],t[e],sense[e])@Y[:,i,0]for s,e,Y,_ in sel}
    null=np.array(list(y.values()));fp=(null>.5).sum()
    for k in modes:
     rates=[]
     for test in tests:
      sub=[r for r in test if r['test']==k and r['source']in y and r['m']==m]
      assert max(abs(y[r['source']]-float(r['before']))for r in sub)<.00001
      rates.append(sum(float(r['actual'])>.5 for r in sub))
     n=len(sel);ok=n>=30 and fp/n<=.05 and min(rates)/n>=.85
     if ok and k==key+'mid'and rate=='all':qualify.add((m,key))
     rows.append(dict(model=key,mode=k[len(key):],set=rate,m=m,n=n,fp=fp,cubic=rates[0],fft=rates[1],ok=int(ok),strict=int(ok and min(rates)/n>=.95),test_error=check))
 save('gates',rows)
 if qualify:
  s,e,Y,z=astrometry(2,True)[0]
  assert s==ID and len(e)==22
  out=[]
  for key,f in paths(2):
   h=design(f,e)
   for i,m in enumerate(methods):
    if (m,key)not in qualify:continue
    u=model(f,t,sense);a=u@Y[:,i]
    assert np.max(abs(a-h['w']@Y[:,i]))<1.e-9
    selected=[q for q in rows if q['model']==key and q['set']=='all'and q['m']==m]
    allok=all(r['strict'] for r in selected)
    out.append(dict(model=key,m=m,n=len(e),f2011=f[1],f2016=f[6],peak=f.max(),R=h['R'],eta=a[0],cross=a[1],strict_center=next(r['strict']for r in selected if r['mode']=='mid'),strict_tested=int(allok),disfavor=int(allok and a[0]<.5)))
  save('measure',out)
if __name__=='__main__':catalog();run()
