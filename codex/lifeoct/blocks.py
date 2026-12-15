from test import *
def permute(rows):
 rng=np.random.default_rng(1739)
 obs=sorted(set(r['group'].split('_')[0]for r in rows))
 idx=np.arange(len(rows));t,y,s,h=np.array([[float(r[i])for i in ['t','delta','sigma','base_err']]for r in rows]).T
 keys=[r['group'] for r in rows];night=[(g.split('_')[0],r['night'])for g,r in zip(keys,rows)]
 cov=np.diag(s*s)
 for i in idx:
  for j in idx:cov[i,j]+=(night[i]==night[j])*.004**2+(keys[i]==keys[j])*h[i]*h[j]
 x=np.clip((.4375-abs(A[:,None]-t))/.18,0,1)
 model=-2.5*np.log10(1-.011*x)
 W=np.linalg.solve(cov,model.T);w=np.sqrt((W*model.T).sum(0));Q=W/np.where(w>0,w,1)
 groups=sorted(set(night));signs=np.array([[1 if (j>>i)&1 else -1 for i in range(len(groups))] for j in range(2**len(groups))])
 blocks=np.stack([y[[q==k for q in night]]@Q[[q==k for q in night]]for k in groups])
 print('all sign assignments',len(signs),'at least as high',sum((signs@blocks).max(1)>=(y@Q).max()-1e-8))
 # Permute the common signed, standardized nightly residual across nights within observer.
 # Keep every within-night deviation fixed. Single-night groups are not permuted.
 means=[];contrib=[]
 for name in groups:
  j=[q==name for q in night];means.append(np.median(y[j]/s[j]));contrib.append(s[j]@Q[j])
 means=np.array(means);scr=np.tile(means,(8192,1))
 for who in obs:
  j=np.flatnonzero([q[0]==who for q in groups]);scr[:,j]=means[j][rng.random((len(scr),len(j))).argsort(1)]
 sham=y@Q+(scr-means)@np.array(contrib)
 print('night permutation >= peak',sum(sham.max(1)>=(y@Q).max()-1e-9),'of',len(sham))
permute(read('epochs.csv'))
