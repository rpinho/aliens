from pack import *
from xml.etree import ElementTree as ET
for j in range(3):
 for typ in ['images','spectra']:
  assert read(f'miri_{typ}_{j}')==[{'n':'0'}]
 assert set(r['obs_collection']for r in read(f'eso_{j}'))=={'VEXAS','ELT-GSC','VHS'}
 assert set(r['instrument_name']for r in read(f'irsa_{j}'))=={'NISP','VIS','DECam','IRAS','SPHEREx','WISE','2MASS Survey Camera'}
if Path('mast.json').exists():
 for r in json.load(open('mast.json')):
  b=Path(f"archive/foot{r['j']}.xml").read_bytes()
  assert hashlib.sha256(b).hexdigest()==r['sha']
  x=ET.fromstring(b)
  assert x.find('.//{*}INFO').get('value')=='OK'
  assert not x.findall('.//{*}TR')
assert read('mastcheck')==[{'n':'0'}]
assert len(read('akari'))==len(read('eso_box'))==0
assert b'ERROR'in Path('archive/frames.csv').read_bytes()
for s in ['allsky','3bandcryo']:
 r=[r for r in read('visits') if r['obs_collection']=='wise_'+s and r['obs_id'].count('_')==2 and 7e-6<float(r['em_min'])<8e-6]
 assert len(r)==(20 if s=='allsky'else 15)
 print(s,len(r),min(f['t_min']for f in r),max(f['t_max']for f in r))
assert all('irsa.ipac.caltech.edu' in x['url']for x in json.load(open('proof.json')))
assert all('mast.stsci.edu' in x['url']for x in json.load(open('visits.json')) if x['key']=='mastcheck')
