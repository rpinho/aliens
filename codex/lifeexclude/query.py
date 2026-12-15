from source import *
def viz():
 q="SELECT TOP 5000 KIC,RAJ2000,DEJ2000,Kpmag FROM \"V/133/kic\" WHERE 1=CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),CIRCLE('ICRS',301.564386,44.456886,1.5)) AND Kpmag>10 AND Kpmag<13"
 r=requests.get('https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=45);print('viz',r.status_code,len(r.content),r.content[:400],flush=True);r.raise_for_status();Path('stars.csv').write_bytes(r.content)
def pixel():
 u='https://stpubdata.s3.us-east-1.amazonaws.com/'+next(k for k in json.load(open('tpf.json'))if '2012088054726' in k)
 r=requests.get(u,timeout=75);r.raise_for_status();print('pixel',len(r.content),flush=True);Path('../data/target.fits.gz').write_bytes(r.content);Path('target.json').write_text(json.dumps(dict(url=u,sha=hashlib.sha256(r.content).hexdigest()),indent=1))
def kic():
 u='https://exoplanetarchive.ipac.caltech.edu/TAP/sync'
 q='SELECT TOP 5000 kepid,ra,dec,kepmag FROM keplerstellar WHERE ra BETWEEN 299.6 AND 303.6 AND dec BETWEEN 43 AND 46 AND kepmag>10 AND kepmag<13'
 r=requests.get(u,params=dict(query=q,format='csv'),timeout=50)
 print('nasa',r.status_code,len(r.content),r.content[:300],flush=True)
 if r.ok:Path('starlist.csv').write_bytes(r.content)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(lambda f:f(),[viz,pixel,kic]))
