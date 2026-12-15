from header import *
p=Path('../cache/HIP56452.json')
if not p.exists():
 r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params=dict(target='HIP56452',limit=2000),timeout=60)
 r.raise_for_status();p.write_text(json.dumps(r.json()))
rs=sorted([r for r in json.loads(p.read_text())['data'] if r['url'].endswith('_fine.h5')],key=lambda r:r['mjd'])
def check(r):
 try:return header(r)
 except Exception as e:return dict(**r,failed=str(e)[:120])
with ThreadPoolExecutor(5)as pool:rows=list(pool.map(check,rs))
Path('headers11.json').write_text(json.dumps(rows,indent=1)+'\n')
print(len(rows))
