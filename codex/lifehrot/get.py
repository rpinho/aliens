from pathlib import Path
import requests
params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY='SELECT * FROM gaiadr4.epoch_photometry WHERE source_id=5628404318169472')
url='https://gaia.aip.de/tap/sync'
r=requests.get(url,params=params,timeout=90)
print(r.status_code,r.url,len(r.content),r.text[:650])
if r.ok and 'source_id' in r.text[:250]:
 Path('inputs/epoch.csv').write_bytes(r.content)
 Path('inputs/epoch.url').write_text(r.url+'\n')
