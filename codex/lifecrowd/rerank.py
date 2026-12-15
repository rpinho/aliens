from pairs import *
def replay():
 # Independent replay of original comparison-specific reference selection.
 field=list(csv.DictReader(open('field.csv')))
 field.sort(key=lambda r:r['source_id']!=str(ids[0]))
 position=np.array([[float(r[k])for k in ['ra','dec']]for r in field])
 pm=np.array([[float(r[k])for k in ['pmra','pmdec']]for r in field])
 position=position+.00367*pm/scale
 keep=(cKDTree(position*scale).query(position*scale,k=2)[0][:,1]>9)&(np.array([float(r['ruwe'] or 10)for r in field])<1.4)
 sid=np.array([r['source_id']for r in field])[keep]
 lookup={sid:i for i,sid in enumerate(ids[ix])}
 subset=np.array([lookup[k]for k in sid])
 orig=list(csv.DictReader(open('original.csv')))
 q=np.load('ccd.npz')
 calrows=[r for r in orig if r['id'] in q]
 calibration=np.stack([-np.log(q[r['id']][:,:2]/float(r['exposure']))for r in calrows])
 vals=np.full((len(ix),4,2),np.nan)
 for ci,(c,b)in enumerate(itertools.product(cs,bs)):
  sel=(cam==c)&(band==b)&(dt==event)
  y=obs[sel,:,:2]
  valid=(np.isfinite(y).all(2).reshape(2,4,len(ix)).sum(1)>=3).all(0)
  for ap in [0,1]:
   ok=np.array([r['camera']==c and r['band']==b and abs(float(r['BJD'])-T)>.6 for r in calrows])&np.isfinite(calibration[:,0,ap])
   train=calibration[ok,:,ap]
   use=(np.mean(np.isfinite(train),axis=0)>.7)&(g[subset]>10.5)&(g[subset]<13.5)&(abs(col[subset]-col[0])<.85);use[0]=False
   median=np.nanmedian(train,axis=0)
   residual=train-median
   for j in np.where(valid&(sep>9))[0]:
    allowed=use&(subset!=j)
    noise=mad(residual-np.nanmedian(residual[:,allowed],axis=1)[:,None])
    r=np.argsort(np.where(allowed,noise,np.inf))[:min(allowed.sum(),15)]
    assert j not in subset[r] and 0 not in subset[r]
    net=y[:,j,ap]-np.nanmedian(y[:,subset[r],ap]-median[r],axis=1)
    vals[j,ci,ap]=np.nanmedian(net[4:])-np.nanmedian(net[:4])
 old=list(csv.DictReader(open('oldjoint.csv')))
 for r in old:
  z=np.array([float(r[k])for k in ('d55g','d55r','d81g','d81r')])
  new=vals[lookup[r['source']],:,[7,10].index(int(r['radius']))]
  assert np.allclose(z,new,atol=1e-9),(r,new)
 print('independent replication',len(old),'aperture-source rows exactly within 1e-9 of original study')
 W=np.array([float(r[k]) for r in csv.DictReader(open('offsets.csv')) if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0') for k in ('d55g','d55r','d81g','d81r')])
 h=(vals*W[None,:,None]>0).all((1,2))
 rms=np.mean((vals-W[None,:,None])**2,axis=(1,2))**.5
 out=[]
 for i in np.where(np.isfinite(rms))[0]:
  out.append(dict(id=ids[ix[i]],G=g[i],bp_rp=col[i],sep16=sep[i],sep19=nearest[ix[i]],hit=int(h[i]),rms=rms[i],complete=int(np.all(np.isfinite(obs[dt==event,i,:2]))),**{f'k{k}_{a}':vals[i,k,a]for k in range(4)for a in range(2)}))
 write('rerank.csv',out)
 for group,dm,dc in [('strict',1,.5),('broad',2,.85),('all',999,999)]:
  ok=np.isfinite(rms);ok[0]=False
  if group!='all':ok&=(abs(g-g[0])<dm)&(abs(col-col[0])<dc)
  for allobs in (False,True):
   if allobs:ok&=np.all(np.isfinite(obs[dt==event,:,:2]),axis=(0,2))
   print(group,'full' if allobs else '>=3','comparisons',sum(ok),'hits',sum(h&ok),'closer',sum(ok&(rms<=rms[0])))
if __name__=='__main__':replay()
