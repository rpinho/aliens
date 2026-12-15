from probe import *
def load(i):
 p=Path('../data')/f'{i}.range'
 h=fits.Header.fromstring(p.read_bytes()[2880:43200],sep='')
 return 2880+len(h.tostring())+2880*math.ceil((h['NAXIS1']*h['NAXIS2']+h['PCOUNT'])/2880)
def sci(row):
 i=int(row['id'])
 p=Path('../data')/f'{i}.sci'
 for j in range(4):
  try:
   if not p.exists():
    n=load(i)
    url=links.get(i,{}).get('url')if j==0 else None
    if not url:url=requests.get(base+str(i)+'/',timeout=30).json()['url']
    b,_=ranged(url,0,n)
    assert b[:43200]==(Path('../data')/f'{i}.range').read_bytes()[:43200]
    p.write_bytes(b)
   b=p.read_bytes()
   print(i,len(b),flush=True);return dict(id=i,sha=hashlib.sha256(b).hexdigest(),size=len(b))
  except Exception as e:print(i,type(e).__name__,flush=True)
 return dict(id=i,error='missing')
if __name__=='__main__':
 links={r['id']:r for r in json.load(open('../may.json'))} if Path('../may.json').exists()else {}
 rows=[r for r in csv.DictReader(open('selected.csv')) ]
 with concurrent.futures.ThreadPoolExecutor(4)as pool:o=list(pool.map(sci,rows))
 Path('sci.json').write_text(json.dumps(o,indent=1))
