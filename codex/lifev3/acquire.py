from input import *
import requests,time
id0='2081900940499099136'
def choose():
 a=read('gaia.csv')
 sky=SkyCoord([float(r['ra'])for r in a],[float(r['dec'])for r in a],unit='deg')
 g=np.array([float(r['phot_g_mean_mag'])for r in a])
 j=next(i for i,r in enumerate(a)if r['source_id']==id0)
 d=sky.separation(sky[j]).arcsec
 out=[]
 for i,r in enumerate(a):
  if i==j or not r['ruwe'] or not r['bp_rp'] or float(r['ruwe'])>1.4:continue
  c=float(r['bp_rp'])-.7757;dg=g[i]-g[j]
  if abs(c)>.8 or abs(dg)>1.4 or d[i]<60:continue
  z=(sky.separation(sky[i]).arcsec<24)
  crowd=np.sum(10**(-.4*(g[z]-g[i])))-1
  rank=(c/.50)**2+(dg/.8)**2+(d[i]/1600)**2+(crowd/.12)**2
  out.append(dict(id=r['source_id'],rank=rank,d=d[i],dc=c,dg=dg,crowd=crowd))
 return sorted(out,key=lambda r:r['rank'])[:15]
def get(path,q):
 if not path.exists():
  r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/r/db0f41e10a70de2f/stars/'+q,timeout=45)
  print(path.name,r.status_code,len(r.content),flush=True)
  time.sleep(2.6)
  r.raise_for_status()
  path.write_bytes(r.content)
 return path
def acquire():
 a=choose();write('selected.csv',a)
 for q in a:
  i=q['id']
  s=json.loads(get(folder/(i+'.json'),'gaia/dr3/'+i).read_text())
  if len(s['matches'])!=1 or s['matches'][0]['quality']!='unique':continue
  sid=str(s['matches'][0]['star_id'])
  get(folder/(i+'-summary.json'),sid)
  get(folder/(i+'.csv'),sid+'/lc?format=csv')
if __name__=='__main__':acquire()
