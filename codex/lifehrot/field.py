from year import periodogram
from fieldget import *
def calibration():
 # Full season includes frame-level common offsets shared by all stars.
 g=np.random.default_rng(20261213);success=0;fp=0;scramble=0
 for _ in range(128):
  t=np.sort(g.uniform(0,170,72));X=design(t)[:,0,:]
  common=g.normal(0,.03,(64,len(t)))+.026*X[:,0]
  base=g.uniform(12,15,(64,1,9))
  z=common[:,:,None]+g.normal(0,.01,(64,len(t),9))+base
  zeros=np.median(z-np.median(z,axis=1,keepdims=True),axis=2)
  null=common+g.normal(0,.01,(64,len(t)))-zeros
  ang=g.uniform(0,2*np.pi,(64,1))
  alt=null+amp*(np.cos(ang)*X[:,0]+np.sin(ang)*X[:,1])
  def test(y):
   C=np.linalg.lstsq(np.column_stack([X,np.ones(len(t))]),y.T,rcond=None)[0]
   return np.linalg.norm(C[:2],axis=0)>.010
  success+=test(alt).sum();fp+=test(null).sum();scramble+=test(g.permuted(alt,axis=1)).sum()
 print('frame recovery, shared false, scrambled',success,fp,scramble)
 assert success>=.99*8192 and fp<=.01*8192 and scramble<=.01*8192
def frames(id):
 data={};g=defaultdict(list)
 for r in read(id):
  if r['band']!='g'or r['quality']!='0'or r['detected']!='1'or not float(r['mag_err'])>0:continue
  c=r['camera']+r['field']
  key=(c,r['image_num'])
  assert key not in data
  val=float(r['mag']);t=float(r['bjd'])
  data[key]=t,val;g[c].append(val)
 offset={k:np.median(v)for k,v in g.items()}
 return {k:(t,y-offset[k[0]])for k,(t,y)in data.items()}
def compare():
 ids=[];summary=[];sets=[];keys=[]
 for sep,id in selection():
  p=Path('inputs/field')/(id+'.csv')
  if not p.exists():continue
  meta=json.loads(p.with_suffix('.json').read_bytes())
  assert len(meta['matches'])==1 and meta['matches'][0]['quality']=='unique'
  q=frames('field/'+id)
  nights=len(set(int(t)for t,v in q.values()if years(t)==2026))
  summary.append(dict(id=id,sep=sep,nights=nights,release=next(r for r in p.read_text().splitlines()if r.startswith('# citation:')).split('release ')[1].split(' (')[0]))
  if nights<30:continue
  ids.append(id);sets.append(q)
 save('comparisons',summary)
 target=frames('patrol')
 assert len(sets)>=5
 rows=[]
 for label,chosen,controls in [('target',target,sets)]+[(id,z,[m for m in sets if m is not z])for id,z in zip(ids,sets)]:
  g=defaultdict(list)
  for key,(t,y)in chosen.items():
   if t<=end:continue
   u=np.array([r[key]for r in controls if key in r])
   if len(u)<5:continue
   assert np.max(abs(u[:,0]-t))<.0005
   g[(int(t),key[0])].append([t,y,y-np.median(u[:,1]),np.median(u[:,1])])
  t,y,z,bg=np.array([np.median(g[q],axis=0)for q in sorted(g)]).T
  t=Time(t,format='jd',scale='tdb').tcb.jd
  k=np.array([q[1]for q in sorted(g)])
  for period,q in [('2026',years(t)==2026),('all',t>end)]:
   for field in ['','F0245','F0301']:
    sel=q&(np.char.find(k,field)>=0)
    if len(np.unique(t[sel].astype(int)))<20:continue
    for method,v in [('raw',y),('relative',z),('common',bg)]:
     row,aux=periodogram(t[sel],v[sel],k[sel])
     rows.append(dict(star=label,period=period,field=field or 'both',method=method,**row))
 save('field',rows)
if __name__=='__main__':calibration();compare()
