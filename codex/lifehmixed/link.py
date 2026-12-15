from inject import *
methods=[('gauss','epsf'),('moment','epsf'),('gauss','gaussian'),('moment','gaussian')]
def combine(A,B,R,C):
 L=(B-C[:2])/(C[2]-R)
 return .6*A[0]+.4*L[0],L
def run():
 W=wisetable();D=recent()
 rows=[];det=[];eligible=set();r0=np.random.default_rng(628184);K=32768
 for interp in ('cubic','fourier'):
  bank={(r['test'][5:],r['source'],r['m']):r for r in read('w/'+interp+'indiv2')if r['test'].startswith('mixed')}
  for profile in ('epsf','gaussian'):
   modern={(r['case'],r['source'],r['mode']):np.array([float(r[k])for k in ('u','v','clock','along','cross','fraction')])for r in read(profile)}
   for mw,md in methods:
    j=int(mw=='moment')
    for label in ['null']+geom:
     scores=[];etas=[];ln=[]
     case='fixed'if label.startswith('gain')else label
     for s in common:
      a,d,R=W[s];eta=a[j];disp=d[j]
      if (label,s,md)not in modern:continue
      C=modern[label,s,md]
      if label=='null':assert np.max(abs(C-D[md,s]))<1.e-7
      else:
       if (case,s,mw)not in bank:continue
       p=bank[case,s,mw]
       assert abs(float(p['before'])-eta[0])<1.e-6
       eta=np.array([float(p['actual']),np.nan])
       disp=np.array([float(p['disp_u']),float(p['disp_v'])])*.001
      score,L=combine(eta,disp,R,C)
      scores.append(score);etas.append(eta[0]);ln.append(L[0])
      det.append(dict(interp=interp,profile=profile,mw=mw,md=md,case=label,id=s,score=score,L=L[0],Lcross=L[1],eta=eta[0],d=disp[0],late=C[0],R=R))
     scores=np.array(scores);N=len(common)
     if label=='null':
      assert len(scores)==N
      fp=np.sum(scores>.5);ctrl=scores
     hit=int(np.sum(scores>.5))
     rng=r0.integers(len(scores),size=K)
     test=(scores[rng]>.5).mean()
     swapped=.6*np.array(etas)[rng]+.4*np.array(ln)[r0.integers(len(ln),size=K)]
     usable=N>=30 and fp/N<=.05 and hit/N>=.85
     if label=='fixed' and usable:eligible.add((mw,md))
     rows.append(dict(interp=interp,profile=profile,mw=mw,md=md,case=label,n=N,seen=len(scores),fp=fp,hit=hit,rate=hit/N,score=np.median(scores),eta=np.median(etas),L=np.median(ln),pass85=int(usable),pass95=int(usable and hit/N>=.95),swap=(swapped>.5).mean(),sample=test))
 save('trial',rows);save('scores',det)
 q=recent(True);out=[]
 for mw,md in methods:
  if (mw,md)not in eligible:continue
  j=int(mw=='moment')
  A,B,R=W[ID];C=q[md,ID];score,L=combine(A[j],B[j],R,C)
  out.append(dict(mw=mw,md=md,eta=A[j,0],disp=B[j,0],year_eff=R/speed+2016,late=C[0],R_wise=B[j,0]+R,R_spex=C[0]+C[2],cross_early=B[j,1],cross_late=C[1],med_pm=C[2],L=L[0],Lcross=L[1],score=score))
 save('result',out)
if __name__=='__main__':run()
