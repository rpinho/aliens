import urllib.request,csv
from astropy.io import fits
base='https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/'
rows=list(csv.DictReader(open('frames.csv')))
def url(i):
 r=rows[i]
 return base+('VIS_QUAD/' if r['filter']=='VIS' else 'NIR/')+'3779/'+r['file_name']
def pull(i,start,n):
 req=urllib.request.Request(url(i),headers={'Range':f'bytes={start}-{start+n-1}'})
 with urllib.request.urlopen(req,timeout=30)as r:
  assert r.status==206 and r.headers['Content-Range'].startswith(f'bytes {start}-{start+n-1}/')
  return r.read()
def hdr(i,j):
 b=pull(i,j,34560)
 h=fits.Header.fromstring(b,sep='')
 print(j,h.get('EXTNAME'),h.get('NAXIS1'),h.get('BITPIX'),h.get('CTYPE1'),h.get('PV1_0'),h.get('CRPIX1'),h.get('CRPIX2'),h.get('FLTCAL'))
 return j+len(h.tostring())+((abs(h['BITPIX'])//8*h.get('NAXIS1',0)*h.get('NAXIS2',0)+2879)//2880)*2880
if __name__=='__main__':
 for i in [1,12]:
  j=0
  for q in range(5):j=hdr(i,j)
