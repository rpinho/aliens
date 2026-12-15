import csv,requests
from pathlib import Path
from datetime import datetime
url='https://archive.eso.org/tap_obs/sync'
sql="""SELECT TOP 6000 dp_id, dp_cat, dp_type, dp_tech, target, object, filter_path, ins_mode, date_obs, mjd_obs, det_dit, det_ndit, det_chop_ncycles, tel_airm_start, tel_airm_end, tel_ambi_fwhm_start, tel_ambi_fwhm_end, tpl_id, tpl_expno, tpl_nexp, ob_id, prog_id, ra, dec, access_url, release_date FROM dbo.raw WHERE instrument='VISIR' AND mjd_obs BETWEEN 60604.5 AND 60605.5 ORDER BY mjd_obs"""
m=(datetime(2024,10,21,12)-datetime(1858,11,17)).total_seconds()/86400
sql=sql.replace('60604.5 AND 60605.5',f'{m} AND {m+1}')
a=requests.get(url,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=90)
if not a.ok: print(a.text[:1200])
a.raise_for_status()
Path('query.txt').write_text(a.url+'\n')
print(a.text[:290])
Path('night.csv').write_text(a.text)
