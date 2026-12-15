from match import *
def measure():
 ref=model();out=[]
 for k,site,data,seen,frames in controls():
  def values(f):return np.array([float(seen[j][f])for j in frames]).reshape(2,2).T
  wave=values('wavelength')
  assert np.array_equal(values('detector'),[[3,6],[3,6]])
  assert (np.ptp(values('mjd'),axis=1)<.00001).all()
  near=(abs(wave-[[2.12240,4.80042],[2.22235,4.87009]])<=[.13,.10]).all()
  fit,pred=transfer(data,wave,ref)
  vals={tag:values(tag)for tag in ['aperture','epsf']}
  for tag,f in vals.items():
   assert f.min()>0
   for modelname,ratios in pred.items():
    y=np.log(f[:,0]/f[:,1])
    p=np.log(ratios)
    out.append(dict(site=site,star=k,method=tag,science=modelname,near=int(near),w2=data[4],**fit,
      d3=wave[0,0],d6=wave[0,1],measured=np.mean(y),predicted=np.mean(p),ln_gain=np.mean(p-y),gain2=ratios[0]/np.exp(y[0]),gain4=ratios[1]/np.exp(y[1])))
 write('stars.csv',out);return out
def gates(out):
 rng=np.random.default_rng(40281)
 rows=[];stress=[];cuts=read('models.csv')
 for site in ['outer','local']:
  for method in ['aperture','epsf']:
   for science in ['CK','Planck','slope']:
    group=[q for q in out if (q['site'],q['method'],q['science'])==(site,method,science)]
    for field in ['full','matched','bright']:
     med=np.median([q['w2']for q in group])
     a=[q for q in group if field=='full'or(field=='matched'and q['near'])or(field=='bright' and q['w2']<=med)]
     n=len(a)
     if n<2:continue
     x,y,p=[np.array([q[k]for q in a])for k in ['ln_gain','measured','predicted']]
     assert np.allclose(x,p-y)
     index=rng.integers(n,size=(8192,n));boot=np.median(x[index],axis=1)
     delta=np.log1p(.14);threshold=.5*delta
     z=boot-np.median(x)
     fp=np.mean(z>threshold);tp=np.mean(z+delta>threshold);rev=np.mean(z-delta>threshold)
     scramble=np.median(p[rng.integers(n,size=index.shape)]-y[index],axis=1)-np.median(x)
     ok=bool(fp<.05 and tp>=.90 and n>=20)
     lo,hi=np.exp(np.quantile(boot,[.005,.995]));gain=np.exp(np.median(x))
     state=dict(site=site,method=method,science=science,field=field,n=n)
     rows.append(dict(**state,center=gain,lo=lo,hi=hi,stress_hi=hi*1.05,false=fp,recovery=tp,reverse=rev,scramble=np.mean(scramble>threshold),gate=int(ok)))
     for cut in cuts:
      if cut['method']!=method or cut['mode']!='split' or float(cut['cap'])!=.25:continue
      stress.append(dict(**state,factor=float(cut['factor']),gate=int(ok),possible=int(hi>=float(cut['min_ratio'])),possible05=int(hi*1.05>=float(cut['min_ratio'])),supported=int(lo>=float(cut['verified_ratio'])),supported05=int(lo*.95>=float(cut['verified_ratio']))))
 write('summary.csv',rows);write('stress.csv',stress)
if __name__=='__main__':gates(measure())
