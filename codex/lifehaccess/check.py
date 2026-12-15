from pathlib import Path
import subprocess,csv,json,random
def text(name):return (Path('../raw')/name).read_text()
def rows(name):return list(csv.DictReader(text(name).splitlines()))
for tag in ['nirc2','nirc','lws','mosfire','siaIR','sia','vsa']:
 assert text('t'+tag).splitlines()[0]==text('ctrl'+tag).splitlines()[0]
 assert len(rows('t'+tag))==0 and len(rows('ctrl'+tag))>0
 print(tag,'0; positive-control rows',len(rows('ctrl'+tag)))
a=json.loads(text('tmastall'));assert a['status']=='COMPLETE' and len(a['data'])==a['paging']['rowsTotal']==206
assert not any('JWST'in str(r['obs_collection']) for r in a['data'])
print('MAST',len(a['data']),'observations, collections',sorted(set(r['obs_collection'] for r in a['data'])))
assert len(rows('ctrlmastjw'))==30 and not text('tmastjw').strip()
assert len(rows('tomm'))==12 and max(float(t['em_max']) for t in rows('tomm'))<=1.8e-6
x=rows('tesoList');assert len(x)==68 and not any(a['instrument']=='NACO'for a in x)
z=[r for r in x if r['instrument']=='VISIR']
assert len(z)==len({r['dp_id']for r in z})==56
assert all(r['target']=='J025411.56+055258.2'and r['filter_path']=='B10.7'and r['lambda_min']=='9970.0' and r['lambda_max']=='11310.0'and r['release_date']<'2026-12-13' for r in z)
assert len([r for r in x if r['instrument']=='FEROS'])==2
print('ESO science rows',len(x),'VISIR B10.7 public',len(z))
frame=subprocess.check_output(['gzip','-dc','../raw/frame'])
assert frame.startswith(b'SIMPLE  =')
for s in [b'J025411.56+055258.2',b'B10.7',b'114.276B.002',b'IMAGE,CHOPNOD',b'VISIR.2024-10-22T04:28:14.267.fits']:
 assert s in frame[:60000]
heads=[frame[i:i+2880] for i in range(0,len(frame),2880) if frame[i:i+8]==b'XTENSION']
assert len(heads)>0 and all(b'1024' in h and b'512' in h for h in heads)
print('VISIR FITS',len(heads),'extensions; 1024 x 512')
assert 'Login Required'in text('t_gemini') and 'Page unavailable' in text('tukidss')
rng=random.Random(5066)
def intersects(lo,hi):return lo<=5000 and hi>=3000
for _ in range(4096):
 a=rng.uniform(3000,4999);assert intersects(a,a+25)
 a=rng.uniform(5001,12000);assert not intersects(a,a+800)
 a=rng.uniform(250,2000);assert not intersects(a,a+500)
print('4096 band injections and 8192 synthetic rejections. No instrument completeness assumed.')
