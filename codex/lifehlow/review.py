from judge import *
import fallback as alt
from scipy.stats import spearmanr
def geometric():
 out=[];rng=np.random.default_rng(7791)
 for b in (2,1):
  z=np.load(tag(b,True)+'.npz')
  for h,row in zip(z['headers'],frames(b),strict=True):
   r=fits.Header.fromstring(h.decode())
   assert r['BAND']==b and abs(r['MJD_OBS']-row['mjd'])<.00001
   assert (r['CD1_1']>0)==row['date'].endswith('01')
  raw=alt.bank(alt.measured(b))
  F=alt.reference(raw);target=alt.bank(alt.measured(b,True))
  measured=alt.aggregate(F,target)
  ap=next(r['lr'] for r in measured if r['e']==6 and r['m']=='aper')
  direct=next(r for r in read(f'alt3_low{b}')if r['m']=='aper'and r['e']=='6' and r['snr']=='60')
  assert abs(1-np.exp(ap)-float(direct['dip']))<1.e-8
  # Each frame has its own comparison ensemble, keep its normalization.
  a,b0=[],[]
  for x in target[ID]:
   j,e=x['frame'],x['visit']
   if e not in [1,6] or j not in F or len(F[j][1])<10:continue
   row=z['pix'][z['pix'][:,0]==j][0]
   phase=np.linalg.norm(row[5:7]);flux=x['aper']-np.median(F[j][1][:,1])
   (a if e==1 else b0).append((flux,phase))
  ab=np.array(a);bb=np.array(b0)
  assert abs(np.median(ab[:,0])-np.median(bb[:,0])-ap)<1.e-8
  dip=1-np.exp(np.median(rng.choice(ab[:,0],size=(8192,len(ab))),axis=1)-np.median(rng.choice(bb[:,0],size=(8192,len(bb))),axis=1))
  phase=np.r_[ab[:,1],bb[:,1]];R=np.r_[ab[:,0]-np.median(ab[:,0]),bb[:,0]-np.median(bb[:,0])]
  controls=[r for r in alt.aggregate(F,raw)if r['snr']>=60 and r['m']=='aper' and r['e']==6]
  color=np.array([float(G[r['source']]['bp_rp'])for r in controls])
  x=np.array([r['lr'] for r in controls]);c0=float(G[ID]['bp_rp'])
  kin=abs(color-c0)<.5
  out.append(dict(b=b,n1=len(a),n6=len(b0),dip=1-np.exp(ap),p05=np.quantile(dip,.05),p95=np.quantile(dip,.95),phase_correlation=spearmanr(phase,R).statistic,median_phase2011=np.median(ab[:,1]),median_phase2016=np.median(bb[:,1]),color_correlation=spearmanr(color,x).statistic,similar=kin.sum(),color_bias=np.median(x[kin])))
 save('audit',out)
def series():
 data=srcmonths(2,True)[0];s,e,y,snr=data
 mjd=np.array([np.median([r['mjd']for r in frames(2)if abs(r['mjd']-date)<12])for date in dates])
 assert np.max(abs(mjd-dates))<2
 obsT=(mjd-57388.5)/365.25
 tab=[];rng=np.random.default_rng(14547)
 for key,f in paths(2):
  for j,m in enumerate(methods):
   q=next((r for r in read('measure')if r['m']==m and r['model']==key),None)
   if q is None:continue
   x=y[:,j,0]
   def fit(t,d,F,X):
    v=np.column_stack([np.ones(len(d)),d,F,-speed*t*F]);result=np.linalg.lstsq(v,X,rcond=None)[0]
    return result[-1]
   eta=fit(t,sense,f,x)
   assert abs(float(q['eta'])-eta)<1.e-8
   omit=[fit(np.delete(t,i),np.delete(sense,i),np.delete(f,i),np.delete(x,i)) for i in e]
   perturbed=np.clip(1-(1-f)/(1+rng.uniform(-.02,.02,(8192,len(t)))),0,1)
   Q=np.broadcast_to(np.ones((1,len(t),4)),(8192,len(t),4)).copy()
   Q[:,:,1]=sense;Q[:,:,2]=perturbed;Q[:,:,3]=-speed*t*perturbed
   dist=np.linalg.pinv(Q)[:,-1]@x
   tab.append(dict(model=key,m=m,eta=eta,realtime=fit(obsT,sense,f,x),min_omit=min(omit),max_omit=max(omit),drop2011=omit[1],p05=np.quantile(dist,.05),p95=np.quantile(dist,.95)))
 save('challenge',tab)
if __name__=='__main__':
 geometric();series()
