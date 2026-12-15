from pathlib import Path
import csv,requests,time,concurrent.futures as cf,subprocess,hashlib
def worker(r):
 path=Path('../raw')/(r['dp_id']+'.fits.Z')
 assert path.parent==Path('../raw')and r['access_url']=='https://dataportal.eso.org/dataPortal/file/'+r['dp_id']
 for i in range(4):
  try:
   b=path.read_bytes()if path.exists()else requests.get(r['access_url'],timeout=90).content
   assert b.startswith(b'\x1f\x9d'),b[:70]
   raw=subprocess.run(['gzip','-dc'],input=b,capture_output=True,check=True).stdout
   assert raw.startswith(b'SIMPLE  =')and len(raw)%2880==0 and r['dp_id'].encode()in raw[:65536]
   if not path.exists():path.write_bytes(b)
   return(path.name,len(b),hashlib.sha256(b).hexdigest(),len(raw),hashlib.sha256(raw).hexdigest())
  except Exception as e:
   print(r['dp_id'],str(e)[:140],flush=True)
   time.sleep(2+i)
 raise ValueError(r['dp_id'])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
  rows=list(pool.map(worker,csv.DictReader(open('targets.csv'))))
 with open('manifest.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['file','compressed_bytes','compressed_sha256','fits_bytes','fits_sha256']);w.writerows(rows)
