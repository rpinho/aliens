from astropy.io import fits
from pathlib import Path
import csv,json,sys,hashlib
p=Path(sys.argv[1]);manifest=list(csv.DictReader(open(sys.argv[2]+'/raw_manifest.csv')))
out={}
for e in ['124035','124142']:
 row=next(r for r in manifest if r['url'].endswith(f'cframe-z9-00{e}.fits.gz'))
 f=p/Path(row['url']).name
 assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
 with fits.open(f)as h:
  d={k:h[0].header[k]for k in ['DATE-OBS','MJD-OBS','EXPTIME','AIRMASS','REQADC','ADCCORR','ADC1PHI','ADC2PHI','PRESSURE','OUTTEMP','HUMIDITY','SEEING']}
  a=h['FIBERMAP'].data[367]
  assert a['FIBER']==4867 and int(a['TARGETID'])==39627794556128565
  d.update({k:float(a[k])for k in ['LAMBDA_REF','FIBER_RA','FIBER_DEC']})
  out[e]=d
Path('headers.json').write_text(json.dumps(out,indent=1))
