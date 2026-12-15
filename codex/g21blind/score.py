from track import *
from sig import read
from pathlib import Path
import csv,sys,json,hashlib
data=np.load(sys.argv[1] if len(sys.argv)>1 else '../radio_recovery/windows.npz')
logs=json.load(open('reads.json'))
rows=list(csv.DictReader(open('spans.csv')))
with open('scores.csv','w')as f:
 w=csv.writer(f);w.writerow('case mode slope channel_offset on off off_pass translations rivals flag scan1 scan2 scan3 scan4 scan5'.split())
 for x in csv.DictReader(open('literature.csv')):
  k=x['cand_id']
  if not (k.startswith('G21-')and x['telescope']=='GBT'):continue
  t=[];on=[];p=[];freq=float(x['f_pub_mhz'])
  for r in rows:
   if r['case']!=k:continue
   q=read(Path('records')/(r['scan']+'.json'));h=q['header'];name=k+'_'+r['scan']
   assert h['source_name'].upper()==r['target'] and h['rows']==16
   a=data[name]
   assert a.shape==(16,4097) and all(hashlib.sha256(b.tobytes()).hexdigest()==z[2]for b,z in zip(a,logs[name],strict=True))
   df=h['foff']*1.e6;assert df<0
   err=(h['fch1']+h['foff']*int(r['channel'])-freq)*1.e6
   assert abs(err)<abs(df/2)
   p.extend(a);on.extend([r['target'].split('_')[-1]==x['target']]*16)
   t.extend(h['tstart']*86400+np.arange(16)*h['tsamp'])
  t=np.array(t);p=np.array(p);on=np.array(on)
  assert np.all(np.diff(t)>0) and on.sum()==48
  for sign in [1,-1]:
   a=test(p,t-t[0],on,df,sign*float(x['drift_pub_hz_s']),err)
   w.writerow([k,'stated' if sign==1 else 'reverse',*[round(z,6)for z in a],*['']*(13-len(a))])
