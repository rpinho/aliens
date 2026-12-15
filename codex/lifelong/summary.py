import numpy as np,csv
def rows(name):return list(csv.DictReader(open(name+'.csv')))
for b in ['NIR_H','NIR_J','NIR_Y','VIS']:
 a=[i for i in rows('measure') if i['band']==b]
 print(b,'comparisons',len(a)-1,'masked',sum(int(k['masked'])for k in a[1:]))
 for k in ['fixed','diam','peak','maxall']:
  z=np.array([float(r[k])for r in a])
  if np.isfinite(z[0]):print(k,z[0],sum(z[1:]>=z[0]),sum(np.isfinite(z[1:])))
for m in ['1','0']:
 a=[i for i in rows('wide_measure')if i['target_mask']==m]
 for subset,p in [('all',a),('masked',[r for r in a if int(r['masked'])])]:
  for shape,s in [('direct',[r for r in p if not int(r['k'])]),('rotated',p)]:
   print(m,subset,shape,len(s),sum(float(r['fixed'])>.0015 for r in s))
 assert len({r['sid']for r in a if int(r['k'])==0})>=100
