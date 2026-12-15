import requests,io,zipfile
from pathlib import Path
params=dict(ID='Gaia DR4 5628404318169472',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='CSV',DATA_STRUCTURE='INDIVIDUAL',RELEASE='Gaia DR4')
r=requests.get('https://gea.esac.esa.int/data-server/data',params=params,timeout=90)
print(r.status_code,r.url,len(r.content),r.content[:140])
if r.ok and zipfile.is_zipfile(io.BytesIO(r.content)):
 z=zipfile.ZipFile(io.BytesIO(r.content));print(z.namelist())
 for q in z.namelist():
  if '.csv' in q:
   s=z.read(q);print(s[:350])
   Path('inputs/epoch.csv').write_bytes(s)
   Path('inputs/epoch.url').write_text(r.url+'\n')
