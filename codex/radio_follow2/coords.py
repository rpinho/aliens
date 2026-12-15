from header import *
def obtain(line):
 k,t,ra,dec,*_=line.split(' & ')
 path=Path('../cache')/f'{k}.json'
 if not path.exists():
  r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params=dict(target=k,limit=2000),timeout=60)
  r.raise_for_status();path.write_text(json.dumps(r.json()))
 rs=[x for x in json.loads(path.read_text())['data'] if x['target']==k+'_S' and x['url'].endswith('_fine.h5')]
 if not rs:return {}
 return header(min(rs,key=lambda r:abs(r['mjd']-float(t))))
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool: rows=list(pool.map(obtain,Path('coords.txt').read_text().splitlines()))
 Path('coord_data.json').write_text(json.dumps(rows,indent=1)+'\n')
