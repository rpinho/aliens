from flank import *
# Conditional size of a background recovery at two 3-cadence windows. Max allowed
# signal scale at which no rise is needed (bisection on actual bin averages).
def run():
 out=[];samples=[]
 rng=np.random.default_rng(62867)
 for k in ['pdc','sap']:
  f=K[k].astype(float);good=(Q<100)&(f>0)&(K['quality']==0)
  c=-3*1035.11;ix=np.flatnonzero((abs(T-c)<.8)&good)
  s=c+shifts
  a,b=[ix[np.argsort(abs(T[ix]-s[:,None]-offset),axis=1)[:,:3]]for offset in [-.4375,-.2575]]
  for mode in ['21','PDC','SAP']:
   d0=response(a,s,mode);d1=response(b,s,mode)
   # Hold the TESS transit fixed. Vary allowed background change.
   for limit in [0,.001,.003,.005,.007,.010]:
    left=np.zeros(len(s));right=left+3
    for _ in range(40):
     z=(left+right)/2
     required=(f[b]*np.exp(d1*z[:,None])).mean(1)/(f[a]*np.exp(d0*z[:,None])).mean(1)-1
     assert np.all(np.isfinite(required))
     left=np.where(required<=limit,z,left);right=np.where(required<=limit,right,z)
    out.append(dict(data=k,model=mode,permitted_background_rise=limit,max_allowed_scale=max(left),min_allowed_ceiling=min(left),shifts_allowing_unit=sum(left>=1)))
   # Known transit injected over exactly this dip (each trial evaluated at its own center)
   recovered0=f[a]*np.exp(-d0)*np.exp(d0);recovered1=f[b]*np.exp(-d1)*np.exp(d1)
   assert np.allclose(recovered0,f[a])and np.allclose(recovered1,f[b])
   # A constructed background with cancellation violates monotonicity but reproduces data.
   z=d1[34]
   assert np.allclose((f[b[34]]*np.exp(z))*np.exp(-z),f[b[34]])
   for name,span in [('all',good),('depth',good&(Q==8))]:
    ok=np.flatnonzero(span);x=ok[(T[ok]<T[good].max()-.5)]
    j=np.searchsorted(T,T[x]+.184)
    j-=abs(T[j]-T[x]-.184)>abs(T[j-1]-T[x]-.184)
    matched=good[j]&(Q[x]==Q[j])&(abs(T[j]-T[x]-.184)<.0125)
    if name=='depth':matched&=(f[x]<np.median(f[ok])*.99)
    # threshold drift is an external scenario. No significance assigned.
    use=np.flatnonzero(matched);rise=f[j[use]]/f[x[use]]-1
    score=np.log(f[x[use]]/f[j[use]])
    draw=rng.integers(0,len(s),8192);block=rng.integers(0,len(use),8192)
    predicted=(d1-d0).mean(1)[draw]
    samples.append(dict(data=k,shape=mode,group=name,available=len(use),n=8192,null_over_half=np.mean(score[block]>.5*predicted),injected_over_half=np.mean(score[block]+predicted>.5*predicted),inverted_over_half=np.mean(score[block]-predicted>.5*predicted),actual_shallower=np.mean(score[block]+predicted<=np.log(f[a].mean(1)/f[b].mean(1))[draw])))
 write('ceiling.csv',out);write('dipnoise.csv',samples)
if __name__=='__main__':run()
