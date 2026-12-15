from center import *
from catalog import test,loss
def inputs(b,obj=False):
 f=np.load(tag(b,obj)+'.npz')
 keys=f['ids'];rows=f['pix'];pixels=f['im']
 assert list(keys)==([ID]if obj else REF)
 sel=np.isin(rows[:,1],[1,4,6,12])
 return keys,rows[sel],pixels[sel]
def measured(b,obj=False):
 keys,p,img=inputs(b,obj)
 ix,c,vals=coords(img)
 ok=np.ones(len(ix),bool)
 ix=ix[ok];vals=vals[ok]
 snr,sky,peak,amp,u,v,w,base=vals.T
 star=peak[:,None,None]*amp[:,None,None]*np.exp(-((X-u[:,None,None])**2+(Y-v[:,None,None])**2)/(2*w[:,None,None]**2))
 injections=[0] if obj else [0,-.088,.05,.088,.10,.15,.30,-.3]
 table=[]
 for depth in injections:
  sel=p[ix,1]==1
  o=img[ix]-depth*sel[:,None,None]*star
  ok,c0,z=coords(o)
  sn,sk,a,aa,_,_,sig,_=z.T
  g=2*np.pi*a*aa*sig**2
  bad=o[ok][:,R<=9]-sk[:,None]
  model=(aa*a)[:,None]*np.exp(-((X[R<=9]-z[:,4,None])**2+(Y[R<=9]-z[:,5,None])**2)/(2*sig[:,None]**2))
  aperture=np.where(np.isfinite(bad),bad,model).sum(1)
  good=(g>0)&(aperture>0)
  for j in np.flatnonzero(good):
   i,e,k=p[ix[ok[j]],:3].astype(int)
   table.append(dict(depth=depth,source=keys[k],frame=i,visit=e,snr=sn[j],gauss=np.log(g[j]),aper=np.log(aperture[j])))
 return table
def arr(data,key,v):
 return np.array([float(r[key])for r in data if int(r['visit'])==v])
def bank(data,depth=0):
 keep=defaultdict(list)
 for r in data:
  if float(r['depth'])==depth:keep[r['source']].append(r)
 return keep
def reference(K):
 main={}
 for k,v in K.items():
  if min(len(arr(v,'snr',e))for e in (1,6))<2:continue
  if np.median(arr(v,'snr',6))<30:continue
  main[k]=np.array([np.median(arr(v,j,6))for j in ('gauss','aper')])
 frames=defaultdict(list)
 for k,mu in main.items():
  for r in K[k]:frames[int(r['frame'])].append((k,np.array([r['gauss'],r['aper']])-mu))
 return {i:(np.array([k for k,v in A]),np.array([v for k,v in A]))for i,A in frames.items()}
def aggregate(fts,K):
 rows=[]
 for k,dat in K.items():
  samples=defaultdict(list);snr=[]
  for r in dat:
   i=int(r['frame'])
   if i not in fts:continue
   keys,f=fts[i];q=f[keys!=k]
   if len(q)<10:continue
   samples[int(r['visit'])].append(np.array([r['gauss'],r['aper']])-np.median(q,axis=0))
   snr.append(r['snr'])
  if len(samples[1])<MIN:continue
  for e in [4,6,12]:
   if len(samples[e])<MIN:continue
   for j,m in enumerate(('gauss','aper')):
    q=np.median(samples[1],axis=0)[j]-np.median(samples[e],axis=0)[j]
    rows.append(dict(source=k,m=m,e=e,n1=len(samples[1]),nref=len(samples[e]),snr=np.median(snr),lr=q))
 return rows
def qualify(b):
 C=measured(b);ref=reference(bank(C))
 trials=[];scores=[];ind=[]
 for dep in sorted(set(r['depth']for r in C)):
  records=aggregate(ref,bank(C,dep));ind.extend([dict(depth=dep,**r)for r in records])
 save(f'alt{MIN}_paired{b}',ind)
 for e in (4,6,12):
  cut,power=(.15,.3)if e==12 else(.05,.088)
  for m in ('gauss','aper'):
   for threshold in (30,60,100):
    ctrl={r['source']:r['lr']for r in ind if r['depth']==0 and r['m']==m and r['e']==e and r['snr']>=threshold}
    a=np.array(list(ctrl.values()))
    if len(a)<5:continue
    val=test(a,np.nan,cut,power)
    false=val['fp']
    for dep in sorted(set(r['depth']for r in C)):
     t={r['source']:r['lr']for r in ind if r['depth']==dep and r['m']==m and r['e']==e and r['source']in ctrl}
     ir=np.array([t[k]for k in t]);truth=np.array([ctrl[k]for k in t])
     hit=np.sum(loss(ir)>cut)
     row=dict(b=b,m=m,e=e,snr=threshold,n=len(a),ok=len(t),depth=dep,fp=false,rate=hit/len(a),modelrate=np.mean(loss(a+np.log1p(-dep))>cut),bias=np.median(loss(ir-truth)-dep),q95=np.quantile(loss(a),.95),use=int(len(a)>=30 and false<=.05 and hit/len(a)>=.85))
     trials.append(row)
     if dep==power and row['use']:scores.append(row)
 save(f'alt{MIN}_power{b}',trials)
 print('eligible',b,[(q['m'],q['e'],q['snr'],q['n'])for q in scores])
 if not scores:return
 target=aggregate(ref,bank(measured(b,True)));out=[]
 for q in scores:
  trg=[r for r in target if r['m']==q['m'] and r['e']==q['e']]
  if len(trg)!=1:continue
  r=trg[0]; lr=r['lr']
  out.append(dict(**q,nlow=r['n1'],nref=r['nref'],targetsnr=r['snr'],dip=loss(lr),floor=loss(lr-np.log1p(-q['q95']))))
 save(f'alt{MIN}_low{b}',out)
MIN=3
if __name__=='__main__':
 for MIN in (3,2):
  for b in (2,1):qualify(b)
