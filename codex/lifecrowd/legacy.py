from pairs import *
def oldrefs():
 field=list(csv.DictReader(open('field.csv')))
 field.sort(key=lambda r:r['source_id']!='2081900940499099136')
 p=np.array([[float(r[k])for k in ['ra','dec']]for r in field])
 pm=np.array([[float(r[k])for k in ['pmra','pmdec']]for r in field])
 p=p+3.67*pm/1000/scale
 keep=(cKDTree(p*scale).query(p*scale,k=2)[0][:,1]>9)&(np.array([float(r['ruwe'] or 10)for r in field])<1.4)
 osid=np.array([r['source_id']for r in field])[keep]
 ind={sid:i for i,sid in enumerate(ids[ix])}
 s=np.array([ind[k]for k in osid])
 assert ids[ix[s[0]]]=='2081900940499099136'
 rows=list(csv.DictReader(open('original.csv')))
 f=np.load('ccd.npz')
 rows=[r for r in rows if r['id'] in f]
 sub=np.stack([-np.log(f[r['id']][:,:2]/float(r['exposure']))for r in rows])
 old={};mids={};diff=[]
 for ci,(c,b)in enumerate(itertools.product(cs,bs)):
  for ap in [0,1]:
   y=sub[:,:,ap]
   ok=np.array([r['camera']==c and r['band']==b and abs(float(r['BJD'])-T)>.6 for r in rows])&np.isfinite(y[:,0])
   sel=(np.mean(np.isfinite(y[ok]),axis=0)>.7)&(g[s]>10.5)&(g[s]<13.5)&(abs(col[s]-col[0])<.85);sel[0]=False
   center=np.nanmedian(y[ok],axis=0)
   zp=y-center
   noise=mad((zp-np.nanmedian(zp[:,sel],axis=1)[:,None])[ok])
   refs=np.argsort(np.where(sel,noise,np.inf))[:min(sel.sum(),15)]
   old[ci,ap]=s[refs];mids[ci,ap]=dict(zip(s[refs],center[refs]))
   for j,r in enumerate(rows):
    if r['date'][:10]!=event or r['camera']!=c or r['band']!=b:continue
    k=next(k for k,t in enumerate(seq)if t['id']==int(r['id']))
    norm=obs[k,s,ap]-y[j]
    diff.append(np.nanmax(abs(norm)))
    assert norm[0]==0 and np.nanmax(abs(norm[refs]))==0
 assert max(diff)==0
 return old,mids
def run_factor():
 rr,mids=oldrefs()
 target=list(csv.DictReader(open('pixel_changes.csv')))
 e=next(r for r in csv.DictReader(open('offsets.csv'))if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0'))
 w=np.array([float(e[k])for k in ('d55g','d55r','d81g','d81r')])
 rng=np.random.default_rng(73403)
 vals=[];summary=[];sets=[]
 # Same bootstrap star priority for both apertures within each band and camera.
 random=np.empty((4096,4,2,2));originals=np.full((4,2,len(ix)),np.nan)
 for ci,(c,b)in enumerate(itertools.product(cs,bs)):
  sel=(cam==c)&(band==b)
  y=obs[sel&(dt==event),:,:2]
  valid=(np.isfinite(y).all(2).reshape(2,4,len(ix)).sum(1)>=3).all(0)
  y=np.where(np.isfinite(y).all(2)[:,:,None],y,np.nan)
  new=np.flatnonzero(seed&valid)
  allrefs=new[rng.random((4096,len(new))).argsort(1)[:,:15]]
  for ap in [0,1]:
   a=obs[sel&(dt==event),:,ap]
   baseline=np.nanmedian(obs[sel&(dt!=event),:,ap],axis=0)
   old=rr[ci,ap];orig=baseline.copy()
   orig[old]=[mids[ci,ap][r]for r in old]
   def change(x,axis=0):return np.nanmedian(x[4:],axis=axis)-np.nanmedian(x[:4],axis=axis)
   for kind,ind,cent,rate in [('old',old,orig,a),('new',new,baseline,y[:,:,ap])]:
    centered=rate-cent
    first=change(rate-np.nanmedian(centered[:,ind],axis=1)[:,None])
    second=change(rate)-np.nanmedian(change(rate[:,ind]))
    vals.append(dict(camera=c,band=b,radius=(7,10)[ap],refs=kind,nrefs=len(ind),nvalid_center=np.isfinite(cent[ind]).sum(),frame_first=first[0],visit_first=second[0]))
    if kind=='old':
     val=next(float(r['change'])for r in target if r['date']==event and (r['camera'],r['band'],r['aperture'])==(c,b,str((7,10)[ap])))
     assert np.isclose(first[0],val,atol=1e-9)
     for j in ind:first[j]=change(rate[:,j]-np.nanmedian(centered[:,ind[ind!=j]],axis=1))
     originals[ci,ap,valid]=first[valid]
    for j in ind:sets.append(dict(camera=c,band=b,radius=(7,10)[ap],refs=kind,id=ids[ix[j]]))
   z=y[:,:,ap]
   zp=np.nanmedian((z-baseline)[:,allrefs],axis=-1)
   random[:,ci,ap,0]=change(z[:,0,None]-zp)
   random[:,ci,ap,1]=change(z[:,0])-np.nanmedian(change(z)[allrefs],axis=1)
 write('factor.csv',vals);write('ensembles.csv',sets)
 for j,op in enumerate(['frame','visit']):
  match=(random[:,:,:,j]*w[None,:,None]>0)
  print('random 15',op,'all signs',match.all((1,2)).sum(),'of',len(match),'individual frequency',np.round(match.mean(0).T.reshape(-1),3))
 A=originals.transpose(2,0,1)
 P=np.isfinite(A).all((1,2))&(sep>9)
 hit=(A*w[None,:,None]>0).all((1,2))
 rms=np.sqrt(np.mean((A-w[None,:,None])**2,axis=(1,2)))
 for tag,q in [('strict',(abs(g-g[0])<1)&(abs(col-col[0])<.5)),('broad',(abs(g-g[0])<2)&(abs(col-col[0])<.85)),('all',np.ones(len(ix),bool))]:
  u=q&P;u[0]=False
  print('old',tag,'comparisons, hits, closer',sum(u),sum(hit&u),sum(u&(rms<=rms[0])))
 for j in np.flatnonzero(P):summary.append(dict(id=ids[ix[j]],G=g[j],color=col[j],hit=int(hit[j]),rms=rms[j],**{f'k{i}_{k}':A[j,i,k]for i in range(4)for k in range(2)}))
 write('legacy.csv',summary)
if __name__=='__main__':run_factor()
