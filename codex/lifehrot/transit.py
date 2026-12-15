from design import *
def trials():
 rows=[];align=[]
 out=np.array(ast.literal_eval(source['outliers_time']))+2455197.5
 for name in ['ASASg','zg','zr']:
  t,y,k=ground(name)
  for i in range(4):
   lo=segment('start_time')[i]+2455197.5;hi=segment('end_time')[i]+2455197.5
   ok=(t>=lo)&(t<=hi)
   dist=abs(t[:,None]-out).min(1)
   H,W,cl,*_=project(t[ok],k[ok])
   z=cl(y[ok]*W.ravel())/W.ravel()
   for lab,mask in [('full',ok),('d2',ok&(dist>2)),('d8',ok&(dist>8))]:
    if sum(mask)<8:continue
    H,W,clean,Z,X,inv,score=project(t[mask],k[mask])
    obs=y[mask]
    u=clean(W.ravel()*obs)/W.ravel()
    group=groups(np.floor((t[mask]-T0)/14))
    rng=np.random.default_rng(969)
    signs=rng.choice([-1,1],(group.shape[1],8192))
    for j in ([0,10+i] if i<3 else [0]):
     q=inv[j]@obs
     gains=np.linalg.norm(score[j]@obs)**2
     sim=np.linalg.norm(((score[j]*u)@group)@signs,axis=0)**2
     ph=phase if j==0 else np.arctan2(segment('g_sin_term')[i],segment('g_cos_term')[i])/(2*np.pi)
     rows.append(dict(src=name,segment=i+1,cut=lab,days=1/freqs[j],nights=len(set(t[mask].astype(int))),cycles=np.ptp(t[mask])*freqs[j],amp=np.linalg.norm(q),delta=delta(np.arctan2(q[1],q[0])/(2*np.pi)-ph),gain=gains/np.linalg.norm(W.ravel()*u)**2,p=(1+np.sum(sim>=gains*(1-1.e-9)))/8193))
   if i==3:
    for j,x in enumerate(out):
     dist=abs(t[ok]-x)
     closest=dist.argmin()
     for window in [.5,2.]:
      q=dist<=window
      align.append(dict(src=name,outlier=j+1,date=Time(x,format='jd').iso,window=window,n=np.sum(q),nearest=dist[closest],residual=np.median(z[q])if q.any() else np.nan,percentile=np.mean(z<=np.median(z[q]))if q.any()else np.nan))
 save('transits',rows);save('outliers',align)
if __name__=='__main__':trials()
