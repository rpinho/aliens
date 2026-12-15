from astropy.table import Table
from astropy.io import fits
import requests,json,hashlib,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def exposures():
    for row in Table.read('ztf_exposure.tbl',format='ascii.ipac'):
        t=float(row['obsjd'])-2400000.5
        if not (61057<=t<=61080 or 61245<=t<=61290):continue
        if str(row['filtercode'])not in ['zg','zr'] or int(row['infobits'])!=0:continue
        day=str(row['filefracday'])
        name=f'ztf_{day}_{row["field"]:06d}_{row["filtercode"]}_c{row["ccdid"]:02d}_o_q{row["qid"]}_psfcat.fits'
        url=f'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{day[:4]}/{day[4:8]}/{day[8:]}/{name}'
        yield dict(t=t,band=str(row['filtercode']),url=url,name=name,field=int(row['field']),seeing=float(row['seeing']))
def get(r):
    path=Path('../opt',r['name'])
    for i in range(3):
        try:
            if not path.exists():
                res=requests.get(r['url'],timeout=(8,45));res.raise_for_status()
                if not res.content.startswith(b'SIMPLE'):raise RuntimeError('not FITS')
                path.write_bytes(res.content)
            with fits.open(path)as a:assert len(a)>1
            return dict(**r,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        except Exception as e:
            print(str(e)[:110],flush=True);time.sleep(4+5*i)
    return dict(**r,error=True)
if __name__=='__main__':
    Path('../opt').mkdir(exist_ok=True)
    ordered=sorted(exposures(),key=lambda r:min(abs(r['t']-t)for t in [61061.19,61072.15,61254.41,61255.43]))
    results=[]
    for r in ordered:
        q=get(r);results.append(q);print(q['name'],'sha256'in q,flush=True)
        time.sleep(1)
    pprint=json.dumps(results,indent=2)+'\n'
    if not Path('opt.json').exists():Path('opt.json').write_text(pprint)
    else:assert Path('opt.json').read_text()==pprint
    print(len(results),sum('sha256'in r for r in results))
