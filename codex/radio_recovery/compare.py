import re,random
from sig import *
import itertools
def base(r):
 return re.sub('(_[SR]$|^BLGCSURVEY_CBAND_)','',r['target'].upper())
def dates(rows):
 cad=[];i=0
 while i+5<len(rows):
  z=rows[i:i+6]
  if ''.join(r['target'][-1]for r in z)=='SRSRSR' and all(0<(s['mjd']-r['mjd'])*86400<600 for r,s in zip(z,z[1:])):
   cad.append(z);i+=6
  else:i+=1
 return cad
def check():
 rng=random.Random(57005)
 for n in range(4096):
  t=rng.uniform(52000,59000)
  z=[dict(target='HIP42_'+k,mjd=t+j*.0035)for j,k in enumerate('SRSRSR')]
  assert len(dates(z))==1 and all(base(x)=='HIP42'for x in z)
  i=rng.randrange(6);z[i]['mjd']+=.03
  assert not dates(z)
  z[i]['mjd']-=.03;z[i]['target']='HIP42_'+('S'if i%2 else 'R')
  assert not dates(z)
 for key in ['C03','C05','C09','C11']:
  assert base({'target':'BLGCSURVEY_CBAND_'+key})==key and base({'target':'UG'+key+'2'})!=key
 assert any('nbeams'in read(p).get('header',{}) for p in Path('records').glob('53*.json'))
def run():
 check()
 rows={int(p.stem):read(p)for p in Path('records').glob('*.json')}
 out=[]
 for c in csv.DictReader(open('score.csv')):
  if c['verdict']!='UNEXPLAINED' and not(c['telescope']=='Parkes'and c['n_cadences']=='3.0'):continue
  name=c['target'];f=float(c['f_pub_mhz'])
  q=json.load(open('query/'+name+'.json'))['data']
  assert len(q)<2000
  ids=[r['id']for r in q if base(r)==name and r['telescope']==c['telescope'] and r['url'].endswith(('.0000.fil','.0000.h5','_fine.h5'))]
  sel=sorted([rows[i]for i in ids],key=lambda r:r['mjd'])
  valid=[r for r in sel if 'header'in r]
  hit=[r for r in valid if inside(r['header'],f)]
  pk=c['telescope']=='Parkes'
  before=dates([r for r in sel if r['url'].endswith('_fine.h5') and abs(r['center_freq']-f)<=350]) if pk else []
  def good(z):return all(r in hit for r in z)
  later=[i+1 for i,z in enumerate(before)if i>=3 and good(z)]
  if c['cand_id']=='P20-09':assert later==[4,5,6]
  out.append([c['cand_id'],c['verdict'],name,f,len(q),len(ids),len(sel)-len(valid),len(hit),len(set(int(r['header']['tstart'])for r in hit)),len(before) if pk else '',sum(good(z)for z in before[:3]) if pk else '',','.join(map(str,later))])
 with open('inventory.csv','w')as f:
  w=csv.writer(f);w.writerow('case verdict target MHz query_n selected header_failed in_band UTC_dates eligible_parkes verified_first3 later_verified'.split());w.writerows(out)
 print('Eligible cases',len(out),'total headers',len(rows),'success',sum('header'in r for r in rows.values()))
if __name__=='__main__':run()
