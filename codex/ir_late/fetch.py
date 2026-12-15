"""Optional re-fetch of archived public W2 intensity frames."""
from pathlib import Path
from astropy.table import Table
from astropy.io import fits
import hashlib,json,requests,concurrent.futures as cf,time,sys
import numpy as np
def selected():
    for archive,name in [('allsky/images/4band_p1bm_frm','early.tbl'),('neowiser/images/p1bm_frm','frames.tbl')]:
        for row in Table.read(name,format='ascii.ipac'):
            assert row['band']==2
            date=row['date_obs'][:7]
            if not (date[:4] in ['2010','2014'] or date>='2021-01'):continue
            if row['qual_frame']<5 or row['saa_sep']<=0 or row['moon_sep']<=20:continue
            if not np.ma.is_masked(row['qual_scan']) and int(row['qual_scan'])<=0:continue
            scan=row['scan_id'];fr=f"{row['frame_num']:03d}";sk=row['scangrp']
            leaf=f'{scan}{fr}-w2-int-1b.fits'
            url=f'https://nasa-irsa-wise.s3.us-west-2.amazonaws.com/wise/{archive}/{sk}/{scan}/{fr}/{leaf}'
            yield dict(file=str(leaf),mjd=float(row['mjd_obs']),date=str(date),url=url,quality=int(row['qual_frame']))
def get(row):
    dest=base/row['file']
    for attempt in range(3):
        try:
            if dest.exists():content=dest.read_bytes()
            else:
                req=requests.get(row['url'],timeout=(8,50));req.raise_for_status();content=req.content
                if not content.startswith(b'SIMPLE'):raise ValueError('not FITS')
                etag=req.headers.get('ETag','').strip('"')
                if len(etag)==32:assert hashlib.md5(content).hexdigest()==etag
                dest.write_bytes(content)
            h=fits.getheader(dest)
            assert h['BAND']==2 and abs(h['MJD_OBS']-row['mjd'])<2e-6
            assert len(content)>=4*h['NAXIS1']*h['NAXIS2']
            return dict(**row,sha256=hashlib.sha256(content).hexdigest(),size=len(content))
        except Exception as err:
            print(row['file'],str(err)[:90],flush=True)
            time.sleep(2+attempt)
    raise RuntimeError(row['file'])
if __name__=='__main__':
    base=Path(sys.argv[1]);base.mkdir(parents=True,exist_ok=True)
    todo=sorted(selected(),key=lambda row:row['mjd'])
    print('selected',len(todo),flush=True)
    with cf.ThreadPoolExecutor(4) as pool:
        done=list(pool.map(get,todo))
    text=json.dumps(done,indent=2)+'\n'
    if Path('images.json').exists():assert text==Path('images.json').read_text()
    else:Path('images.json').write_text(text)
    print('verified',len(done))
