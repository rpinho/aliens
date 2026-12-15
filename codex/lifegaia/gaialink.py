from catalog import *
import zipfile,io
def download(k,ids,kind="EPOCH_ASTROMETRY",fmt='FITS'):
 f=Path(k+'.bin')
 if f.exists():return
 r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(RETRIEVAL_TYPE=kind,ID=ids,RELEASE='Gaia DR4',FORMAT=fmt,DATA_STRUCTURE='DATAMODEL_GAIA'),timeout=140)
 print(k,r.status_code,r.headers.get('content-type'),len(r.content),r.content[:150],flush=True)
 if r.ok and len(r.content)>4000:
  f.write_bytes(r.content)
  Path(k+'.url').write_text(r.url+'\n')
if __name__=='__main__':
 download('star','2081900940499099136')
