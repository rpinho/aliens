from mapfield import *
import json,hashlib,sys
def pack(d):
 raw=Path(d)
 g=list(csv.DictReader(open('gaia.csv')))
 g.sort(key=lambda r:r['source_id']!='2956570141274256512')
 out={}
 for row in json.load(open('manifest.json')):
  b=row['filter']; file=raw/(b+'.fits')
  assert hashlib.sha256(file.read_bytes()).hexdigest()==row['sha256']
  h=fits.getheader(file);assert h['FILTER']==b and h['DATASETR']=='DR1_R2'
  w=WCS(h);a=fits.getdata(file)
  t=(60569-51544.5)/365.25-16
  p=np.array([[float(r['ra'])+float(r['pmra'])*t/3600000/np.cos(np.deg2rad(float(r['dec']))),float(r['dec'])+float(r['pmdec'])*t/3600000] for r in g])
  xy=w.all_world2pix(p,0)
  out[b+'p']=xy-np.round(xy)+35
  out[b]=np.stack([a[y-35:y+36,x-35:x+36]for x,y in np.round(xy).astype(int)])
  assert out[b].shape==(48,71,71)
  assert max(abs(w.all_pix2world(xy,0)-p).ravel())<1e-6
  out[b+'w']=np.array([w.all_world2pix([[15*(5+13/60+r/3600),-25-11/60-s/3600]],0)[0]-xy[0]for r,s in [(46.539,10.82),(46.632,11.37)]])
  assert abs(out[b+'w'][0]-np.array([-2.60,8.49])).max()<.03
 np.savez_compressed('stamps.npz',**out)
 data={}
 for pair in json.load(open('ranges.json')):
  if not pair:continue
  for m in pair:
   i,k=m['i'],m['kind']
   h=fits.Header.fromstring(Path(f'headers/{i}{k}.hdr').read_text())
   b=(raw/f"{i}-{k}-{m['start']}.dat").read_bytes()
   assert hashlib.sha256(b).hexdigest()==m['sha256'] and len(b)==m['n']
   assert h['EXTNAME'].endswith('.SCI') if k=='SCI' else h['EXTNAME'].endswith(('.DQ','.FLG'))
   if k=='SCI':
    x,y=WCS(h).all_world2pix(78.4438324,-25.186575,0)
    assert 34<x<h['NAXIS1']-34 and 34<y<h['NAXIS2']-34
   assert m['start']==m['offset']+len(h.tostring())+4*h['NAXIS1']*(int(round(float(y)))-33)
   z=np.frombuffer(b,dtype='>f4' if k=='SCI'else '>i4').reshape(67,h['NAXIS1'])
   data[str(i)+k]=z[:,round(float(x))-33:round(float(x))+34]
 np.savez_compressed('native.npz',**data)
if __name__=='__main__':pack(sys.argv[1])
