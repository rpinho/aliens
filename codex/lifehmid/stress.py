from short import *
from calibrate import process
def field():
 refs=inputs(False)
 ids={r['source_id']:r for r in read('validation_gaia.csv')}
 order=sorted(refs)
 pts=[ids[i]for i in order]
 optical=process(pts,False)['psf','zg']
 rows=[]
 for j,i in enumerate(order):
  d=refs[i];x,w,f,kind=samples(d)
  if min(abs(x-61069.66197))>1e-5:continue
  if not np.isfinite(optical['mag'][j]):continue
  n=len(bounds(w,f,1.25)[0])
  if not n:continue
  m=bridge(d,'aperture',1.25,'PS1')[0]
  y=optical['mag'][j]
  rows.append(dict(id=i,span=n,g=y,brightest0=m['brightest_start'],brightest25=m['brightest_at025'],excess=m['brightest_at025']-y,sep=optical['sep'][j],color=ids[i]['bp_rp'],prepost=optical['value'][j]))
 write('external.csv',rows)
 print(len(rows),sum(q['excess']>.1 for q in rows),max(q['excess']for q in rows))
def ablate():
 d=inputs(True)[ID];x,w,f,k=samples(d)
 mask=np.abs(x-61069.66197)>1.e-5
 out=[]
 for mode in ['remove','only']:
  use=mask if mode=='remove' else ~mask
  t,r,z=bounds(w[use],f[use],1.25)
  tests=[system(x[use],w[use],f[use],a,b,1.25,'PS1')for a,b in zip(t,r)]
  for m in [True,False]:
   results=[f(.1,m)for f in tests]
   values=[q[0] for q in results if q is not None]
   out.append(dict(test=mode,outer=int(m),n=len(t),minrate=min(values),pass025=sum(v<=.25 for v in values)))
 write('ablate.csv',out);print(out)
if __name__=='__main__':field();ablate()
