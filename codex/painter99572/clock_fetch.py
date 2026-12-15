from header import *
import re
cases=[('GJ412B','57577.83951',.071),('HIP100064','57529.33332',.051),('HIP54677','57517.08789',.172),('HIP21556','57543.66485',-.051),('HIP99572','57514.40640',-.071),('HIP116215','57858.48995',-.212)]
def recover(c):
 target,stamp,slope=c
 key='guppi_'+stamp.replace('.','_')+'_'+target
 src=Path('../../radio_recovery/deliver')
 p=src/'query'/(target+'.json')
 if p.exists():d=json.loads(p.read_text())
 else:
  r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params={'target':target,'limit':1000},timeout=40)
  r.raise_for_status();d=r.json()
 a=[r for r in d['data']if key in r['url'].upper().replace('GUPPI','guppi')and r['url'].endswith('0000.h5')]
 print(stamp,target,len(a),flush=True);assert len(a)==1
 p=src/'records'/(str(a[0]['id'])+'.json')
 h=json.loads(p.read_text()) if p.exists()else header(a[0])
 return dict(target=target,stamp=stamp,drift=slope,snapshot=h)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:answers=list(pool.map(recover,cases))
 Path('clocks.json').write_text(json.dumps(answers,indent=1))
