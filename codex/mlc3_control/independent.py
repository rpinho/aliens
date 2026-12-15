from forecast import *
def best(z):
 piv=np.arange(-512,512)+z.shape[-1]//2
 ans=[]
 for v in np.arange(-30,31)/100.:
  k=np.rint(v*(np.arange(16)-7.5)*dt/df).astype(int)
  a=np.zeros(len(piv))
  for i,shift in enumerate(k):a+=z[i,piv+shift]/4
  j=int(a.argmax());ans.append((a[j],v,j-512))
 return max(ans)
def analyze(cache):
 paths=models();late=json.load(open('late.json'));raw=json.load(open('prior.json'))['cadences'][0]
 f3=np.array([row['f_found']for row in sorted(raw['T4'],key=lambda q:q['scan'])[6:]])
 x=np.round((f3-1926.26953125)*1e6/abs(df))+202660977
 ranks={k:[]for k in paths};err={k:[]for k in paths}
 ids=[]
 for i in range(6):
  p=cache/str(72355+2*i)
  a=np.load(p.with_suffix('.npy'),allow_pickle=False)
  ids.append(dict(id=int(p.name),sha=hashlib.sha256(a.tobytes()).hexdigest()))
  z=standard(a.astype(float));v,d,b=best(z)
  z=np.apply_along_axis(lambda a:np.convolve(a,[1,1,1],'same'),1,z)
  shifts=np.r_[0,np.arange(32,6049,4),-np.arange(32,6049,4)]
  for name,q in paths.items():
   mid=q['mid'][i];s=q['rate'][i]
   c=np.array([8192+int(round(-mid+(j-7.5)*dt*s/df))for j in range(16)])
   assert np.array_equal(c,q['idx'][i])
   if name=='cross':assert mid==2.5*x[i]+2.5
   agg=np.sum([z[j,k+shifts]for j,k in enumerate(c)],axis=0)
   ranks[name].append(agg)
   err[name].append(float(-b-mid))
  print(i+39,'peak',v,d,b,'errors',*[e[-1]for e in err.values()])
 for name,m in ranks.items():
  for group,s in [('all',range(6)),('consistent',[1,2,4,5])]:
   m0=np.array(m)[list(s)].sum(axis=0)
   med=np.median(m0[1:]);A=(m0[0]-med)/np.median(abs(m0[1:]-med))/1.4826022185
   assert abs(A-late[name][group+'_3_0']['score'])<1e-7
   print(name,group,A,'median residual',np.median(abs(np.array(err[name])[list(s)])))
 Path('hashes.json').write_text(json.dumps(ids,indent=2)+'\n')
if __name__=='__main__':
 import sys
 analyze(Path(sys.argv[1]))
