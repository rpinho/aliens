from analyze import *
data=dict(np.load('inputs/tess.npz'))
lst=read('tess_files')
ids=list(dict.fromkeys(r['id'] for r in lst));assert ids[0]=='387517877'
sectors=sorted(set(int(r['sector'])for r in lst))
def series0(mode,s):
 bins=[]
 for id in ids:
  v=data[f't{id}_{s}'];t0=v[:,0];f0=v[:,mode]
  ok=(v[:,3]==0)&np.isfinite(t0)&np.isfinite(f0)&(f0>0)
  t=t0[ok];f=f0[ok]
  h=np.floor(t*10).astype(int)
  g=defaultdict(list)
  for i,j,k in zip(h,t,f):g[i].append((j,k))
  bins.append({i:np.median(a,axis=0) for i,a in g.items()})
 ix=sorted(set.intersection(*[set(b)for b in bins]))
 curves=np.array([[a[i]for i in ix] for a in bins])
 t=Time(curves[0,:,0]+2457000.,scale='tdb',format='jd').tcb.jd
 mags=-2.5*np.log10(curves[:,:,1]);mags-=np.median(mags,axis=1,keepdims=True)
 return np.column_stack([t,np.full(len(t),s),mags.T])
def run():
 rows=[]
 for mode,label in [(1,'PDC'),(2,'SAP')]:
  v=np.concatenate([series0(mode,s)for s in sectors])
  for k,z in [('raw',v[:,2]),('differential',v[:,2]-np.median(v[:,3:],axis=1)),*[(id,v[:,j+2])for j,id in enumerate(ids)if j]]:
   for name,idx in [('post',v[:,0]>end),('all',v[:,0]>0)]+[(str(s),v[:,1]==s) for s in sectors]:
    t=v[idx,0];g=v[idx,1];y=z[idx]
    a=series(label+'_'+k,t,y,g,name,season=g,full=False)
    rows.append(a)
 save('tess',rows)
if __name__=='__main__':run()
