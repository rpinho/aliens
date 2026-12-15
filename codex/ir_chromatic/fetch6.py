"""Optional public IRSA cutout retrieval. D6 images, no source positions fitted."""
from astropy.io import fits
from pathlib import Path
import requests,json,csv,sys,hashlib,time,shutil
from concurrent.futures import ThreadPoolExecutor
params=dict(center='43.548375,5.88245',size='1.07')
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
    todo=json.loads(Path('d6.json').read_text())
    todo=[{k:v for k,v in r.items() if k not in ['bytes','sha256']} for r in todo]
    with ThreadPoolExecutor(4) as pool:rows=list(pool.map(task,todo))
    src=json.dumps(rows,indent=2)+'\n'
    if Path('d6.json').exists():assert src==Path('d6.json').read_text()
    else:Path('d6.json').write_text(src)
    print('verified',len(rows))
