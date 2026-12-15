from common import *
def parse(rows,prior=False):
 import concurrent.futures
 def read(r):
  fn=Path(sys.argv[1])/f"{r['id']}.range"
  b=fn.read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha']
  h=fits.Header.fromstring(b[2880:43200],sep='')
  a=fits.BinTableHDU.fromstring(b[43200:]).data
  assert h['INSTRUME']==r['camera']
  fields='EXPTIME AIRMASS L1FWHM WCSERR SATURATE LONGITUD LATITUDE HEIGHT PIXSCALE RDNOISE'.split()
  keys='exposure air seeing wcs saturation lon lat height pixelscale readnoise'.split()
  row=dict(id=r['id'],camera=h['INSTRUME'],band=h['FILTER'],date=h['DATE-OBS'],visit=r['visit'],event=int(r['event']),**{k:h.get(hk,np.nan)for k,hk in zip(keys,fields)})
  Y=np.full((len(mag),10),np.nan)
  if int(h['WCSERR'])!=0:return row,Y
  xy=np.stack([a['ra'],a['dec']],axis=1)
  d,j=cKDTree(xy*scale).query(coord*scale)
  use=d<=1.5
  for k,key in enumerate(['fluxaper6','flux','peak','flag','fluxerr6','fluxerr','background','x','y']):
   Y[use,k]=a[key][j[use]]
  Y[:,9]=d
  return row,Y
 coord=pos.copy()
 if prior:
  pp={r['source_id']:r for r in csv.DictReader(open('gaia.csv'))}
  pm=np.array([[float(pp[j][k]or 0)for k in ['pmra','pmdec']]for j in sid])
  coord-=pm*.00849/scale
 with concurrent.futures.ThreadPoolExecutor(3)as pool:return list(pool.map(read,rows))
def main():
 m={r['id']:r for r in json.load(open('manifest.json'))}
 rows=[{**r,**m[int(r['id'])]}for r in csv.DictReader(open('selected.csv')) if 'sha'in m[int(r['id'])]]
 terms=parse(rows)
 if Path('earlymanifest.json').exists():
  mm={r['id']:r for r in json.load(open('earlymanifest.json'))}
  rr=[]
  for r in json.load(open('maui.json')):
   if 'sha'not in mm[r['id']]:continue
   d=r['DATE_OBS'][:10]
   rr.append(dict(**mm[r['id']],camera=r['INSTRUME'],visit=int(d.replace('-','')),event=int(d=='2016-11-02')))
  terms+=parse(rr,True)
 meta=[z[0]for z in terms]
 CAM.extend(sorted(set(row['camera']for row in meta)))
 astro(meta);write('meta.csv',meta)
 np.savez_compressed('phot.npz',value=np.stack([z[1]for z in terms]),sid=sid)
if __name__=='__main__':main()
