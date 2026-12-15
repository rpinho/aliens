from color import *
def calc(tag,source='pdc',local=False):
 rows=list(csv.DictReader(open('groups'+tag+'.csv')))
 store=np.load('controls.npz')
 a=store[tag].copy()
 refs=store[tag+'refs']
 if local:
  for c,b in itertools.product(['kb55','kb81'],['gp','rp']):
   ix=np.array([(r['camera'],r['band'])==(c,b)for r in rows])
   keep=ix&np.array([.6<abs(float(r['dt']))<3 for r in rows])
   a[ix]-=np.nanmedian(a[keep],axis=0)
 groups={int(r['group']):{} for r in rows}
 for j,r in enumerate(rows):groups[int(r['group'])][r['band']]=j
 val=[];stars=[];nights=[];coverage=[];rng=np.random.default_rng(2283)
 for c in ['kb55','kb81']:
  blocks=defaultdict(list)
  for k,pair in groups.items():
   if len(pair)<2:continue
   j,l=pair['gp'],pair['rp']
   if rows[j]['camera']!=c:continue
   dt=np.array([float(rows[x]['dt'])for x in [j,l]])
   if abs(np.diff(dt)[0])>20/1440:continue
   if not np.isfinite(a[[j,l],0]).all():continue
   blocks[rows[j]['date']].append((dt.mean(),np.array([j,l])))
  event=blocks.pop('2019-09-03')
  center=np.array([i[0]for i in event])
  ids=np.stack([i[1]for i in event])
  tmpl=np.array([[float(rows[j][source])for j in item]for item in ids])
  if source=='shape':tmpl*=.011
  assert np.isfinite(tmpl).all()
  dates=[];controls=[]
  for day0,items in blocks.items():
   if min(abs(i[0])for i in items)<.6:continue
   clock=np.array([i[0]for i in items])
   dt=clock[:,None]-center[None]
   select=abs(dt-np.round(dt)).argmin(0)
   test=np.stack([items[i][1]for i in select])
   controls.append(a[test,0]);dates.append(day0)
  cmat=np.stack(controls);stars.append(a[ids,:])
  val.append(tmpl);nights.append(cmat);coverage.append((len(event),len(dates)))
 template=np.vstack(val)
 Y=np.vstack(stars).transpose(2,0,1)
 null=np.array([np.vstack([a,b])for a,b in itertools.product(*nights)])
 def stats(Z):
  return np.sum(Z*template,axis=(1,2))/np.sum(template**2),np.mean(Z[:,:,0]-Z[:,:,1],axis=1)
 amp,colr=stats(Y)
 baseamp,baseclr=stats(null)
 net=colr[0]-np.mean(template[:,0]-template[:,1])
 residual=Y[0]-template
 projected=np.sum(template*Y[0],axis=0)/np.sum(template**2,axis=0)
 samples=rng.choice(len(null),size=8192)
 folds=baseamp[samples]
 th=np.quantile(folds[:4096],.99,method='higher')
 colorpoint=np.quantile(abs(baseclr[samples][:4096]),.99,method='higher')
 addblue=np.mean(template[:,0])*.30
 valid=np.isfinite(amp)
 valid[0]=False;valid[refs]=False
 bycam=[]
 for c,s in [('55',slice(0,2)),('81',slice(2,4))]:
  delta=np.mean(residual[s,0]-residual[s,1])
  ctrl=np.mean(null[:,s,0]-null[:,s,1],axis=1)
  bycam.append({'blue'+c:delta,'lo'+c:delta-np.quantile(ctrl,.975),'hi'+c:delta-np.quantile(ctrl,.025)})
 return dict(method=tag,**bycam[0],**bycam[1],source=source,local=int(local),coverage55=coverage[0][0],coverage81=coverage[1][0],nights55=coverage[0][1],nights81=coverage[1][1],scale=amp[0],g=projected[0],r=projected[1],excessblue=net,ge=int(sum(baseamp>=amp[0])),n=len(null),colorge=int(sum(abs(baseclr)>=abs(net))),lo=net-np.quantile(baseclr,.975),hi=net-np.quantile(baseclr,.025),threshold=th,fp=np.mean(folds[4096:]>th),recovered=np.mean(folds[4096:]+1>th),bluepower=np.mean(abs(baseclr[samples][4096:]+addblue)>colorpoint),field_ge=int(sum(amp[valid]>=amp[0])),field_n=int(valid.sum()),early_scale=np.sum(val[0]*Y[0,:len(val[0])])/np.sum(val[0]**2),late_scale=np.sum(val[1]*Y[0,len(val[0]):])/np.sum(val[1]**2))
if __name__=='__main__':
 out=[]
 for ap,m,source,local in itertools.product(range(3),methods,['pdc','sap','shape'],[False,True]):
  out.append(calc(str(ap)+m,source,local))
 write('block.csv',out)
