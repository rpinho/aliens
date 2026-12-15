from pairs import *
def runanchor():
 # Apply the old comparison roster (selected on the original baseline) as fixed to each date.
 # Restrict to cameras where the active roster adequately covers each exposure.
 oldids={k:j for j,k in enumerate(ids[ix])}
 q=list(csv.DictReader(open('ensembles.csv')))
 locked=np.full((len(seq),2),np.nan);learn=np.full_like(locked,np.nan)
 rows=[];star=[]
 for c,b in itertools.product(cs,bs):
  select=(cam==c)&(band==b)
  for k,ap in enumerate([7,10]):
   rs=[oldids[r['id']]for r in q if r['refs']=='old'and int(r['radius'])==ap and r['camera']==c and r['band']==b]
   assert len(rs)==15
   y=obs[:,:,k]
   res=y[:,rs]-np.nanmedian(y[select&(dt!=event)][:,rs],axis=0)
   z=y[:,0]-np.nanmedian(res,axis=1);z[np.isfinite(res).sum(1)<9]=np.nan
   locked[select,k]=z[select]
   for day in sorted(set(dt[select])):
    off=select&(dt!=day)&(dt!=event)
    off&=np.isfinite(y[:,0])
    allow=(np.mean(np.isfinite(y[off]),axis=0)>.6)&seed
    m=y-np.nanmedian(y[off],axis=0)
    sc=mad((m-np.nanmedian(m[:,allow],axis=1)[:,None])[off])
    assert allow.sum()>=15
    rr=np.argsort(np.where(allow,sc,np.inf))[:15]
    assert len(rr)==15 and not (0 in rr)
    z=y[:,0]-np.nanmedian(m[:,rr],axis=1);z[np.isfinite(m[:,rr]).sum(1)<9]=np.nan
    learn[select&(dt==day),k]=z[select&(dt==day)]
 w=np.array([float(r[k])for r in csv.DictReader(open('offsets.csv'))if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0')for k in ('d55g','d55r','d81g','d81r')])[:,None]
 for name,z in [('roster',locked),('crossfit',learn)]:
  bycam=[]
  for c in cs:
   bydate={}
   for d in sorted(set(dt[cam==c])):
    stat=[]
    for b in bs:
     y=z[(cam==c)&(dt==d)&(band==b)].reshape(2,4,2)
     if not np.all(np.isfinite(y).sum(1)>=3):continue
     stat.append(np.diff(np.nanmedian(y,axis=1),axis=0)[0])
    if len(stat)==2:bydate[d]=np.array(stat)
   bycam.append(bydate)
  target=np.vstack([q.pop(event) for q in bycam])
  controls=np.stack([np.vstack((a,b))for a,b in itertools.product(*[v.values() for v in bycam])])
  score=lambda a:np.sum(a*w,axis=(-2,-1))/(2*np.sum(w*w))
  rms=lambda a:np.mean((a-w)**2,axis=(-2,-1))**.5
  hit=lambda a:np.all(a*w>0,axis=(-2,-1))
  print(name,'available',*[len(a)for a in bycam],'change',np.round(target.T.ravel()*100,3),'scale',round(score(target),4),'hits',sum(hit(controls)),'closer',sum(rms(controls)<=rms(target)),'atleast',sum(score(controls)>=score(target)),'of',len(controls),'recovery signs',round(np.mean(hit(controls+w)),4))
  for d,v in [*zip(itertools.product(*[u.keys()for u in bycam]),controls),((event,event),target)]:rows.append(dict(method=name,d55=d[0],d81=d[1],scale=score(v),rms=rms(v),hit=int(hit(v)),recovered=int(hit(v+w)),**{f'k{i}_{j}':v[i,j]for i in range(4)for j in range(2)}))
 write('anchor.csv',rows)
if __name__=='__main__':runanchor()
