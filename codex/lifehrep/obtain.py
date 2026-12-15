from input import *
import requests,time,gzip
from astropy.io import fits
import shutil
def acquire():
 old=json.load(open('longer.json'));red=json.load(open('d6.json'))
 out=[]
 for d in [3,6]:
  for i in range(1,5):
   key=f'2026W05_2A_0041_{i}'
   q=next(q for q in read('spherex_dr1.csv')if q['energy_bandpassname']==f'SPHEREx-D{d}' and q['obs_id']==key)
   assert q['access_url'].startswith('https://irsa.ipac.caltech.edu/ibe/data/spherex/')
   name=f'{d}_{key}.fits'
   path=folder/name
   prev=[r for r in (old if d==3 else red)if r['obs_id']==key]
   if prev:
    cat='ir_broad'if d==3 else 'ir_spectrum'
    src=Path('../../'+cat+('/fits'if d==3 else '/outerfits'))/prev[0]['file']
    assert hashlib.sha256(src.read_bytes()).hexdigest()==prev[0]['sha256']
    shutil.copy(src,path)
   elif not path.exists():
    assert d==3 and i in [2,4]
    for a in range(3):
     try:
      r=requests.get(q['access_url'],params=dict(center='43.548375,5.88245',size='1.07'),timeout=75)
      r.raise_for_status();data=gzip.decompress(r.content)if r.content[:2]==bytes([31,139])else r.content
      assert data.startswith(b'SIMPLE');path.write_bytes(data);break
     except requests.RequestException:
      time.sleep(2)
   header=fits.getheader(path,'IMAGE')
   assert header['DETECTOR']==d
   print(name,header['MJD-AVG'],header['L1DQAFLG'],header['L2DQAFLG'],flush=True)
   out.append(dict(obs_id=key,release='dr1',d=d,file=name,url=q['access_url'],mjd=float(q['t_min']),cached=bool(prev),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
 Path('raw.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':acquire()
