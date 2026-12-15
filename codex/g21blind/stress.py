from track import *
from pathlib import Path
from sig import read
import csv,sys
archive=np.load(sys.argv[1] if len(sys.argv)>1 else '../radio_recovery/windows.npz')
rows=list(csv.DictReader(open('spans.csv')))
w=csv.writer(open('stress.csv','w'));w.writerow('case rule drift offset train last ref ref_above'.split())
for item in csv.DictReader(open('literature.csv')):
 key=item['cand_id']
 if not (key.startswith('G21-') and item['telescope']=='GBT'):continue
 parts=[r for r in rows if r['case']==key]
 h=[read(Path('records')/(r['scan']+'.json'))['header']for r in parts]
 t=np.concatenate([(a['tstart']-h[0]['tstart'])*86400+np.arange(16)*a['tsamp']for a in h])
 on=np.repeat([r['target'].endswith('_'+item['target'])for r in parts],16)
 last=on&(np.cumsum(on)>32)
 data=np.concatenate([archive[key+'_'+r['scan']]for r in parts])
 x,y=normalize(data)
 for tag,sl,off in [('listed',0,0),('tight',5,2),('half',15,60),('two',30,120),('all',30,120)]:
  train=on&~last if tag=='two' else on
  rates=float(item['drift_pub_hz_s'])+np.arange(-sl,sl+1)/500
  offsets=np.arange(-off,off+1)
  idx=2048+np.rint((rates[:,None]*t-float(parts[0]['center_error_Hz']))/(h[0]['foff']*1.e6)).astype(int)
  g=np.zeros((len(rates),len(offsets)))
  for j in np.flatnonzero(train):g+=y[j,idx[:,j,None]+offsets]
  a,b=np.unravel_index(g.argmax(),g.shape)
  z=y[np.arange(len(y)),idx[a]+offsets[b]]
  w.writerow([key,tag,round(rates[a],5),offsets[b],*[round(z[f].mean(),5)for f in (train,last,~on)],sum(z[~on].reshape(-1,16).mean(1)>.45)])
