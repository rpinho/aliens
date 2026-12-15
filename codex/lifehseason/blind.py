from input import *
import direct as D
def colors(a,idx,method):
 left={r['source']:r for r in a if int(r['frame'])==idx}
 right={r['source']:r for r in a if int(r['frame'])==idx+1}
 pairs={}
 for sid in sorted(set(left)&set(right)):
  q,z=left[sid],right[sid]
  if abs(float(q['mjd'])-float(z['mjd']))*86400>1:continue
  if (abs(float(D.G[sid]['bp_rp'])-1.3538151)>.5 or min(float(q['peak_snr']),float(z['peak_snr']))<=15):continue
  w,u=float(q['wavelength']),float(z['wavelength'])
  bb=lambda t:t**-3/np.expm1(14387.76877/t/4500)
  pairs[sid]=float(z[method])/float(q[method])*bb(w)/bb(u)
 return pairs
def getcolors(a,year):
 catalog=json.load(open('raw.json'))
 ix=[j for j,r in enumerate(catalog)if r['d']==3 and r['obs_id'].startswith(str(year))]
 z={}
 for j in ix:
  ap=colors(a,j,'aperture');psf=colors(a,j,'epsf')
  assert ap.keys()==psf.keys()
  for k in ap:z.setdefault(k,[]).append([ap[k],psf[k]])
 x={k:np.mean(np.log(v),axis=0)for k,v in z.items() if len(v)*2>=len(ix)}
 return x,z
def gate():
 D.cut(folder,folder,False,False);D.measure(False,False)
 rows=read('controls.csv')
 out=[]
 for year in [2025,2026]:
  x,z=getcolors(rows,year)
  assert D.ID not in x
  a=np.array(list(x.values()))
  n=len(a)
  if n<15:print('insufficient',year,n);return False
  center=np.median(a,axis=0)
  residual=a-np.array([np.median(np.delete(a,i,axis=0),axis=0)for i in range(n)])
  rng=np.random.default_rng(year)
  s=residual[rng.integers(n,size=8192)]
  fp=lambda y:np.mean((y>np.log(1.5)).all(axis=1))
  out.append(dict(year=year,N=n,ap=np.exp(center[0]),epsf=np.exp(center[1]),false=fp(s),recovery=fp(s+np.log(2)),reverse=fp(s-np.log(2)),scramble=fp(np.c_[s[:,0],rng.permutation(s[:,1])])))
 print(out)
 write('ircheck.csv',out)
 return all(q['false']<.05 and q['recovery']>.9 and q['scramble']<.05 for q in out)
if __name__=='__main__':
 result=gate()
 Path('ircheck.txt').write_text(str(result)+'\n')
