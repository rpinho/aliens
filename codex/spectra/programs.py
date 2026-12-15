from pathlib import Path
import re,subprocess,concurrent.futures,csv
from urllib.parse import urlencode
raw=Path('../raw')
bases={'dr1':'https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/healpix/','edr':'https://data.desi.lbl.gov/public/edr/spectro/redux/fuji/healpix/'}
def subs(fn):return re.findall('href="(\\w+)/"',fn.read_text())
def download(req):
 key,url=req
 out=raw/key
 out.with_suffix('.url').write_text(url+'\n')
 p=subprocess.run(['curl','-sSL','--retry','2','--max-time','40','--max-filesize','50000000','-o',str(out),'-w','%{http_code}',url],capture_output=True,text=True)
 print(key,p.stdout,flush=True)
 return key,p.stdout
def main():
 with concurrent.futures.ThreadPoolExecutor(5) as pool:
  list(pool.map(download,[(n+'index',u) for n,u in bases.items()]))
  parents=[(n+'_'+s,u+s+'/') for n,u in bases.items() for s in subs(raw/(n+'index'))]
  list(pool.map(download,parents))
  files=[(k+'_'+g,url+g+'/314/31402/redrock-'+k.split('_')[1]+'-'+g+'-31402.fits') for k,url in parents for g in subs(raw/k)]
  print(files,flush=True)
  with open('programs.csv','w') as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(['key','status','url'])
   for (key,status),(a,url) in zip(pool.map(download,files),files):
    w.writerow([key,status,url])
if __name__=='__main__':main()
