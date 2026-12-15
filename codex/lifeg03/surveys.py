from gather import *
import concurrent.futures
def lco(n):
 a,b=dates[n]
 p=folder/('lco'+str(n)+'.json')
 if not p.exists():
  url='https://archive-api.lco.global/frames/'
  z=requests.get(url,params=dict(start=a+'T00:00:00',end=b+'T00:00:00',covers='POINT(301.564386 44.456886)',limit=100,reduction_level=91,observation_type='EXPOSE'),timeout=40);z.raise_for_status()
  p.write_bytes(z.content)
 r=json.loads(p.read_text())
 print(n,'LCO',len(r['results']),bool(r['next']),flush=True)
 for x in r['results'][:1]:print(x['DATE_OBS'],x['INSTRUME'],x['FILTER'],x['PROPID'])
def irsa(n):
 a,b=dates[n];p=folder/('irsa'+str(n)+'.html')
 if not p.exists():
  z=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS='301.56429,44.45682',WHERE=f"obsjd between {Time(a).jd} and {Time(b).jd}"),timeout=35)
  z.raise_for_status();p.write_bytes(z.content)
 print(n,'IRSA',re.findall(r'\b24\d{5}\.\d+',p.read_text())[:15],flush=True)
def baa(n):
 a,b=('2016-08-01','2016-09-01')if n==-1 else ('2022-09-01','2022-10-01')
 p=folder/('baa'+str(n)+'.csv')
 if not p.exists():
  s=(folder/'baaq.html').read_text()
  checked=[a for a in re.findall('<input[^>]*>',s) if 'checked="checked"'in a]
  d=[(re.search('name="([^"]*)"',q)[1],re.search('value="([^"]*)"',q)[1])for q in checked]
  d+=[('par_object_id','KIC 8462852'),('object_type','All'),('data_download','download'),('start_date_jd',str(Time(a).jd)),('end_date_jd',str(Time(b).jd)),('start_date_ut',Time(a).strftime('%d/%m/%Y')),('end_date_ut',Time(b).strftime('%d/%m/%Y'))]
  r=requests.post('https://britastro.org/photdb/data_table.php',data=d,timeout=30);r.raise_for_status();p.write_bytes(r.content)
 jd=np.array([float(r['Julian Date'])for r in read(p)])
 print(n,'BAA',len(jd),min(abs(bjd(jd)-T-n*P))*24,flush=True)
def survey(n):
 lco(n)
 if n!=-1:irsa(n)
 if n!=2:baa(n)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(survey,dates))
