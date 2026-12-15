from sig import *
# File is needed only for optional download.
import numpy as np
from concurrent.futures import ThreadPoolExecutor
def jobs():
 d=list(csv.DictReader(open('literature.csv')))
 for x in d:
  if not x['cand_id'].startswith('G21-0') or x['telescope']!='GBT':continue
  dt=float(x['mjd_pub'])
  rr=[read(q)for q in Path('records').glob('*.json')if q.stem.startswith('537')]
  rr=sorted([r for r in rr if 'header'in r and r['target'].startswith('BLGCSURVEY_') and -1<(r['header']['tstart']-dt)*86400<(2400 if x['target']=='A00' else 1720)],key=lambda r:r['mjd'])
  assert len(rr)==(8 if x['target']=='A00'else 6)
  for r in rr:yield x,r
def indexes(h,f):
 n=h['nchans'];df=h['foff'];j=round((f-h['fch1'])/df)
 assert inside(h,f) and h['nifs']==1 and h['nbits']==32 and 2048<=j<n-2048
 assert abs(h['fch1']+df*j-f)<=abs(df)*.5001
 return j,[h['offset']+4*(i*n+j-2048)for i in range(h['rows'])]
def test():
 rng=np.random.default_rng(753)
 for _ in range(4096):
  i=int(rng.integers(2048,97952));d=rng.choice([-1.,1.])*rng.uniform(1,4)*1e-6
  f=rng.uniform(1500,8100);v=f+(i+rng.uniform(-.499,.499))*d
  h=dict(fch1=f,foff=d,nbits=32,nifs=1,nchans=100000,offset=308,rows=16)
  j,offsets=indexes(h,v)
  assert j==i and offsets[-1]==308+15*400000+i*4-8192
  assert not inside(h,f-abs(d)*np.sign(d)*i)
  assert not inside(h,f+d*(100000+i))
 print('Offset controls passed')
def task(pair):
 from header import File
 x,r=pair;h=r['header'];p=Path('../cache')/(x['cand_id']+'_'+str(r['id'])+'.npz')
 if p.exists():return
 j,offsets=indexes(h,float(x['f_pub_mhz']));f=File(r)
 try:
  data=np.stack([np.frombuffer(f.block(pos,4097*4),dtype='<f4')for pos in offsets])
  assert data.shape==(16,4097) and np.isfinite(data).all() and data.std(axis=1).min()>0 and (data>0).all()
  np.savez_compressed(p,raw=data,reads=json.dumps(f.log));print(p.name,'OK',flush=True)
 except Exception as e:print(p.name,repr(e),flush=True)
if __name__=='__main__':
 test()
 with ThreadPoolExecutor(6)as pool:list(pool.map(task,list(jobs())))
