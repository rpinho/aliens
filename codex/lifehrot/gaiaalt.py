import io,requests,zipfile
from pathlib import Path
from astropy.table import Table
p=dict(ID='Gaia DR4 5628404318169472',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='votable',DATA_STRUCTURE='INDIVIDUAL',RELEASE='Gaia DR4')
r=requests.get("https://gea.esac.esa.int/data-server/data",params=p,timeout=100)
print(r.status_code,len(r.content),r.url)
if zipfile.is_zipfile(io.BytesIO(r.content)):
 z=zipfile.ZipFile(io.BytesIO(r.content));print(z.namelist())
 files=[q for q in z.namelist() if not q.endswith('/')]
 assert len(files)==1
 src=z.read(files[0]);Path('inputs/ep.xml').write_bytes(src)
 x=Table.read(io.BytesIO(src),format='votable')
 print(x.colnames,len(x))
 x.write('inputs/epoch.csv',format='ascii.csv',overwrite=True)
 Path('inputs/epoch.url').write_text(r.url+'\n')
else:print(r.text[-950:])
