from rates import *
def compare(a,idx,j,bp):
 q={r['source']:r for r in a if int(r['frame'])==idx}
 z={r['source']:r for r in a if int(r['frame'])==j}
 answers={}
 for k in sorted(set(q)&set(z)):
  l,r=q[k],z[k]
  if k not in bp or not bp[k] or abs(float(bp[k])-1.3538151)>.5:continue
  if min(float(l['peak_snr']),float(r['peak_snr']))<=15:continue
  w=[float(g['wavelength'])for g in [l,r]]
  ref=bb(w[0],4500)/bb(w[1],4500)
  answers[k]=np.log([float(l[name])/float(r[name])/ref for name in ['aperture','epsf']])
 return answers
def main():
 out=[]
 bp={r['source_id']:r['bp_rp']for name in ['validation_gaia.csv','larger.csv']for r in read(name)}
 for site in ['validation','controls','candidate']:
  bp[ID]='1.3538151'
  a=read(site+'.csv')
  v,w=(compare(a,0,2,bp),compare(a,1,3,bp))if site=='validation'else (compare(a,1,5,bp),compare(a,3,7,bp))
  k=sorted(set(v)&set(w))
  delta=np.array([w[i]-v[i]for i in k])
  methods=np.array([(w[i]+v[i])/2 for i in k])@np.array([1.,-1.])
  for key,x in [('aperture',delta[:,0]),('epsf',delta[:,1]),('methods',methods)]:
   if site=='candidate':continue
   train,test=np.array_split(x,2)
   center=np.median(train)
   z=test-center
   rng=np.random.default_rng(30798)
   u=rng.choice(z,8192);scramble=rng.choice(test,len(u))-rng.choice(train,len(u))
   for strength in [.05,.14,.20]:
    threshold=np.log1p(strength)*.5
    out.append(dict(site=site,axis=key,ntrain=len(train),ntest=len(test),center_pct=100*np.expm1(center),mdn_abs_pct=100*np.median(abs(np.expm1(z))),p90_abs_pct=100*np.quantile(abs(np.expm1(z)),.90),strength=strength,false=np.mean(u>threshold),power=np.mean(u+2*threshold>threshold),reverse=np.mean(u-2*threshold>threshold),scrambled=np.mean(scramble>threshold)))
  if site=='candidate':
   write('candidate_shift.csv',[dict(aperture=np.expm1(delta[0,0]),epsf=np.expm1(delta[0,1]),aperture_over_epsf=np.expm1(methods[0]))])
 write('stars.csv',out)
if __name__=='__main__':main()
