from forecast import *
rows=read('inputs/summer.csv')
images=np.load('inputs/chips.npy').astype(float)
assert len(rows)==len(images)==18
data=[]
for q in read('forecast.csv'):
 obs=q['obs']
 target=[k for k,v in enumerate(read('inputs/centers.csv'))if v['obs']==obs]
 i,j=target;assert j==i+1
 b,r=rows[i],rows[j]
 assert b['detector']=='3'and r['detector']=='6'and b['mjd']==r['mjd'] and int(b['frame'])==i and int(r['frame'])==j
 assert abs(float(b['wavelength'])-float(q['D3_um']))<1.e-6
 for mode in ['aperture','epsf','independent']:
  bb,rr=(ap(images[target]) if mode=='independent' else np.array([float(b[mode]),float(r[mode])]))*conv
  pred=float(q['D3'])
  data.append(dict(obs=obs,year=obs[:4],kind=q['kind'],trim=q['trim'],mode=mode,blue=bb,predicted=pred,frac=bb/pred-1,factor=factor(bb,pred),bare=factor(bb,float(q['star'])),ratio=rr/bb,predicted_ratio=float(q['ratio']),ratio_factor=factor(rr/bb,float(q['ratio'])),bare_ratio_factor=factor(rr/bb,float(q['bare_ratio']))))
save('scores.csv',data)
metrics=[]
for kind in ['Cent','Allpix']:
 for trim in ['3','99']:
  for mode in ['aperture','epsf','independent']:
   for year in ['2025','2026','all']:
    z=[x for x in data if x['kind']==kind and x['trim']==trim and x['mode']==mode and (year=='all'or x['year']==year)]
    vector=lambda k:np.array([r[k]for r in z])
    assert len(z)>=2
    f=vector('factor');rat=vector('ratio_factor')
    metrics.append(dict(year=year,kind=kind,trim=trim,mode=mode,n=len(z),median_frac=np.median(vector('frac')),positive=sum(vector('frac')>0),worst_flux=max(f),n110=sum(f<=1.1),n117=sum(f<=1.17),n125=sum(f<=1.25),bare110=sum(vector('bare')<=1.10),bare125=sum(vector('bare')<=1.25),worst_ratio=max(rat),r110=sum(rat<=1.1),r117=sum(rat<=1.17),r125=sum(rat<=1.25),bare_ratio_min=min(vector('bare_ratio_factor'))))
save('metrics.csv',metrics)
pri=[r for r in data if r['trim']=='3' and r['kind']=='Cent']
for m in ['aperture','epsf','independent']:
 z=[x for x in pri if x['mode']==m]
 B=np.array([x['blue']for x in z])
 Y=np.array([x['predicted']for x in z])
 v=np.max(factor(B,Y))
 print(m,v,np.max(factor(B,np.median(Y))),np.median(abs(np.log(B/Y))),np.median(abs(np.log(B/np.median(Y)))))
 # comparison of flux matching by chance, exact reassignments restricted within year
 import itertools
 hits=0;worst=0
 for j in itertools.permutations(Y[:5]):
  for k in itertools.permutations(Y[5:]):
   r=factor(B,np.array(j+k))
   hits+=np.mean(abs(np.log(r)))<=np.mean(abs(np.log(factor(B,Y))))+1e-10
   worst+=max(r)<=1.25
 print('matches at mean error or below, broad passes',hits,worst,2880)
