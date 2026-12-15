"""Optional full redownload of public query/FITS products. Use a clean directory."""
from pathlib import Path
import csv,hashlib,subprocess,concurrent.futures
raw=Path('../raw')
raw.mkdir(exist_ok=True)
def fetch(row):
 fn=raw/row['name']
 if not fn.exists():
  subprocess.run(['curl','-fsSL','--retry','2','--max-time','120','--max-filesize','60000000','-o',str(fn)+'.new',row['url']],check=True)
  Path(str(fn)+'.new').rename(fn)
 print(fn.name,'same' if hashlib.sha256(fn.read_bytes()).hexdigest()==row['sha256'] else 'check response, hash differs',flush=True)
if __name__=='__main__':
 with open('manifest.csv') as f:rows=list(csv.DictReader(f))
 with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(fetch,rows))
