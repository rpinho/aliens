from prep import *
from motion import get
def evaluate(b):
 stars,phot,els=get()
 r=read('merged');C={q['id']:q for q in r}
 visits=phot[STAR,b][:,0]
 direct={k:phot[k,b][:,5]for k in els if k in C and len(phot[k,b])==17 and max(abs(phot[k,b][:,0]-visits))<.1}
 assert len(direct)==119
 bank=[q for q in r if q['id']not in direct and q['group']=='train'and float(q['plx'])>1.5]
 def coord(q):
  return np.array([float(q['C']),float(q['G'])+5*np.log10(float(q['plx']))-10,float(q['G'])])
 X=np.stack([coord(g)for g in bank]);colors=np.array([[float(h[l])-float(h['W'+str(b)])for l in ('G','K','H')]for h in bank])
 valid=[];pred=[]
 for k in sorted(direct):
  x=coord(C[k]);diff=abs(X-x);d=(diff[:,0]*10)**2+(diff[:,1]/.75)**2+(diff[:,2]/1.25)**2
  allowed=np.flatnonzero(np.all(diff<=[.4,2,2],axis=1))
  if len(allowed)<15:continue
  nearest=sorted(allowed,key=lambda v:d[v])[:31]
  mags=np.array([float(C[k][l]) for l in ('G','K','H')])-np.percentile(colors[nearest],50,axis=0)
  valid.append(k);pred.append(10**(-.4*mags))
 valid=np.array(valid);pred=np.array(pred)
 assert len(set(valid)&{r['id']for r in bank})==0
 true=np.array([direct[k]for k in valid])
 rng=np.random.default_rng(977+b)
 result=[];detail=[]
 for label in ['local','wide']:
  ok=np.array([k!=STAR and float(C[k]['plx'])>1.5 and (label=='wide'or (abs(coord(C[k])-coord(C[STAR]))<=[.4,2,2]).all())for k in valid])
  i=np.flatnonzero(valid==STAR)[0]
  for j,anchor in enumerate(('G','K','H')):
   v=true/pred[:,j,None]
   def geom(z):return np.exp(np.median(np.log(z),axis=0))
   training=v[ok];res=np.array([q/geom(np.delete(training,i0,axis=0))for i0,q in enumerate(training)])
   n=len(res);noise=res[:,2];fp=np.mean(1-1/noise>.15)
   recovered=np.array([np.mean((1-(1-f)/noise)>.15)for f in [.20,.25,.30,.35]])
   permit=n>=30 and fp<=.05 and recovered[3]>=.85
   detail.extend(dict(id=k,b=b,anchor=anchor,tier=label,ratio=t)for k,t in zip(valid[ok],noise))
   a=rng.integers(n,size=32768);m=(a+rng.integers(1,n,size=len(a)))%n
   scramble=true[ok,2][a]/pred[ok,j][m]/geom(training)[2]
   q=dict(b=b,anchor=anchor,tier=label,n=n,fp=fp,reverse=np.mean((1-1.35/noise[a])>.15),tp20=recovered[0],tp25=recovered[1],tp30=recovered[2],tp35=recovered[3],scramble=np.mean(scramble>1/.85),permit=int(permit))
   t=v[i]/geom(training);value=t[2]
   fields={'ratio':value,'excess':1-1/value,'p95':1-np.quantile(noise,.95)/value,'p975':1-np.quantile(noise,.975)/value,'p99':1-np.quantile(noise,.99)/value,'maxcase':1-noise.max()/value,'worstvisit':1-np.quantile(res.max(1),.975)/value,'maxall':1-res.max()/value,'gain_to20':.80*value/np.quantile(noise,.975),'beta16':1-1/t[7],'beta19':1-1/t[13]}
   q.update(fields if permit else dict.fromkeys(fields,''))
   result.append(q)
 dump('paired_controls'+str(b),detail)
 return result
if __name__=='__main__':
 out=evaluate(2)+evaluate(1);dump('direct',out)
