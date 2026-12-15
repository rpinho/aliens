from mapfield import *
import json,hashlib,sys
def pack(d):
 rows=list(csv.DictReader(open('wide.csv')))
 t=(60569-51544.5)/365.25-16
 p=np.array([[float(r['ra'])+float(r['pmra'])*t/3600000/np.cos(np.deg2rad(float(r['dec']))),float(r['dec'])+float(r['pmdec'])*t/3600000] for r in rows])
 g=np.array([float(r['phot_g_mean_mag'])for r in rows])
 ruwe=np.array([float(r['ruwe'] or np.inf)for r in rows])
 delta=(p[:,None]-p)*[.905,1.]
 ok=((delta**2).sum(2)<(5/3600)**2).sum(1)==1
 ok&=(g>=14)&(g<19.3)&(ruwe<1.4)&(np.linalg.norm((p-[78.44374,-25.18643])*[.905,1.],axis=1)>.075)
 ids=[];images=[];centers=[]
 for r in json.load(open('extra.json')):
  if not r['sha']:continue
  path=Path(d)/f"V{r['i']}.fits"
  assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha']
  h=fits.getheader(path);assert h['FILTER']=='VIS'
  a=fits.getdata(path)
  xy=WCS(h).all_world2pix(p,0)
  for i in np.flatnonzero(ok&(xy>36).all(1)&(xy<np.array(a.shape[::-1])-37).all(1)):
   if i in ids:continue
   xx,yy=np.round(xy[i]).astype(int)
   ids.append(i);centers.append(xy[i]-[xx,yy]+35)
   images.append(a[yy-35:yy+36,xx-35:xx+36])
 from recover import selected
 xy,use=selected(d)
 meta=json.load(open('full.json'))
 assert hashlib.sha256((Path(d)/'wide-0-5760.bin').read_bytes()).hexdigest()==meta['header']['sha']
 for i in use:
  if i in ids:continue
  xx,yy=np.round(xy[i]).astype(int)
  m=next(m for m in meta['parts'] if m['start']==5760+(yy-35)*76800)
  z=(Path(d)/f"wide-{m['start']}-{m['n']}.bin").read_bytes()
  assert hashlib.sha256(z).hexdigest()==m['sha']
  ids.append(i);centers.append(xy[i]-[xx,yy]+35)
  images.append(np.frombuffer(z,dtype='>f4').reshape(71,19200)[:,xx-35:xx+36])
 assert not set(rows[i]['source_id']for i in ids)&set(r['source_id']for r in csv.DictReader(open('gaia.csv')))
 np.savez_compressed('wide.npz',ids=ids,centers=centers,images=images)
if __name__=='__main__':pack(sys.argv[1])
