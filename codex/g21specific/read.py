from fixed import *
from pathlib import Path
import csv,sys
folder=Path(sys.argv[1] if len(sys.argv)>1 else '../radio_recovery')
sys.path.insert(0,str(folder.resolve()))
import sig
def cases():
 archive=np.load(folder/'windows.npz')
 records=list(csv.DictReader(open(folder/'spans.csv')))
 for row in csv.DictReader(open(folder/'literature.csv')):
  k=row['cand_id']
  if not k.startswith('G21-') or row['telescope']!='GBT':continue
  scans=[x for x in records if x['case']==k]
  heads=[sig.read(folder/'records'/(s['scan']+'.json'))['header']for s in scans]
  tt=np.concatenate([(h['tstart']-heads[0]['tstart'])*86400+np.arange(16)*h['tsamp']for h in heads])
  P=np.concatenate([archive[k+'_'+r['scan']] for r in scans])
  nominal=np.array([r['target'].split('_')[-1]==row['target']for r in scans]);assert nominal.sum()==3
  step=heads[0]['foff']*1e6
  yield k,scans,nominal,P,tt,float(row['drift_pub_hz_s']),step,float(scans[0]['center_error_Hz'])
if __name__=='__main__':
 with open('fixed.csv','w')as f:
  w=csv.writer(f);w.writerow('case sign width nominal rivals local40 reference rivals_ref local40_ref pass35'.split())
  for k,scans,on,P,t,rate,step,err in cases():
   r=ranks(P)
   for s in [1,-1]:
    idx=np.rint(2048+(s*rate*t-err)/step).astype(int)
    a=assess(r,on,idx,1500)
    for b,x in zip([1,3,5,9],a):w.writerow([k,s,b,*np.round(x,6),int(passgate(a))])
