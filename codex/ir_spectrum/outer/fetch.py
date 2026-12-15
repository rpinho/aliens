"""Optional public IRSA cutout retrieval. Only D6 images, no source positions fitted."""
from astropy.io import fits
from pathlib import Path
import requests,json,csv,sys,hashlib,time,shutil
from concurrent.futures import ThreadPoolExecutor
params=dict(center='43.548375,5.88245',size='1.07')
def list_inputs():
    for rel in ['dr1','qr3']:
        for r in csv.DictReader(open('../spherex_'+rel+'.csv')):
            if r['energy_bandpassname']!='SPHEREx-D6':continue
            assert r['access_url'].startswith('https://irsa.ipac.caltech.edu/ibe/data/spherex/')
            leaf=rel+'_'+r['obs_id']+'.fits'
            yield dict(release=rel,obs_id=r['obs_id'],mjd=float(r['t_min']),url=r['access_url'],file=leaf)
def task(row):
    path=base/row['file']
    for attempt in range(3):
        try:
            if not path.exists():
                res=requests.get(row['url'],params=params,timeout=(10,85));res.raise_for_status()
                if res.content[:6]!=b'SIMPLE':raise ValueError('no FITS')
                path.write_bytes(res.content)
            with fits.open(path) as f:
                assert f['IMAGE'].header['DETECTOR']==6
                assert all(k in f for k in ('FLAGS','VARIANCE','EPSF','WCS-WAVE'))
            return dict(**row,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        except Exception as e:
            print(row['file'],str(e)[:150],flush=True);time.sleep(3)
    raise RuntimeError(row['file'])
if __name__=='__main__':
    base=Path(sys.argv[1]);base.mkdir(parents=True,exist_ok=True)
    todo=list(list_inputs());assert len(todo)==56
    with ThreadPoolExecutor(4) as pool:rows=list(pool.map(task,todo))
    src=json.dumps(rows,indent=2)+'\n'
    if Path('files.json').exists():assert src==Path('files.json').read_text()
    else:Path('files.json').write_text(src)
    print('verified',len(rows))
