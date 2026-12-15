from design import *
import requests,json,time
def selection():
 rows=read('validation_gaia')
 out=[]
 for r in rows:
  if not r['bp_rp'] or not r['ruwe']:continue
  sep=3600*np.hypot((float(r['ra'])-43.548273)*.9947,float(r['dec'])-5.882712)
  if sep>60 and float(r['ruwe'])<1.3 and abs(float(r['bp_rp'])-1.354)<.35 and abs(float(r['phot_g_mean_mag'])-13.43)<.85:
   out.append((sep,r['source_id']))
 return sorted(out)[:12]
if __name__=='__main__':
 path=Path('inputs/field');path.mkdir(exist_ok=True)
 base='https://asassn-v3.ifa.hawaii.edu/v3/stars/'
 def query(file,suffix):
  if not file.exists():
   time.sleep(1.3)
   r=requests.get(base+suffix,timeout=30)
   r.raise_for_status()
   assert r.content.lstrip()[:1] in [b'#',b'{']
   file.write_bytes(r.content)
 print(selection())
 for sep,src in selection():
  f=path/(src+'.json')
  query(f,'gaia/dr3/'+src)
  q=json.loads(f.read_bytes())['matches']
  if len(q)!=1 or q[0]['quality']!='unique':continue
  id0=str(q[0]['star_id'])
  query(path/(src+'.csv'),id0+'/lc?format=csv')
  print(sep,src,id0)
