from franz import *
import compare
test();compare.run()
data=np.load('windows.npz')
logs=json.load(open('reads.json'))
seen=set()
with open('spans.csv','w')as f:
 w=csv.writer(f);w.writerow('case target scan tstart trigger_MHz channel center_error_Hz nsamples'.split())
 for x,r in [*jobs(),*extra()]:
  label=x['cand_id']+'_'+str(r['id']);h=r['header']
  assert label not in seen;seen.add(label)
  indata=data[label]
  j,o=indexes(h,float(x['f_pub_mhz']))
  assert np.isfinite(indata).all() and (indata>0).all() and (indata.std(axis=1)>0).all()
  assert indata.shape==(16,4097)
  for i,(p,n,digest) in enumerate(logs[label]):
   assert p==o[i] and n==4*4097 and p+n<=r['size'] and hashlib.sha256(indata[i].tobytes()).hexdigest()==digest
  assert len(logs[label])==16
  if x['mjd_pub']:assert (h['tstart']-float(x['mjd_pub']))*86400>-.5
  w.writerow([x['cand_id'],r['target'],r['id'],round(h['tstart'],8),x['f_pub_mhz'],j,round((h['fch1']+h['foff']*j-float(x['f_pub_mhz']))*1e6,6),len(o)])
assert seen==set(logs)==set(data.files) and len(seen)==50
print('Verified 800 range SHA256s from 50 windows',800*4097*4)
