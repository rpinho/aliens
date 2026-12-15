from mapfield import *
import json,hashlib
def native(i):
 vis=rows[i]['filter']=='VIS'
 offsets=[17280+j*50803200 for j in [79,78,76,77]]if vis else [49970880]
 for off in offsets:
  h=header(i,off)
  x,y=WCS(h).all_world2pix(78.4438324,-25.186575,0)
  if 35<x<h['NAXIS1']-35 and 35<y<h['NAXIS2']-35:break
 else:
  print(i,'off detector',x,y,flush=True);return
 paths=[]
 for kind in ['SCI','DQ']:
  hh=header(i,off)
  if kind=='DQ':
   off+=2*((h['NAXIS1']*h['NAXIS2']*4+2879)//2880*2880)+len(h.tostring())+(8640 if vis else 5760)
   hh=header(i,off)
   assert hh['EXTNAME'].endswith(('.FLG','.DQ'))
  assert hh['NAXIS1']==h['NAXIS1'] and abs(hh['BITPIX'])==32
  if not vis and kind=='SCI':assert 'FLAT_'+rows[i]['filter'][-1]+'_' in hh['FLTCAL']
  j=round(float(y))-33
  start=off+len(hh.tostring())+4*h['NAXIS1']*j
  n=67*h['NAXIS1']*4
  p=Path(f'../data/{i}-{kind}-{start}.dat')
  if not p.exists():p.write_bytes(pull(i,start,n))
  a=np.frombuffer(p.read_bytes(),dtype='>f4' if kind=='SCI'else '>i4').reshape(67,-1)
  a=a[:,round(float(x))-33:round(float(x))+34]
  Path(f'headers/{i}{kind}.hdr').write_text(hh.tostring())
  np.save(f'../data/{i}{kind}.npy',a)
  print(i,kind,hh['EXTNAME'],round(float(x)),round(float(y)),a[33,33],a.min(),a.max(),hh.get('BZERO'),flush=True)
  paths.append(dict(i=i,url=url(i),kind=kind,offset=off,start=start,n=n,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 return paths
if __name__=='__main__':
 Path('headers').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(4)as pool:
  ans=list(pool.map(native,[12,21,0,1,6,11,13,14,17,18,19,15,16,10]))
 Path('ranges.json').write_text(json.dumps(ans,indent=1))
