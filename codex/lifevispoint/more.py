from search import *
import numpy as np
def urls():
 a={}
 for i,row in enumerate(manifest()[::2]+manifest('manifest')[:1]):
  hdr=load(row)[0].header
  for name,ra,de in [('guid',hdr['ESO ADA GUID RA'],hdr['ESO ADA GUID DEC'])]+([('std',hdr['RA'],hdr['DEC'])]if i<3 else []):
   q=f"SELECT TOP 50 source_id,ra,dec,ref_epoch,pmra,pmdec,parallax,phot_g_mean_mag,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},0.008)) AND phot_g_mean_mag<15"
   a[name+str(i)]='https://gea.esac.esa.int/tap-server/tap/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q})
  a['links'+str(i)]=next(r['datalink_url']for r in csv.DictReader(open('raw/ut2'))if r['dp_id']==row['file'].removesuffix('.fits.Z'))
 return a
def fetch(kv):
 k,u=kv
 p=Path('raw')/k
 if p.exists():return
 s={'url':u}
 try:
  with requests.get(u,timeout=40)as r:
   s.update(status=r.status_code,mime=r.headers.get('content-type'))
   p.write_bytes(r.content)
   s['sha256']=hashlib.sha256(r.content).hexdigest()
   print(k,r.status_code,len(r.content),r.text[:120])
 except Exception as e:s['exception']=str(e)
 p.with_suffix('.json').write_text(json.dumps(s,indent=2))
if __name__=='__main__':
 with ThreadPoolExecutor(3)as e:
  jobs=[e.submit(query,'ist',"SELECT * FROM ist.visir WHERE "+windows+" ORDER BY mjd_obs"),e.submit(query,'acqcontrol',"SELECT dp_cat,tpl_id,COUNT(*) AS nobs FROM dbo.raw WHERE instrument='VISIR' AND mjd_obs>60550 AND mjd_obs<60700 GROUP BY dp_cat,tpl_id")]
  list(e.map(fetch,urls().items()))
  for f in jobs:f.result()
