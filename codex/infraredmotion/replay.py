from motion import *
import variable,pairs
def verify():
 s,d,ids=get()
 assert len(ids)==131
 p=pm(s[STAR]);q=p/np.linalg.norm(p)
 u=[r for r in read('unwise') if r['source'] in ids and yes(r['primary'])]
 assert len(set(r['unwise_detid'] for r in u))==len(u)
 assert sum(r['source']==STAR for r in u)==34
 assert all(int(r['flags_unwise'])==int(r['flags_info'])==0 for r in u if r['source']==STAR)
 assert abs(max(np.median(d[k,1][:,4])-np.median(d[k,2][:,4]) for k in ids if k!=STAR)-.15672554)<1e-6
 rows=main()
 # Check each full result by separately centering the two scan directions,
 # then taking the scalar product over all visits rather than using least squares.
 for b in [1,2]:
  def alt(k):
   a=d[k,b];n=np.zeros(2);den=0.
   for di in [0,1]:
    m=a[a[:,3]==di]
    dt=m[:,0]-m[:,0].mean()
    n+=np.sum(dt[:,None]*(m[:,1:3]-m[:,1:3].mean(axis=0)),axis=0)
    den+=np.sum(dt**2)
   return n/den
  corr=np.median([alt(k)-pm(s[k]) for k in ids if k!=STAR],axis=0)
  r=next(r for r in rows if r['mode']=='full' and r['band']==b)
  assert np.allclose(alt(STAR)-corr,[r['east'],r['north']],rtol=1e-9,atol=1e-9)
  assert r['epochs']==17 and r['n_controls']==130
  assert abs(r['fraction']-[1.0316282476,1.019008854][b-1])<1e-7
 assert len(rows)==14
 assert all(v['half_equal_higher']==0 for v in rows)
 assert all(.97<v['fraction']<1.06 for v in rows)
 for v in variable.run():
  assert v['n_control']==128
  if v['model']=='comoving':assert v['rms']<v['ctrl95']
  else:assert v['gap']>50 and v['ge_slope']==v['ge_rms']==0
 for v in pairs.endpoint():
  assert v['gap']>v['reference_max'] and .97<v['fraction']<1.06
 print('Both directions and both bands verified. W2 projected motion 1.0190 times Gaia. All three tested half-light blends fail the control comparison.')
if __name__=='__main__':verify()
