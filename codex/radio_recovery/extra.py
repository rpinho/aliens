from scan import *
for name,start in [('A00',58702.21304),('TIC459942762',58838.28909722222)]:
 path=Path(name+'.session')
 if not path.exists():
  r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params={'target':'%','telescopes':'gbt','time-start':start-.015,'time-end':start+.07,'limit':2000},timeout=30);r.raise_for_status();path.write_text(json.dumps(r.json(),indent=1))
 rows=json.loads(path.read_text())['data']
 good=[r for r in rows if r['url'].endswith('.0000.fil')]
 print(len(rows),[(r['target'],r['id'],r['mjd'])for r in good])
 with ThreadPoolExecutor(4)as workers:list(workers.map(scan,good))
