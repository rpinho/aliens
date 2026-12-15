import csv, io, numpy as np, hashlib, concurrent.futures as cf, subprocess
from pathlib import Path
from astropy.io import fits
def rows(k):return list(csv.DictReader(open(k+'.csv')))
night={r['dp_id']:r for r in rows('night')}
target={r['dp_id']:r for r in rows('targets')}
def inspect(record):
 name=record['file'];dp=name.removesuffix('.fits.Z')
 r=night[dp]
 path=Path('../raw')/name
 b=path.read_bytes()
 assert len(b)==int(record['compressed_bytes']) and hashlib.sha256(b).hexdigest()==record['compressed_sha256']
 raw=subprocess.run(['gzip','-dc'],input=b,check=True,capture_output=True).stdout
 assert len(raw)==int(record['fits_bytes']) and hashlib.sha256(raw).hexdigest()==record['fits_sha256']
 with fits.open(io.BytesIO(raw),memmap=False)as hdus:
  hdus.verify('exception')
  assert [x.name for x in hdus]==['PRIMARY','CHIP1.HCYCLE11','CHIP1.HCYCLE21','CHIP1.INT1']
  assert all(x.verify_checksum()==x.verify_datasum()==1 for x in hdus)
  for hdu in hdus[1:]:
   assert all(hdu.header['CD'+x]==0 for x in ['1_1','1_2','2_1','2_2'])
   assert hdu.data.shape==(512,1024) and np.isfinite(hdu.data).mean()>.99
  h=hdus[0].header
  assert h['INSTRUME']=='VISIR' and h['ARCFILE']==dp+'.fits'
  for key,col in [('OBS TARG NAME','target'),('DPR CATG','dp_cat'),('DPR TYPE','dp_type'),('DPR TECH','dp_tech'),('OBS PROG ID','prog_id'),('TPL EXPNO','tpl_expno'),('TPL NEXP','tpl_nexp'),('INS FILT1 NAME','filter_path')]:
   assert str(h['ESO '+key])==r[col],(dp,key,h['ESO '+key],r[col])
  assert abs(float(r['mjd_obs'])-h['MJD-OBS'])<.000001
  assert float(h['ESO INS PFOV'])==.0453 and h['ESO DET SEQ1 DIT']==.0066
  out=dict(id=dp,target=r['target'],date=r['date_obs'],airmass=r['tel_airm_start'])
  for k in ['SEQ NODPOS','SEQ CHOPNOD DIR','SEQ CUMOFFSETX','SEQ CUMOFFSETY','SEQ JITTER WIDTH','TPL EXPNO','TPL NEXP','DET SEQ1 DIT','DET SEQ1 EXPTIME','DET NDIT','DET CHOP NCYCLES','INS PFOV','TEL CHOP THROW','TEL CHOP POSANG','DET CHOP FREQ']:
   out[k.replace(' ','_')]=h['ESO '+k]
  science=dp in target
  assert [h["ESO DET WIN "+k]for k in ["STRX","STRY","NX","NY"]]==[1,257,1024,512]
  assert h['ESO DET NDIT']==15 and h['ESO DET CHOP NCYCLES']==(227 if science else 303)
  assert h['ESO TEL CHOP THROW']==(8 if science else 13) and h['ESO SEQ CHOPNOD DIR']=='PERPENDICULAR'
  assert h['ESO SEQ JITTER WIDTH']==0 and h['ESO TPL NEXP']==(56 if science else 2)
  assert h['ESO INS FILT1 NAME']=='B10.7' and h['ESO DPR TECH']=='IMAGE,CHOPNOD'
  return out
def review():
 manifest=rows('manifest')+rows('standard')
 assert len(manifest)==len({r['fits_sha256'] for r in manifest})==62
 assert set(target)=={r['dp_id']for r in night.values() if r['target']=='J025411.56+055258.2'}
 assert {m['file'].removesuffix('.fits.Z') for m in manifest}==set(target)|{r['dp_id']for r in night.values()if r['dp_type']=='STD'and r['filter_path']=='B10.7'}
 with cf.ThreadPoolExecutor(3)as pool:out=list(pool.map(inspect,manifest))
 with open('verified.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=out[0].keys(),lineterminator='\n');w.writeheader();w.writerows(out)
 for star in sorted({r['target']for r in out}):
  part=[r for r in out if r['target']==star]
  assert [r['TPL_EXPNO']for r in part]==list(range(1,len(part)+1))
  n=''.join(r['SEQ_NODPOS']for r in part)
  print(star,len(part),n,min(r['airmass'] for r in part),max(r['airmass']for r in part),part[0]['date'],part[-1]['date'])
  assert n==('ABBA'*14 if len(part)==56 else 'AB')
 print('Checksums verified for 62 compressed files, 62 FITS payloads and 248 HDUs, including 186 image extensions.')
if __name__=='__main__':review()
